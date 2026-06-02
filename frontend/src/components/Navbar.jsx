import { NavLink } from "react-router-dom";

const NAV_ITEMS = [
  { path: "/",               label: "Cohort Overview",  icon: "📊" },
  { path: "/student",        label: "Student Profile",  icon: "🎓" },
  { path: "/score-session",  label: "Score a Session",  icon: "✍️"  },
  { path: "/import-roster",  label: "Import Roster",    icon: "📂" },
  { path: "/seed-students",  label: "Seed Students",    icon: "🌱" },
  { path: "/ask",  label: "Ask Questions",    icon: "💬" },
];

export default function Navbar() {
  return (
    <aside className="navbar">
      <div className="navbar-brand">
        <h2>SSAS</h2>
        <p>Soft Skills Assessment System</p>
      </div>

      <nav className="navbar-links">
        {NAV_ITEMS.map(({ path, label, icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === "/"}
            className={({ isActive }) =>
              `nav-item ${isActive ? "nav-item--active" : ""}`
            }
          >
            <span className="nav-icon">{icon}</span>
            <span className="nav-label">{label}</span>
          </NavLink>
        ))}
      </nav>

      <footer className="navbar-footer">
        <p>Muhammad Taimoor Farooqi</p>
        <p>Internship Project</p>
      </footer>
    </aside>
  );
}
