import { useState } from "react";
import QueryResult from "../components/QueryResult";
import { askQuestion } from "../api/client";

const EXAMPLE_QUESTIONS = [
  "Who improved the most overall?",
  "Which students have a communication score below 3?",
  "Who has the highest leadership score?",
  "Which session type produced the best results?",
  "How many sessions has each student attended?",
  "Who is at risk of no improvement?",
  "Show me everyone below 3 in adaptability",
];

export default function AskQuestion() {
  const [question, setQuestion]   = useState("");
  const [result,   setResult]     = useState(null);
  const [loading,  setLoading]    = useState(false);
  const [history,  setHistory]    = useState([]); // past Q&A pairs

  async function handleAsk(q) {
    const query = (q ?? question).trim();
    if (!query) return;

    setLoading(true);
    setResult(null);

    try {
      const data = await askQuestion(query);
      setResult(data);
      // Prepend to history
      setHistory((prev) => [{ question: query, result: data }, ...prev].slice(0, 10));
    } catch (e) {
      setResult({
        question: query,
        answer:   `Request failed: ${e.message}`,
        columns:  [],
        rows:     [],
        sql:      null,
        error:    e.message,
      });
    } finally {
      setLoading(false);
    }
  }

  function handleExampleClick(q) {
    setQuestion(q);
    handleAsk(q);
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleAsk();
    }
  }

  return (
    <div className="page">
      <h1 className="page-title">💬 Ask a Question</h1>
      <p className="page-subtitle">
        Ask anything about your students in plain English — the AI will query
        the database and answer directly.
      </p>

      {/* Input area */}
      <div className="card">
        <div className="ask-input-row">
          <textarea
            className="ask-textarea"
            rows={2}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="e.g. Who improved the most this week?"
          />
          <button
            className="btn btn--primary ask-btn"
            onClick={() => handleAsk()}
            disabled={loading || !question.trim()}
          >
            {loading ? (
              <span className="ask-btn__spinner" />
            ) : (
              "Ask →"
            )}
          </button>
        </div>

        {/* Example chips */}
        <div className="example-chips">
          <span className="example-chips__label">Try:</span>
          {EXAMPLE_QUESTIONS.map((q) => (
            <button
              key={q}
              className="chip"
              onClick={() => handleExampleClick(q)}
              disabled={loading}
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Loading state */}
      {loading && (
        <div className="card thinking-card">
          <div className="thinking-dots">
            <span /><span /><span />
          </div>
          <p className="thinking-text">Thinking…</p>
        </div>
      )}

      {/* Latest result */}
      {!loading && result && (
        <div className="card mt-3">
          <p className="result-question">"{result.question}"</p>
          <QueryResult result={result} />
        </div>
      )}

      {/* History */}
      {history.length > 1 && (
        <div className="card mt-3">
          <h2 className="card-title">Previous Questions</h2>
          <div className="history-list">
            {history.slice(1).map((item, i) => (
              <details key={i} className="history-item">
                <summary className="history-item__summary">
                  <span className="history-item__q">"{item.question}"</span>
                  <span className="history-item__preview">
                    {item.result.answer?.slice(0, 80)}…
                  </span>
                </summary>
                <div className="history-item__body">
                  <QueryResult result={item.result} />
                </div>
              </details>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}