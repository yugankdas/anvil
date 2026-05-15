const API_BASE = "http://localhost:8000";

export async function submitIncident(payload: any) {
  const res = await fetch(`${API_BASE}/webhook/incident`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error("Failed to submit incident");
  return res.json();
}

export async function getIncidents() {
  const res = await fetch(`${API_BASE}/incidents`);
  if (!res.ok) throw new Error("Failed to fetch incidents");
  return res.json();
}

export async function getIncidentDetails(id: string) {
  const res = await fetch(`${API_BASE}/incidents/${id}`);
  if (!res.ok) throw new Error("Failed to fetch incident details");
  return res.json();
}

export async function getAgentsState() {
  const res = await fetch(`${API_BASE}/agents/state`);
  if (!res.ok) throw new Error("Failed to fetch agents state");
  return res.json();
}
