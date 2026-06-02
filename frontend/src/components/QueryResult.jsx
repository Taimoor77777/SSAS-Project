import { useState } from "react";

function fmt(str) {
  return String(str ?? "—");
}

export default function QueryResult({ result }) {
  const [showSql, setShowSql] = useState(false);

  if (!result) return null;

  const { answer, columns, rows, sql, error } = result;

  return (
    <div className="query-result">

      {/* Answer box */}
      <div className={`answer-box ${error ? "answer-box--error" : "answer-box--ok"}`}>
        <span className="answer-box__icon">{error ? "⚠️" : "🤖"}</span>
        <p className="answer-box__text">{answer}</p>
      </div>

      {/* Data table — only if rows exist */}
      {columns.length > 0 && rows.length > 0 && (
        <div className="card mt-3">
          <h3 className="card-title">Raw Data</h3>
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  {columns.map((col) => (
                    <th key={col}>
                      {col.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((row, i) => (
                  <tr key={i}>
                    {row.map((cell, j) => (
                      <td key={j}>{fmt(cell)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="table-meta">{rows.length} row{rows.length !== 1 ? "s" : ""} returned</p>
        </div>
      )}

      {/* Empty result */}
      {columns.length > 0 && rows.length === 0 && !error && (
        <p className="empty-state mt-2">No matching records found.</p>
      )}

      {/* SQL expander */}
      {sql && (
        <div className="sql-expander mt-2">
          <button
            className="sql-expander__toggle"
            onClick={() => setShowSql((v) => !v)}
          >
            {showSql ? "▲ Hide SQL" : "▼ Show SQL used"}
          </button>
          {showSql && (
            <pre className="sql-expander__code">{sql}</pre>
          )}
        </div>
      )}
    </div>
  );
}