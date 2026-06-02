import { useNavigate } from "react-router-dom";

// rows: array of { id, name, latestOverall, improvement, sessions }
export default function StudentTable({ rows = [] }) {
  const navigate = useNavigate();

  if (!rows.length) {
    return <p className="empty-state">No student data yet.</p>;
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Latest Overall</th>
            <th>Improvement</th>
            <th>Sessions</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              <td className="td-name">{row.name}</td>
              <td>
                <span
                  className="badge"
                  style={{
                    background:
                      row.latestOverall >= 4
                        ? "rgba(74,222,128,0.15)"
                        : row.latestOverall >= 2.5
                        ? "rgba(250,204,21,0.15)"
                        : "rgba(248,113,113,0.15)",
                    color:
                      row.latestOverall >= 4
                        ? "#4ade80"
                        : row.latestOverall >= 2.5
                        ? "#facc15"
                        : "#f87171",
                  }}
                >
                  {Number(row.latestOverall).toFixed(2)} / 5
                </span>
              </td>
              <td>
                <span
                  className={`delta ${row.improvement >= 0 ? "delta--up" : "delta--down"}`}
                >
                  {row.improvement >= 0 ? "▲" : "▼"}{" "}
                  {Math.abs(row.improvement).toFixed(2)} pts
                </span>
              </td>
              <td>{row.sessions}</td>
              <td>
                <button
                  className="btn btn--ghost btn--sm"
                  onClick={() => navigate(`/student?id=${row.id}&name=${encodeURIComponent(row.name)}`)}
                >
                  View →
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
