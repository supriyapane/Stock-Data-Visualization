import { getHoverColor } from "chart.js/helpers";
import { useState } from "react";

const suggestions = [
  "Show all vehicle ranks",
  "List all insurance ranks",
  "Show front damage parts",
  "Count total tables",
];

export default function ChatInput({ onSubmit, loading }) {
  const [question, setQuestion] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (question.trim()) onSubmit(question.trim());
  };

  return (
    <div style={styles.wrapper}>
      <form onSubmit={handleSubmit} style={styles.form}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your data..."
          style={styles.input}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !question.trim()} style={styles.button}>
          {loading ? "..." : "Ask"}
        </button>
      </form>

      <div style={styles.suggestions}>
        {suggestions.map((s) => (
          <button
            key={s}
            onClick={() => { setQuestion(s); onSubmit(s); }}
            style={styles.chip}
            disabled={loading}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}

const styles = {
  wrapper: { width: "100%" },
  form: {
    display: "flex",
    gap: "10px",
    width: "100%",
  },
  input: {
    flex: 1,
    padding: "14px 18px",
    borderRadius: "10px",
    border: "1px solid #4f9eff",
    background: "#ffffff00",
    color: "#453939",
    fontSize: "1rem",
    outline: "none",
    
  },
  button: {
    padding: "14px 28px",
    borderRadius: "10px",
    border: "none",
    background: "#4f9eff",
    color: "#fff",
    fontSize: "1rem",
    fontWeight: "bold",
    cursor: "pointer",
  },
  suggestions: {
    display: "flex",
    flexWrap: "wrap",
    gap: "8px",
    marginTop: "12px",
  },
  chip: {
    padding: "6px 14px",
    borderRadius: "20px",
    border: "1px solid #6bacfbea",
    background: "#6bacfbea",
    color: "#fff",
    fontSize: "0.8rem",
    cursor: "pointer",
  },
};