// Daten-Loader für die OFB-Web-Schicht

const BASE = "/data";

export async function loadIndex() {
  const res = await fetch(`${BASE}/index.json`);
  if (!res.ok) throw new Error(`index.json: ${res.status}`);
  return res.json();
}

export async function loadGraph() {
  const res = await fetch(`${BASE}/graph.json`);
  if (!res.ok) throw new Error(`graph.json: ${res.status}`);
  return res.json();
}

/**
 * @param {string} uid
 */
export async function loadPerson(uid) {
  const shard = uid.slice(0, 2);
  const res = await fetch(`${BASE}/persons/${shard}/${uid}.json`);
  if (!res.ok) throw new Error(`person ${uid}: ${res.status}`);
  return res.json();
}

/**
 * @param {string} id
 */
export async function loadFamily(id) {
  const res = await fetch(`${BASE}/families/${id}.json`);
  if (!res.ok) throw new Error(`family ${id}: ${res.status}`);
  return res.json();
}

export async function loadSources() {
  const res = await fetch(`${BASE}/sources.json`);
  if (!res.ok) throw new Error(`sources.json: ${res.status}`);
  return res.json();
}

export async function loadSourceFreetext() {
  const res = await fetch(`${BASE}/source_freetext.json`);
  if (!res.ok) throw new Error(`source_freetext.json: ${res.status}`);
  return res.json();
}

export async function loadPlaces() {
  const res = await fetch(`${BASE}/places.json`);
  if (!res.ok) throw new Error(`places.json: ${res.status}`);
  return res.json();
}

export async function loadMeta() {
  const res = await fetch(`${BASE}/meta.json`);
  if (!res.ok) throw new Error(`meta.json: ${res.status}`);
  return res.json();
}