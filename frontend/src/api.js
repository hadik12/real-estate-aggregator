const API = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function fetchMeta() {
  const r = await fetch(`${API}/meta`);
  if (!r.ok) throw new Error("meta request failed");
  return r.json();
}

export async function fetchListings(filters) {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(filters)) {
    if (v !== "" && v != null) q.set(k, v);
  }
  const r = await fetch(`${API}/listings?${q.toString()}`);
  if (!r.ok) throw new Error("listings request failed");
  return r.json();
}
