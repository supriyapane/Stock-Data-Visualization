from collections import defaultdict


def detect_chart_type(columns: list, rows: list) -> str:
    """Auto-detect the best chart type based on data shape."""
    if len(columns) == 2:
        # Check if second column is numeric
        try:
            float(rows[0][1])
            return "bar"
        except (ValueError, TypeError, IndexError):
            return "table"
    elif len(columns) >= 3:
        return "line"
    return "table"


def prepare_chart_data(columns: list, rows: list) -> dict:
    """Prepare data in Chart.js-compatible format."""
    chart_type = detect_chart_type(columns, rows)

    if chart_type in ("bar", "line") and len(columns) >= 2:
        labels = [str(row[0]) for row in rows]
        datasets = []

        for i, col in enumerate(columns[1:], start=1):
            data = []
            for row in rows:
                try:
                    data.append(float(row[i]))
                except (ValueError, TypeError):
                    data.append(0)

            datasets.append({
                "label": col,
                "data": data,
                "backgroundColor": f"rgba({50 + i * 60}, {100 + i * 40}, 220, 0.6)",
                "borderColor": f"rgba({50 + i * 60}, {100 + i * 40}, 220, 1)",
                "borderWidth": 2,
                "fill": False,
            })

        return {
            "type": chart_type,
            "labels": labels,
            "datasets": datasets,
        }

    # Fallback: return as table
    return {
        "type": "table",
        "columns": columns,
        "rows": rows,
    }