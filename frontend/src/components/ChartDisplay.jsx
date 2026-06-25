import { useEffect, useRef } from "react";

export default function ChartDisplay({ chart }) {
  const divRef = useRef(null);

  useEffect(() => {
    if (!chart || !divRef.current) return;

    let plotData;
    try {
      plotData = typeof chart === "string" ? JSON.parse(chart) : chart;
    } catch (e) {
      console.error("Failed to parse chart JSON:", e);
      return;
    }

    // Dynamically import Plotly to avoid SSR/module issues
    import("plotly.js-dist-min").then((Plotly) => {
      Plotly.newPlot(divRef.current, plotData.data, {
        ...plotData.layout,
        paper_bgcolor: "transparent",
        plot_bgcolor: "transparent",
        font: { color: "#e0e0e0" },
        autosize: true,
        margin: { l: 40, r: 20, t: 50, b: 40 },
      }, {
        responsive: true,
        displayModeBar: false,
      });
    });

    // Cleanup on unmount
    return () => {
      import("plotly.js-dist-min").then((Plotly) => {
        if (divRef.current) Plotly.purge(divRef.current);
      });
    };
  }, [chart]);

  if (!chart) return null;

  return (
    <div style={styles.wrapper}>
      <div style={styles.header}>📊 Chart</div>
      <div style={styles.canvasWrapper}>
        <div ref={divRef} style={{ width: "100%", height: "400px" }} />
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
  canvasWrapper: { padding: "20px" },
};