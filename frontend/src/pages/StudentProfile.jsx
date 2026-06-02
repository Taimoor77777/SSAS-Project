// import { useEffect, useState } from "react";
// import { useSearchParams } from "react-router-dom";
// import RadarChart from "../components/RadarChart";
// import ScoreCard from "../components/ScoreCard";
// import {
//   LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
// } from "recharts";

// const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

// const DIMENSIONS = [
//   "communication", "teamwork", "adaptability", "leadership",
//   "emotional_intelligence", "critical_thinking", "creative_thinking",
// ];

// export default function StudentProfile() {
//   const [params]           = useSearchParams();
//   const studentId          = params.get("id");
//   const studentName        = params.get("name") ?? "Student";

//   const [scores,    setScores]    = useState([]);
//   const [deltas,    setDeltas]    = useState({});
//   const [narrative, setNarrative] = useState([]);
//   const [loading,   setLoading]   = useState(true);
//   const [error,     setError]     = useState(null);

//   useEffect(() => {
//     if (!studentId) return;
//     async function load() {
//       try {
//         const [scRes, dlRes, naRes] = await Promise.all([
//           fetch(`${API}/students/${studentId}/scores`),
//           fetch(`${API}/students/${studentId}/delta`),
//           fetch(`${API}/students/${studentId}/narrative`),
//         ]);
//         setScores(await scRes.json());
//         setDeltas(await dlRes.json());
//         setNarrative(await naRes.json());
//       } catch (e) {
//         setError("Failed to load student data.");
//       } finally {
//         setLoading(false);
//       }
//     }
//     load();
//   }, [studentId]);

//   if (!studentId) return <p className="page-error">No student selected. Go back to Cohort Overview.</p>;
//   if (loading)    return <div className="page-loading">Loading profile…</div>;
//   if (error)      return <div className="page-error">{error}</div>;
//   if (!scores.length) return <p className="empty-state">No session scores yet for this student.</p>;

//   const latest     = scores[scores.length - 1];
//   const radarData  = DIMENSIONS.map((d) => ({ dimension: d, value: latest[d] ?? 0 }));
//   const lineData   = scores.map((s) => ({ date: s.date, overall: s.overall }));

//   return (
//     <div className="page">
//       <h1 className="page-title">🎓 {studentName}</h1>

//       {/* Radar */}
//       <div className="card">
//         <h2 className="card-title">Skill Radar — Latest Session</h2>
//         <RadarChart dimensions={radarData} />
//       </div>

//       {/* Score cards */}
//       <div className="card">
//         <h2 className="card-title">Dimension Scores</h2>
//         <div className="score-card-grid">
//           {radarData.map(({ dimension, value }) => (
//             <ScoreCard key={dimension} dimension={dimension} value={value} />
//           ))}
//         </div>
//       </div>

//       {/* Line chart */}
//       {scores.length > 1 && (
//         <div className="card">
//           <h2 className="card-title">Overall Score Over Time</h2>
//           <ResponsiveContainer width="100%" height={220}>
//             <LineChart data={lineData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
//               <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
//               <XAxis dataKey="date" tick={{ fill: "var(--text-secondary)", fontSize: 11 }} />
//               <YAxis domain={[1, 5]} tick={{ fill: "var(--text-secondary)", fontSize: 11 }} />
//               <Tooltip
//                 contentStyle={{
//                   background: "var(--surface)",
//                   border: "1px solid var(--border)",
//                   borderRadius: "8px",
//                   color: "var(--text-primary)",
//                 }}
//               />
//               <Line
//                 type="monotone"
//                 dataKey="overall"
//                 stroke="var(--accent)"
//                 strokeWidth={2}
//                 dot={{ r: 4, fill: "var(--accent)" }}
//               />
//             </LineChart>
//           </ResponsiveContainer>
//         </div>
//       )}

//       {/* AI Narrative */}
//       {narrative.length > 0 && (
//         <div className="card">
//           <h2 className="card-title">🤖 AI Observations</h2>
//           <ul className="narrative-list">
//             {narrative.map((line, i) => (
//               <li key={i}>{line}</li>
//             ))}
//           </ul>
//         </div>
//       )}

