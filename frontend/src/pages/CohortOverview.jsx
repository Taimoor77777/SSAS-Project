import { useEffect, useState } from "react";
import StudentTable from "../components/StudentTable";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from "recharts";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export default function CohortOverview() {
  const [summary, setSummary]   = useState([]);
  const [impact,  setImpact]    = useState(null);
  const [loading, setLoading]   = useState(true);
  const [error,   setError]     = useState(null);

  useEffect(() => {
    async function load() {
      try {
        const [sumRes, impRes] = await Promise.all([
          fetch(`${API}/cohort/summary`),
          fetch(`${API}/cohort/impact`),
        ]);
        const sumData = await sumRes.json();
        const impData = await impRes.json();
        setSummary(sumData);
        setImpact(impData.score);
      } catch (e) {
        setError("Failed to load cohort data.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  const topStudent = summary[0] ?? null;

  const barData = summary.map((s) => ({
    name: s.name,
    score: s.latestOverall,
    improvement: s.improvement,
  }));

  function barColor(improvement) {
    if (improvement >= 1) return "#4ade80";
    if (improvement >= 0) return "#facc15";
    return "#f87171";
  }

  if (loading) return <div className="page-loading">Loading cohort…</div>;
  if (error)   return <div className="page-error">{error}</div>;

  return (
    <div className="page">
      <h1 className="page-title">Cohort Overview</h1>

      {/* KPI cards */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <p className="kpi-label">Trainer Impact Score</p>
          <p className="kpi-value">{impact ?? "—"} <span>/ 5</span></p>
        </div>
        <div className="kpi-card">
          <p className="kpi-label">Students Tracked</p>
          <p className="kpi-value">{summary.length}</p>
        </div>
        {topStudent && (
          <div className="kpi-card kpi-card--highlight">
            <p className="kpi-label">Most Improved</p>
            <p className="kpi-value">{topStudent.name}</p>
            <p className="kpi-sub">+{Number(topStudent.improvement).toFixed(2)} pts</p>
          </div>
        )}
      </div>

      {/* Bar chart */}
      {barData.length > 0 && (
        <div className="card">
          <h2 className="card-title">Overall Score Distribution</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={barData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <XAxis dataKey="name" tick={{ fill: "var(--text-secondary)", fontSize: 12 }} />
              <YAxis domain={[1, 5]} tick={{ fill: "var(--text-secondary)", fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  background: "var(--surface)",
                  border: "1px solid var(--border)",
                  borderRadius: "8px",
                  color: "var(--text-primary)",
                }}
              />
              <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                {barData.map((entry, i) => (
                  <Cell key={i} fill={barColor(entry.improvement)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Table */}
      <div className="card">
        <h2 className="card-title">Improvement Ranking</h2>
        <StudentTable rows={summary} />
      </div>
    </div>
  );
}
