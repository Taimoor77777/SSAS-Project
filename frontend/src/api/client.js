const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function askQuestion(question) {
  const res = await fetch(`${API}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error(`Server error: ${res.status}`);
  return res.json();
}