//       {/* Delta table */}
//       {Object.keys(deltas).length > 0 && (
//         <div className="card">
//           <h2 className="card-title">Improvement Delta (First → Latest)</h2>
//           <div className="table-wrapper">
//             <table className="data-table">
//               <thead>
//                 <tr>
//                   <th>Dimension</th>
//                   <th>First</th>
//                   <th>Latest</th>
//                   <th>Change</th>
//                   <th>Change %</th>
//                 </tr>
//               </thead>
//               <tbody>
//                 {Object.entries(deltas).map(([dim, v]) => (
//                   <tr key={dim}>
//                     <td>{dim.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}</td>
//                     <td>{Number(v.first).toFixed(2)}</td>
//                     <td>{Number(v.latest).toFixed(2)}</td>
//                     <td>
//                       <span className={`delta ${v.delta >= 0 ? "delta--up" : "delta--down"}`}>
//                         {v.delta >= 0 ? "▲" : "▼"} {Math.abs(v.delta).toFixed(2)}
//                       </span>
//                     </td>
//                     <td>{v["delta_%"]}%</td>
//                   </tr>
//                 ))}
//               </tbody>
//             </table>
//           </div>
//         </div>
//       )}
//     </div>
//   );
// }

import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import RadarChart from "../components/RadarChart";
import ScoreCard from "../components/ScoreCard";
import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid,
} from "recharts";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

const DIMENSIONS = [
  "communication", "teamwork", "adaptability", "leadership",
  "emotional_intelligence", "critical_thinking", "creative_thinking",
];

