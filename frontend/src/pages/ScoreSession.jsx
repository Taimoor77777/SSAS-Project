// import { useEffect, useState } from "react";
// import VoiceRecorder from "../components/VoiceRecorder";

// const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

// const SESSION_TYPES = ["debate", "presentation", "roleplay", "group_activity"];

// export default function ScoreSession() {
//   const [sessionType,  setSessionType]  = useState("debate");
//   const [sessionNotes, setSessionNotes] = useState("");
//   const [sessionId,    setSessionId]    = useState(null);
//   const [students,     setStudents]     = useState([]);
//   const [remarks,      setRemarks]      = useState({});  // { [studentId]: string }
//   const [scores,       setScores]       = useState({});  // { [studentId]: object }
//   const [scoring,      setScoring]      = useState({});  // { [studentId]: bool }
//   const [creating,     setCreating]     = useState(false);
//   const [error,        setError]        = useState(null);

//   // Load students once a session exists
//   useEffect(() => {
//     if (!sessionId) return;
//     fetch(`${API}/students`)
//       .then((r) => r.json())
//       .then(setStudents)
//       .catch(() => setError("Failed to load students."));
//   }, [sessionId]);

//   async function handleCreateSession(e) {
//     e.preventDefault();
//     setCreating(true);
//     setError(null);
//     try {
//       const res = await fetch(`${API}/sessions`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ session_type: sessionType, notes: sessionNotes }),
//       });
//       const data = await res.json();
//       setSessionId(data.session_id);
//     } catch {
//       setError("Failed to create session.");
//     } finally {
//       setCreating(false);
//     }
//   }

//   async function handleScore(studentId) {
//     const remark = remarks[studentId] ?? "";
//     if (!remark.trim()) return alert("Please enter a remark first.");
//     setScoring((prev) => ({ ...prev, [studentId]: true }));
//     try {
//       const res = await fetch(`${API}/sessions/${sessionId}/score`, {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({ student_id: studentId, remark }),
//       });
//       const data = await res.json();
//       setScores((prev) => ({ ...prev, [studentId]: data }));
//     } catch {
//       alert("Scoring failed.");
//     } finally {
//       setScoring((prev) => ({ ...prev, [studentId]: false }));
//     }
//   }

//   function handleVoiceBlob(studentId, blob) {
//     // Future: upload blob to /transcribe endpoint and fill the remark textarea
//     console.log(`Got audio blob for student ${studentId}`, blob);
//   }

//   return (
//     <div className="page">
//       <h1 className="page-title">✍️ Score a Session</h1>

//       {!sessionId ? (
//         <div className="card">
//           <h2 className="card-title">Create a New Session</h2>
//           <form onSubmit={handleCreateSession} className="form-stack">
//             <div className="form-group">
//               <label htmlFor="session-type">Session Type</label>
//               <select
//                 id="session-type"
//                 value={sessionType}
//                 onChange={(e) => setSessionType(e.target.value)}
//               >
//                 {SESSION_TYPES.map((t) => (
//                   <option key={t} value={t}>
//                     {t.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
//                   </option>
//                 ))}
//               </select>
//             </div>
//             <div className="form-group">
//               <label htmlFor="session-notes">Session Notes (optional)</label>
//               <input
//                 id="session-notes"
//                 type="text"
//                 value={sessionNotes}
//                 onChange={(e) => setSessionNotes(e.target.value)}
//                 placeholder="e.g. Q3 debate round 1"
//               />
//             </div>
//             {error && <p className="form-error">{error}</p>}
//             <button className="btn btn--primary" type="submit" disabled={creating}>
//               {creating ? "Creating…" : "Create Session"}
//             </button>
//           </form>
//         </div>
//       ) : (
//         <>
//           <div className="session-badge">
//             Session active: <code>{sessionId}</code>
//           </div>

//           {students.length === 0 && (
//             <p className="empty-state">No students found. Import a roster first.</p>
//           )}

//           {students.map((student) => {
//             const { id, name } = student;
//             const result = scores[id];
//             const isScoring = scoring[id];

//             return (
//               <details key={id} className="student-expander">
//                 <summary className="student-expander__summary">
//                   📝 {name}
//                 </summary>
//                 <div className="student-expander__body">
//                   <div className="form-group">
//                     <label>Trainer remark for {name}</label>
//                     <textarea
//                       rows={3}
//                       value={remarks[id] ?? ""}
//                       onChange={(e) =>
//                         setRemarks((prev) => ({ ...prev, [id]: e.target.value }))
//                       }
//                       placeholder={`Write your observation of ${name}…`}
//                     />
//                   </div>

//                   <VoiceRecorder
//                     onRecordingComplete={(blob) => handleVoiceBlob(id, blob)}
//                   />

//                   <button
//                     className="btn btn--primary mt-2"
//                     onClick={() => handleScore(id)}
//                     disabled={isScoring}
//                   >
//                     {isScoring ? "Scoring…" : `Score ${name}`}
//                   </button>

