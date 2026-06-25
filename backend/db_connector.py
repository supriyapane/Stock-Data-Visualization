import pyodbc
import re
from config import DB_CONFIG


def get_connection():
    conn_str = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']},{DB_CONFIG['port']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"UID={DB_CONFIG['username']};"
        f"PWD={DB_CONFIG['password']};"
        f"TrustServerCertificate=yes;"
        f"Connection Timeout=30;"
    )
    return pyodbc.connect(conn_str)


def get_table_names() -> list[str]:
    """MSSQL only — return all table names as [schema].[table] format."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT TABLE_SCHEMA, TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_SCHEMA, TABLE_NAME
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [f"[{s}].[{t}]" for s, t in rows]


def get_schema_for_tables(table_names: list[str]) -> dict[str, str]:
    """MSSQL only — return schema for requested tables only."""
    conn = get_connection()
    cursor = conn.cursor()
    result = {}
    for full_name in table_names:
        match = re.match(r'\[(.+?)\]\.\[(.+?)\]', full_name)
        if match:
            schema, table = match.group(1), match.group(2)
        else:
            schema, table = 'dbo', full_name.strip('[]')
        cursor.execute("""
            SELECT COLUMN_NAME, DATA_TYPE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
            ORDER BY ORDINAL_POSITION
        """, (schema, table))
        cols = cursor.fetchall()
        col_defs = ", ".join(f"{c[0]} ({c[1]})" for c in cols)
        result[full_name] = f"Table {full_name}: {col_defs}"
    cursor.close()
    conn.close()
    return result


def run_query(sql: str) -> tuple[list, list]:
    """MSSQL only — execute SQL and return columns + rows."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        rows = [list(row) for row in cursor.fetchall()]
        return columns, rows
    except Exception as e:
        raise Exception(f"Query failed: {e}")
    finally:
        cursor.close()
        conn.close()