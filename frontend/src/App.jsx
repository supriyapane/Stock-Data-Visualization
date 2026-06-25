import { useState } from "react";
import ChatInput from "./components/ChatInput";
import SqlDisplay from "./components/SqlDisplay";
import TableDisplay from "./components/TableDisplay";
import ChartDisplay from "./components/ChartDisplay";
import "./App.css";

export default function App() {
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState(null);
  const [result, setResult]     = useState(null);

  const handleQuestion = async (question) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await fetch("http://127.0.0.1:5000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      const data = await res.json();

      if (!data.success) {
        setError(data.error || "Something went wrong.");
      } else {
        setResult(data);
      }
    } catch (err) {
      setError("Cannot connect to backend. Make sure it is running on port 5000.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <div className="header">
        <h1> Data Visualisation</h1>
      </div>

      <ChatInput onSubmit={handleQuestion} loading={loading} />

      {loading && <div className="loading">⏳ Generating SQL and fetching data...</div>}

      {error && (
        <div className="error-box">❌ {error}</div>
      )}

      {result && (
        <div className="results">
          <SqlDisplay sql={result.sql} />
          <ChartDisplay chart={result.chart} />
          {result && (
  <div>
    <pre style={{color: "white", fontSize: "10px"}}>
      {JSON.stringify(result.chart, null, 2).slice(0, 500)}
    </pre>
  </div>
)}
          <TableDisplay columns={result.columns} rows={result.rows} />
        </div>
      )}
    </div>
  );
}