//                   {result && (
//                     <div className="score-result">
//                       <p className="score-result__overall">
//                         Overall: <strong>{result.overall} / 5</strong>
//                       </p>
//                       <pre className="score-result__json">
//                         {JSON.stringify(result, null, 2)}
//                       </pre>
//                     </div>
//                   )}
//                 </div>
//               </details>
//             );
//           })}
//         </>
//       )}
//     </div>
//   );
// }

import { useEffect, useState } from "react";
import VoiceRecorder from "../components/VoiceRecorder";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const SESSION_TYPES = ["debate", "presentation", "roleplay", "group_activity"];
const LS_KEY = "ssas_active_session"; // localStorage key

function fmt(str) {
  return str.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

// ── Sub-component: session picker / creator ───────────────────
function SessionGate({ onSessionReady }) {
  const [sessions,     setSessions]     = useState([]);
  const [sessionType,  setSessionType]  = useState("debate");
  const [sessionNotes, setSessionNotes] = useState("");
  const [creating,     setCreating]     = useState(false);
  const [loading,      setLoading]      = useState(true);
  const [error,        setError]        = useState(null);
  const [view,         setView]         = useState("list"); // "list" | "create"

  // Load all existing sessions
  useEffect(() => {
    fetch(`${API}/sessions`)
      .then((r) => r.json())
      .then((data) => {
        // Sort newest first
        const sorted = [...data].sort(
          (a, b) => new Date(b.date) - new Date(a.date)
        );
        setSessions(sorted);
      })
      .catch(() => setError("Failed to load sessions."))
      .finally(() => setLoading(false));
  }, []);

  async function handleCreate(e) {
    e.preventDefault();
    setCreating(true);
    setError(null);
    try {
      const res = await fetch(`${API}/sessions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_type: sessionType, notes: sessionNotes }),
      });
      const data = await res.json();
      // Persist to localStorage so it survives navigation
      localStorage.setItem(LS_KEY, data.session_id);
      onSessionReady(data.session_id);
    } catch {
      setError("Failed to create session.");
    } finally {
      setCreating(false);
    }
  }

  function handleResume(session) {
    localStorage.setItem(LS_KEY, session.session_id);
    onSessionReady(session.session_id);
  }

  if (loading) return <div className="page-loading">Loading sessions…</div>;

  return (
    <div className="page">
      <h1 className="page-title">✍️ Score a Session</h1>

      {/* Tab toggle */}
      <div className="tab-row">
        <button
          className={`tab-btn ${view === "list" ? "tab-btn--active" : ""}`}
          onClick={() => setView("list")}
        >
          Resume a Session
        </button>
        <button
          className={`tab-btn ${view === "create" ? "tab-btn--active" : ""}`}
          onClick={() => setView("create")}
        >
          + New Session
        </button>
      </div>

      {/* ── Existing sessions list ── */}
      {view === "list" && (
        <div className="card">
          <h2 className="card-title">Previous Sessions</h2>

          {sessions.length === 0 ? (
            <p className="empty-state">
              No sessions yet.{" "}
              <button className="btn-link" onClick={() => setView("create")}>
                Create your first one →
              </button>
            </p>
          ) : (
            <div className="table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Type</th>
                    <th>Notes</th>
                    <th>ID</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {sessions.map((s) => (
                    <tr key={s.session_id}>
                      <td>{s.date}</td>
                      <td>{fmt(s.type ?? "")}</td>
                      <td>{s.notes || <span className="muted">—</span>}</td>
                      <td><code className="muted">{s.session_id}</code></td>
                      <td>
                        <button
                          className="btn btn--sm btn--primary"
                          onClick={() => handleResume(s)}
                        >
                          Resume →
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* ── Create new session ── */}
      {view === "create" && (
        <div className="card">
          <h2 className="card-title">New Session</h2>
          <form onSubmit={handleCreate} className="form-stack">
            <div className="form-group">
              <label htmlFor="session-type">Session Type</label>
              <select
                id="session-type"
                value={sessionType}
                onChange={(e) => setSessionType(e.target.value)}
              >
                {SESSION_TYPES.map((t) => (
                  <option key={t} value={t}>{fmt(t)}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="session-notes">Notes (optional)</label>
              <input
                id="session-notes"
                type="text"
                value={sessionNotes}
                onChange={(e) => setSessionNotes(e.target.value)}
                placeholder="e.g. Week 3 — persuasive speaking"
              />
            </div>
            {error && <p className="form-error">{error}</p>}
            <button
              className="btn btn--primary"
              type="submit"
              disabled={creating}
            >
              {creating ? "Creating…" : "Create Session"}
            </button>
          </form>
        </div>
      )}
    </div>
  );
}

// ── Sub-component: active scoring panel ───────────────────────
function ScoringPanel({ sessionId, onChangeSession }) {
  const [students, setStudents] = useState([]);
  const [remarks,  setRemarks]  = useState({});
  const [scores,   setScores]   = useState({});
  const [scoring,  setScoring]  = useState({});
  const [session,  setSession]  = useState(null);
  const [error,    setError]    = useState(null);

  // Load session info + students + any previously saved scores for this session
  useEffect(() => {
    async function load() {
      try {
        const [studRes, sessRes] = await Promise.all([
          fetch(`${API}/students`),
          fetch(`${API}/sessions/${sessionId}`),
        ]);
        setStudents(await studRes.json());
        setSession(await sessRes.json());
      } catch {
        setError("Failed to load session data.");
      }
    }
    load();
  }, [sessionId]);

  async function handleScore(studentId) {
    const remark = remarks[studentId] ?? "";
    if (!remark.trim()) return alert("Please enter or record a remark first.");
    setScoring((prev) => ({ ...prev, [studentId]: true }));
    try {
      const res = await fetch(`${API}/sessions/${sessionId}/score`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ student_id: studentId, remark }),
      });
      const data = await res.json();
      setScores((prev) => ({ ...prev, [studentId]: data }));
    } catch {
      alert("Scoring failed. Check your backend.");
    } finally {
      setScoring((prev) => ({ ...prev, [studentId]: false }));
    }
  }

  async function handleTranscribe(studentId, blob) {
    try {
      const formData = new FormData();
      formData.append("file", blob, "remark.webm");
      const res = await fetch(`${API}/transcribe`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      setRemarks((prev) => ({ ...prev, [studentId]: data.text }));
    } catch {
      alert("Transcription failed.");
    }
  }

  // Clears localStorage and goes back to session picker
  function handleChangeSession() {
    localStorage.removeItem(LS_KEY);
    onChangeSession();
  }

  if (error) return <div className="page-error">{error}</div>;

  return (
    <div className="page">
      <h1 className="page-title">✍️ Score a Session</h1>

      {/* Active session info bar */}
      <div className="session-info-bar">
        <div className="session-info-bar__left">
          <span className="session-badge">
            {session ? fmt(session.type ?? "") : "Loading…"}
          </span>
          <span className="session-meta">
            {session?.date && `${session.date}`}
            {session?.notes && ` · ${session.notes}`}
          </span>
          <code className="session-id">{sessionId}</code>
        </div>
        <button className="btn btn--sm btn--ghost" onClick={handleChangeSession}>
          ← Change Session
        </button>
      </div>

      {students.length === 0 && (
        <p className="empty-state">No students found. Import a roster first.</p>
      )}

      {students.map((student) => {
        const { id, name } = student;
        const result    = scores[id];
        const isScoring = scoring[id];
        const isScored  = !!result;

        return (
          <details key={id} className={`student-expander ${isScored ? "student-expander--scored" : ""}`}>
            <summary className="student-expander__summary">
              {isScored ? "✅" : "📝"} {name}
              {isScored && (
                <span className="student-expander__badge">
                  {result.overall} / 5
                </span>
              )}
            </summary>
            <div className="student-expander__body">

              {/* Voice recorder */}
              <VoiceRecorder
                onRecordingComplete={(blob) => handleTranscribe(id, blob)}
              />

              {/* Remark textarea — auto-filled after transcription */}
              <div className="form-group">
                <label>Trainer remark for {name}</label>
                <textarea
                  rows={3}
                  value={remarks[id] ?? ""}
                  onChange={(e) =>
                    setRemarks((prev) => ({ ...prev, [id]: e.target.value }))
                  }
                  placeholder={`Record your voice note above, or type your observation of ${name} here…`}
                />
              </div>

              <button
                className="btn btn--primary mt-2"
                onClick={() => handleScore(id)}
                disabled={isScoring}
              >
                {isScoring ? "Scoring…" : `Score ${name}`}
              </button>

              {/* Score result */}
              {result && (
                <div className="score-result">
                  <p className="score-result__overall">
                    Overall: <strong>{result.overall} / 5</strong>
                  </p>
                  <div className="score-result__grid">
                    {Object.entries(result)
                      .filter(([k]) => k !== "overall")
                      .map(([dim, val]) => (
                        <div key={dim} className="score-result__item">
                          <span className="score-result__dim">{fmt(dim)}</span>
                          <span className="score-result__val">{val}</span>
                        </div>
                      ))}
                  </div>
                </div>
              )}
            </div>
          </details>
        );
      })}
    </div>
  );
}

// ── Main export ───────────────────────────────────────────────
export default function ScoreSession() {
  // Restore last active session from localStorage on mount
  const [sessionId, setSessionId] = useState(
    () => localStorage.getItem(LS_KEY) ?? null
  );

  if (sessionId) {
    return (
      <ScoringPanel
        sessionId={sessionId}
        onChangeSession={() => setSessionId(null)}
      />
    );
  }

  return (
    <SessionGate
      onSessionReady={(id) => setSessionId(id)}
    />
  );
}