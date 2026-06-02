import { useState } from "react";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export default function ImportRoster() {
  const [file,      setFile]      = useState(null);
  const [students,  setStudents]  = useState([]);
  const [importing, setImporting] = useState(false);
  const [message,   setMessage]   = useState(null);
  const [error,     setError]     = useState(null);

  function handleFileChange(e) {
    setFile(e.target.files[0] ?? null);
    setStudents([]);
    setMessage(null);
    setError(null);
  }

  async function handleImport() {
    if (!file) return;
    setImporting(true);
    setMessage(null);
    setError(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(`${API}/roster/import`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setStudents(data.students ?? []);
      setMessage(`Import complete! ${data.students?.length ?? 0} students loaded.`);
    } catch (e) {
      setError(e.message || "Import failed.");
    } finally {
      setImporting(false);
    }
  }

  const isValid = file && (file.name.endsWith(".csv") || file.name.endsWith(".pdf"));

  return (
    <div className="page">
      <h1 className="page-title">📂 Import Student Roster</h1>

      <div className="card">
        <h2 className="card-title">Upload CSV or PDF</h2>

        <div className="dropzone" onClick={() => document.getElementById("roster-file-input").click()}>
          {file ? (
            <p className="dropzone__filename">📄 {file.name}</p>
          ) : (
            <>
              <p className="dropzone__icon">☁️</p>
              <p className="dropzone__hint">Click to select a <strong>.csv</strong> or <strong>.pdf</strong> file</p>
            </>
          )}
          <input
            id="roster-file-input"
            type="file"
            accept=".csv,.pdf"
            style={{ display: "none" }}
            onChange={handleFileChange}
          />
        </div>

        {file && !isValid && (
          <p className="form-error">Only .csv and .pdf files are accepted.</p>
        )}

        <button
          className="btn btn--primary mt-2"
          disabled={!isValid || importing}
          onClick={handleImport}
        >
          {importing ? "Importing…" : "Import"}
        </button>

        {message && <p className="form-success">{message}</p>}
        {error   && <p className="form-error">{error}</p>}
      </div>

      {students.length > 0 && (
        <div className="card">
          <h2 className="card-title">Imported Students</h2>
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Email</th>
                </tr>
              </thead>
              <tbody>
                {students.map((s) => (
                  <tr key={s.id}>
                    <td>{s.id}</td>
                    <td>{s.name}</td>
                    <td>{s.email}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
