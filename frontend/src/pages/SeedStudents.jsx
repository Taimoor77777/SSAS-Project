import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export default function SeedStudents() {
  const [students, setStudents] = useState([]);
  const [remarks,  setRemarks]  = useState({});  // { [studentId]: string }
  const [saving,   setSaving]   = useState({});   // { [studentId]: bool }
  const [saved,    setSaved]    = useState({});    // { [studentId]: bool }
  const [error,    setError]    = useState(null);

  useEffect(() => {
    fetch(`${API}/students`)
      .then((r) => r.json())
      .then(setStudents)
      .catch(() => setError("Failed to load students."));
  }, []);

  async function handleSeed(studentId, name) {
    const remark = remarks[studentId] ?? "";
    if (!remark.trim()) return alert("Please enter a first impression remark.");
    setSaving((prev) => ({ ...prev, [studentId]: true }));
    try {
      const res = await fetch(`${API}/students/${studentId}/seed`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ remark }),
      });
      if (!res.ok) throw new Error(await res.text());
      setSaved((prev) => ({ ...prev, [studentId]: true }));
    } catch (e) {
      alert(`Failed to seed ${name}: ${e.message}`);
    } finally {
      setSaving((prev) => ({ ...prev, [studentId]: false }));
    }
  }

  if (error) return <p className="page-error">{error}</p>;

  return (
    <div className="page">
      <h1 className="page-title">🌱 Seed Student Baselines</h1>
      <p className="page-subtitle">
        Enter your first impression for each student. This is done <strong>once only</strong> and sets their baseline scores.
      </p>

      {students.length === 0 ? (
        <p className="empty-state">No students found. Import a roster first.</p>
      ) : (
        students.map((student) => {
          const { id, name } = student;
          const isSaving  = saving[id];
          const isDone    = saved[id];

          return (
            <details key={id} className="student-expander">
              <summary className="student-expander__summary">
                🌱 {name}
                {isDone && <span className="badge badge--success ml-2">✓ Saved</span>}
              </summary>
              <div className="student-expander__body">
                <div className="form-group">
                  <label>First impression of {name}</label>
                  <textarea
                    rows={3}
                    value={remarks[id] ?? ""}
                    onChange={(e) =>
                      setRemarks((prev) => ({ ...prev, [id]: e.target.value }))
                    }
                    placeholder={`e.g. ${name} is confident but arguments lack structure…`}
                    disabled={isDone}
                  />
                </div>
                <button
                  className="btn btn--primary"
                  onClick={() => handleSeed(id, name)}
                  disabled={isSaving || isDone}
                >
                  {isSaving ? "Saving…" : isDone ? "✓ Baseline Saved" : `Save baseline for ${name}`}
                </button>
              </div>
            </details>
          );
        })
      )}
    </div>
  );
}
