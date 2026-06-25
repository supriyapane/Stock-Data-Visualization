from flask import Flask, request, jsonify
from flask_cors import CORS
from gemini_agent import ask
from visualizer import auto_visualize

app = Flask(__name__)
CORS(app)


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "Backend is running ✅"})


@app.route("/ask", methods=["POST"])
def ask_question():
    data = request.get_json()

    if not data or "question" not in data:
        return jsonify({"error": "Missing 'question' in request body"}), 400

    question = data["question"].strip()
    if not question:
        return jsonify({"error": "Question cannot be empty"}), 400

    result = ask(question)

    if not result["success"]:
        return jsonify({
            "success": False,
            "error":   result["error"],
            "sql":     result.get("sql", "")
        }), 500

    # Plotly renders using Gemini's field decisions
    chart_json = auto_visualize(
        result["columns"],
        result["rows"],
        result["viz_config"]
    )

    return jsonify({
        "success":    True,
        "question":   result["question"],
        "sql":        result["sql"],
        "columns":    result["columns"],
        "rows":       result["rows"],
        "viz_config": result["viz_config"],
        "chart":      chart_json,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)