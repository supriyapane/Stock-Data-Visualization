export default function TableDisplay({ columns, rows }) {
  if (!rows || rows.length === 0) {
    return <div style={styles.empty}>No data returned.</div>;
  }

  return (
    <div style={styles.wrapper}>
      <div style={styles.header}>
        📋 Results — {rows.length} row{rows.length !== 1 ? "s" : ""}
      </div>
      <div style={styles.tableWrapper}>
        <table style={styles.table}>
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col} style={styles.th}>{col}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i} style={i % 2 === 0 ? styles.rowEven : styles.rowOdd}>
                {row.map((cell, j) => (
                  <td key={j} style={styles.td}>
                    {cell === null ? <span style={styles.null}>NULL</span> : String(cell)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

const styles = {
  wrapper: {
    background: "#1a1f2e",
    borderRadius: "10px",
    border: "1px solid #2a2f3e",
    overflow: "hidden",
  },
  header: {
    padding: "12px 16px",
    borderBottom: "1px solid #2a2f3e",
    color: "#4f9eff",
    fontSize: "0.9rem",
    fontWeight: "bold",
  },
  tableWrapper: {
    overflowX: "auto",
    maxHeight: "400px",
    overflowY: "auto",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    fontSize: "0.85rem",
  },
  th: {
    padding: "10px 16px",
    background: "#12172a",
    color: "#888",
    textAlign: "left",
    fontWeight: "600",
    position: "sticky",
    top: 0,
    whiteSpace: "nowrap",
  },
  td: {
    padding: "10px 16px",
    color: "#e0e0e0",
    borderBottom: "1px solid #1e2535",
    whiteSpace: "nowrap",
  },
  rowEven: { background: "#1a1f2e" },
  rowOdd:  { background: "#161b2a" },
  null:    { color: "#555", fontStyle: "italic" },
  empty:   { padding: "20px", color: "#555", textAlign: "center" },
};