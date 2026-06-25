import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import json

def auto_visualize(columns: list, rows: list, viz_config: dict) -> dict:
    """Plotly only — renders chart using fields decided by Gemini."""
    if not rows or not columns:
        return None

    df = pd.DataFrame(rows, columns=columns)

    chart_type  = viz_config.get("chart_type", "table")
    x_col       = viz_config.get("x_column")
    y_col       = viz_config.get("y_column")
    color_col   = viz_config.get("color_column")
    title       = viz_config.get("title", "Query Results")

    print(f"Rendering: {chart_type} | x={x_col} | y={y_col} | color={color_col}")

    fig = None

    try:
        if chart_type == "bar" and x_col and y_col:
            fig = px.bar(df, x=x_col, y=y_col, color=color_col, title=title)

        elif chart_type == "line" and x_col and y_col:
            fig = px.line(df, x=x_col, y=y_col, color=color_col, title=title)

        elif chart_type == "pie" and x_col and y_col:
            fig = px.pie(df, names=x_col, values=y_col, title=title)

        elif chart_type == "scatter" and x_col and y_col:
            fig = px.scatter(df, x=x_col, y=y_col, color=color_col, title=title)

        elif chart_type == "histogram" and x_col:
            fig = px.histogram(df, x=x_col, color=color_col, title=title)

    except Exception as e:
        print(f"Chart rendering failed: {e}, falling back to table")

    # Fallback → plain table
    if fig is None:
        fig = go.Figure(data=[go.Table(
            header=dict(
                values=columns,
                fill_color='#075985',
                font=dict(color='white')
            ),
            cells=dict(values=[df[c].tolist() for c in columns])
        )])
        fig.update_layout(title=title)

    fig.update_layout(
        template="plotly_white",
        margin=dict(l=20, r=20, t=50, b=20),
    )

    return json.loads(fig.to_json())