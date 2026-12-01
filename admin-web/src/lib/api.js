// Dev: Vite-Server (5174) ruft das Backend direkt auf (CORS erlaubt 5174).
// Prod: gleiche Origin wie das Backend → relative Pfade.
const BASE = import.meta.env.DEV ? "http://localhost:8001" : "";

/**
 * @param {string} path
 * @param {RequestInit} [options]
 */
async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `HTTP ${res.status}`);
  }
  return res.json();
}

export function getStatus() {
  return request("/api/status");
}

/**
 * @param {string} path
 */
export function importGedcom(path) {
  return request("/api/import", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ path }),
  });
}

/**
 * @param {any} config
 */
export function preview(config) {
  return request("/api/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(config),
  });
}

/**
 * @param {any} config
 */
export function exportData(config) {
  return request("/api/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(config),
  });
}

export function getReleases() {
  return request("/api/releases");
}

/**
 * @param {string} name
 */
export function activateRelease(name) {
  return request(`/api/releases/${name}/activate`, { method: "POST" });
}

export function getHealth() {
  return request("/api/health");
}

export function getMaxReleases() {
  return request("/api/config/max-releases");
}

/**
 * @param {number} value
 */
export function setMaxReleases(value) {
  return request("/api/config/max-releases", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ max_releases: value }),
  });
}

/**
 * @param {File} file
 */
export function importGedcomUpload(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/api/import/upload", {
    method: "POST",
    body: form,
  });
}