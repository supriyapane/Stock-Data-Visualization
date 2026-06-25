from google import genai
from db_connector import get_table_names, get_schema_for_tables, run_query
from dotenv import load_dotenv
import json
import re

load_dotenv()

API_KEY = "AIzaSyCerpotUTuB-qc4WC0IbFdxc1t8jKpF_pM"
client = genai.Client(api_key=API_KEY)

# ── In-memory caches ────────────────────────────────────────────────────────
_all_tables_cache: list[str] = []
_schema_cache: dict[str, str] = {}


def get_all_tables() -> list[str]:
    """MSSQL only — fetch table names once, cache forever."""
    global _all_tables_cache
    if not _all_tables_cache:
        print("Loading table names from DB (one time only)...")
        _all_tables_cache = get_table_names()
        print(f"Total tables found: {len(_all_tables_cache)}")
    return _all_tables_cache


def get_cached_schema(table_names: list[str]) -> str:
    """MSSQL only — fetch schema for requested tables, cache per table."""
    missing = [t for t in table_names if t not in _schema_cache]
    if missing:
        print(f"Fetching schema from DB for: {missing}")
        fresh = get_schema_for_tables(missing)
        _schema_cache.update(fresh)
    else:
        print(f"Cache hit! No DB fetch needed for: {table_names}")
    return "\n".join(_schema_cache[t] for t in table_names if t in _schema_cache)


def identify_relevant_tables(user_question: str, all_tables: list[str]) -> list[str]:
    """Gemini — receives only table names, picks 2-3 relevant ones."""
    table_list = "\n".join(all_tables)

    prompt = f"""You are a database assistant. Identify which tables are needed to answer the user question.

Available tables:
{table_list}

User question: {user_question}

Instructions:
- Return ONLY a JSON array of table names from the list above
- Do NOT invent table names
- Pick minimum tables needed (usually 1-3)
- Example: ["[dbo].[Customers]", "[dbo].[Orders]"]
- Return ONLY the JSON array, nothing else
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    raw = re.sub(r"```(?:json)?", "", response.text.strip()).strip("` \n")

    try:
        tables = json.loads(raw)
        valid = [t for t in tables if t in all_tables]
        print(f"Relevant tables identified: {valid}")
        return valid if valid else all_tables[:5]
    except Exception:
        print(f"Failed to parse table list: {raw}")
        return all_tables[:5]


def generate_sql(user_question: str, schema: str, relevant_tables: list[str]) -> str:
    """Gemini — receives focused schema of 2-3 tables, generates SQL."""
    prompt = f"""You are an expert SQL Server query generator.

Database schema:
{schema}

Rules:
- ONLY use these tables: {', '.join(relevant_tables)}
- Do NOT use any other table names
- Return ONLY the SQL query, no explanation, no markdown, no backticks

User question: {user_question}
"""
    print(f"Sending schema of {len(relevant_tables)} tables to Gemini...")

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    sql = re.sub(r"```(?:sql)?", "", response.text.strip()).strip("` \n")
    print(f"Generated SQL: {sql}")
    return sql


def identify_viz_fields(user_question: str, columns: list[str], rows: list) -> dict:
    """Gemini — receives columns + 3 sample rows, decides chart type and fields."""
    sample = rows[:3] if rows else []
    sample_text = "\n".join(str(dict(zip(columns, row))) for row in sample)

    prompt = f"""You are a data visualization assistant.

User question: {user_question}

Available columns: {columns}

Sample data (first 3 rows):
{sample_text}

Decide the best visualization for this data.

Return ONLY a JSON object like this:
{{
  "chart_type": "bar",
  "x_column": "CustomerName",
  "y_column": "TotalAmount",
  "color_column": null,
  "title": "Total Amount by Customer"
}}

Chart type must be one of: bar, line, pie, scatter, histogram, table
If data is not suitable for any chart, use "table".
Return ONLY the JSON object, nothing else.
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    raw = re.sub(r"```(?:json)?", "", response.text.strip()).strip("` \n")

    try:
        viz_config = json.loads(raw)
        print(f"Viz config from Gemini: {viz_config}")
        return viz_config
    except Exception:
        print(f"Failed to parse viz config: {raw}")
        return {
            "chart_type": "table",
            "x_column": columns[0] if columns else None,
            "y_column": columns[1] if len(columns) > 1 else None,
            "color_column": None,
            "title": user_question
        }


def ask(user_question: str) -> dict:
    """Full pipeline: question → relevant tables → schema → SQL → results → viz fields."""
    try:
        # Step 1: MSSQL — get all table names (cached after first call)
        all_tables = get_all_tables()
        print(f"\n{'='*60}")
        print(f"Question: {user_question}")
        print(f"Total tables in DB: {len(all_tables)}")

        # Step 2: Gemini — pick relevant tables from names only
        relevant_tables = identify_relevant_tables(user_question, all_tables)
        print(f"Relevant tables selected: {len(relevant_tables)} → {relevant_tables}")

        # Step 3: MSSQL — load schema for relevant tables only (cached)
        cached_before = len(_schema_cache)
        schema = get_cached_schema(relevant_tables)
        cached_after = len(_schema_cache)
        print(f"Schema cache: {cached_before} → {cached_after} tables")
        if cached_after > cached_before:
            print(f"Newly fetched from DB: {cached_after - cached_before} tables")
        else:
            print(f"All from cache — zero DB hit!")

        # Step 4: Gemini — generate SQL using focused schema
        sql = generate_sql(user_question, schema, relevant_tables)
        print(f"SQL: {sql}")

        # Step 5: MSSQL — run the query
        columns, rows = run_query(sql)
        print(f"Query returned {len(rows)} rows x {len(columns)} columns")

        # Step 6: Gemini — decide which fields and chart type to visualize
        viz_config = identify_viz_fields(user_question, columns, rows)

        print(f"{'='*60}\n")

        return {
            "success":         True,
            "question":        user_question,
            "relevant_tables": relevant_tables,
            "sql":             sql,
            "columns":         columns,
            "rows":            rows,
            "viz_config":      viz_config,
        }
    except Exception as e:
        print(f"Error: {e}")
        return {
            "success":  False,
            "question": user_question,
            "sql":      "",
            "error":    str(e),
        }