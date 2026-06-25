import { useState } from "react";

export default function SqlDisplay({ sql }) {
  const [show, setShow] = useState(false);

  return (
    <div style={styles.wrapper}>
      <button onClick={() => setShow(!show)} style={styles.toggle}>
        {show ? "▼ Hide SQL" : "▶ Show Generated SQL"}
      </button>
      {show && (
        <pre style={styles.code}>{sql}</pre>
      )}
    </div>
  );
}

const styles = {
  wrapper: {
    background: "#4f9eff",
    borderRadius: "10px",
    border: "1px solid #4f9eff",
    overflow: "hidden",
  },
  toggle: {
    width: "100%",
    padding: "12px 16px",
    background: "transparent",
    border: "none",
    color: "#ffffff",
    textAlign: "left",
    cursor: "pointer",
    fontSize: "0.9rem",
  },
  code: {
    padding: "16px",
    color: "#ffffff",
    fontSize: "0.85rem",
    overflowX: "auto",
    borderTop: "1px solid #ffffff",
    whiteSpace: "pre-wrap",
  },
};