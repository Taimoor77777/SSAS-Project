import { BrowserRouter, Routes, Route } from "react-router-dom";
import Navbar          from "./components/Navbar";
import CohortOverview  from "./pages/CohortOverview";
import StudentProfile  from "./pages/StudentProfile";
import ScoreSession    from "./pages/ScoreSession";
import ImportRoster    from "./pages/ImportRoster";
import SeedStudents    from "./pages/SeedStudents";
import AskQuestion from "./pages/AskQuestion";
import "./index.css";

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Navbar />
        <main className="app-content">
          <Routes>
            <Route path="/"               element={<CohortOverview />} />
            <Route path="/student"        element={<StudentProfile />} />
            <Route path="/score-session"  element={<ScoreSession />} />
            <Route path="/import-roster"  element={<ImportRoster />} />
            <Route path="/seed-students"  element={<SeedStudents />} />
            <Route path="/ask" element={<AskQuestion />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