function fmt(str) {
  return str.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

// ── Sub-component: student picker shown when no ID in URL ─────
function StudentPicker({ onSelect }) {
  const [students, setStudents] = useState([]);
  const [search,   setSearch]   = useState("");
  const [loading,  setLoading]  = useState(true);
  const [error,    setError]    = useState(null);

  useEffect(() => {
    fetch(`${API}/students`)
      .then((r) => r.json())
      .then(setStudents)
      .catch(() => setError("Could not load students."))
      .finally(() => setLoading(false));
  }, []);

  const filtered = students.filter((s) =>
    s.name.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) return <div className="page-loading">Loading students…</div>;
  if (error)   return <div className="page-error">{error}</div>;

  return (
    <div className="page">
      <h1 className="page-title">🎓 Student Profiles</h1>
      <p className="page-subtitle">
        Select a student to view their full skill profile and progress history.
      </p>

      <div className="card">
        <input
          className="search-input"
          type="text"
          placeholder="Search by name…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        {filtered.length === 0 ? (
          <p className="empty-state">No students found.</p>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((s) => (
                  <tr key={s.id}>
                    <td>{s.name}</td>
                    <td>{s.email || "—"}</td>
                    <td>
                      <button
                        className="btn-link"
                        onClick={() => onSelect(s)}
                      >
                        View Profile →
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

// ── Sub-component: the actual profile view ────────────────────
function ProfileView({ studentId, studentName, onBack }) {
  const [scores,    setScores]    = useState([]);
  const [deltas,    setDeltas]    = useState({});
  const [narrative, setNarrative] = useState([]);
  const [loading,   setLoading]   = useState(true);
  const [error,     setError]     = useState(null);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [scRes, dlRes, naRes] = await Promise.all([
          fetch(`${API}/students/${studentId}/scores`),
          fetch(`${API}/students/${studentId}/delta`),
          fetch(`${API}/students/${studentId}/narrative`),
        ]);
        setScores(await scRes.json());
        setDeltas(await dlRes.json());
        setNarrative(await naRes.json());
      } catch {
        setError("Failed to load student data.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [studentId]);

  if (loading) return <div className="page-loading">Loading profile…</div>;
  if (error)   return <div className="page-error">{error}</div>;

  const latest    = scores[scores.length - 1];
  const radarData = latest
    ? DIMENSIONS.map((d) => ({ dimension: d, value: latest[d] ?? 0 }))
    : [];
  const lineData  = scores.map((s) => ({ date: s.date, overall: s.overall }));

  return (
    <div className="page">

      {/* Back button — only shown when accessed directly (not via cohort deep link) */}
      {onBack && (
        <button className="btn-back" onClick={onBack}>
          ← All Students
        </button>
      )}

      <h1 className="page-title">🎓 {studentName}</h1>

      {/* Overall delta banner — shown as soon as there's any session data */}
{scores.length > 0 && (() => {
  const overall = deltas["overall"];
  if (!overall) return null;

  const hasChange = overall.delta !== null && overall.delta !== undefined;
  const d = overall.delta;
  const bannerClass = !hasChange ? "banner--neutral"
                    : d > 0     ? "banner--up"
                    : d < 0     ? "banner--down"
                    :             "banner--neutral";
  return (
    <div className={`overall-banner ${bannerClass}`}>
      <span className="banner-label">Overall Score</span>
      <span className="banner-value">{Number(overall.latest).toFixed(2)} / 5</span>
      {hasChange && (
        <span className="banner-delta">
          {d > 0 ? `▲ +${d.toFixed(2)} since baseline`
                 : d < 0 ? `▼ ${d.toFixed(2)} since baseline`
                 : "No change since baseline"}
        </span>
      )}
    </div>
  );
})()}

      {scores.length === 0 ? (
        <div className="card">
          <p className="empty-state">No session scores yet for this student.</p>
        </div>
      ) : (
        <>
          {/* Radar */}
          <div className="card">
            <h2 className="card-title">Skill Radar — Latest Session</h2>
            <RadarChart dimensions={radarData} />
          </div>

          {/* Score cards */}
          <div className="card">
            <h2 className="card-title">Dimension Scores</h2>
            <div className="score-card-grid">
              {radarData.map(({ dimension, value }) => (
                <ScoreCard key={dimension} dimension={dimension} value={value} />
              ))}
            </div>
          </div>

          {/* Line chart */}
          {scores.length > 1 && (
            <div className="card">
              <h2 className="card-title">Overall Score Over Time</h2>
              <ResponsiveContainer width="100%" height={220}>
                <LineChart data={lineData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                  <XAxis dataKey="date" tick={{ fill: "var(--text-secondary)", fontSize: 11 }} />
                  <YAxis domain={[1, 5]} tick={{ fill: "var(--text-secondary)", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      background:   "var(--surface)",
                      border:       "1px solid var(--border)",
                      borderRadius: "8px",
                      color:        "var(--text-primary)",
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="overall"
                    stroke="var(--accent)"
                    strokeWidth={2}
                    dot={{ r: 4, fill: "var(--accent)" }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Narrative */}
          {narrative.length > 0 && (
            <div className="card">
              <h2 className="card-title">🤖 AI Observations</h2>
              <ul className="narrative-list">
                {narrative.map((line, i) => <li key={i}>{line}</li>)}
              </ul>
            </div>
          )}

          {/* Delta table */}
          {Object.keys(deltas).length > 0 && (
            <div className="card">
              <h2 className="card-title">Improvement Delta (First → Latest)</h2>
              <div className="table-wrapper">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Dimension</th>
                      <th>First</th>
                      <th>Latest</th>
                      <th>Change</th>
                      <th>Change %</th>
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(deltas).map(([dim, v]) => (
                      <tr key={dim}>
                        <td>{fmt(dim)}</td>
                        <td>{Number(v.first).toFixed(2)}</td>
                        <td>{Number(v.latest).toFixed(2)}</td>
                        <td>
                          <span className={`delta ${v.delta >= 0 ? "delta--up" : "delta--down"}`}>
                            {v.delta >= 0 ? "▲" : "▼"} {Math.abs(v.delta).toFixed(2)}
                          </span>
                        </td>
                        <td>{v["delta_%"]}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

// ── Main export: decides which mode to render ─────────────────
export default function StudentProfile() {
  const [params] = useSearchParams();

  // Params passed from CohortOverview navigation
  const urlId   = params.get("id");
  const urlName = params.get("name");

  // State for when student is selected directly from the picker
  const [selected, setSelected] = useState(null);

  // If URL has params → deep link mode, go straight to profile
  if (urlId) {
    return (
      <ProfileView
        studentId={urlId}
        studentName={urlName ?? "Student"}
        onBack={null}   // no back button — came from cohort, use browser back
      />
    );
  }

  // If a student was selected from the picker → show their profile
  if (selected) {
    return (
      <ProfileView
        studentId={selected.id}
        studentName={selected.name}
        onBack={() => setSelected(null)}  // back button returns to picker
      />
    );
  }

  // Default → show the picker
  return <StudentPicker onSelect={setSelected} />;
}