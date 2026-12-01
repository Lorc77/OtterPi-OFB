import { writable } from "svelte/store";

/** @type {import("svelte/store").Writable<Record<string, { sex: string, birth_year: number | null, death_year: number | null }>>} */
export const persons = writable({});

/**
 * @param {Record<string, { sex: string, birth_year: number | null, death_year: number | null }>} map
 * @param {string} uid
 * @returns {string}
 */
export function sexClass(map, uid) {
  const s = map[uid]?.sex ?? "U";
  if (s === "M") return "sex-m";
  if (s === "F") return "sex-f";
  return "";
}

/**
 * @param {Record<string, { sex: string, birth_year: number | null, death_year: number | null }>} map
 * @param {string} uid
 * @returns {string}
 */
export function lifespanOf(map, uid) {
  const p = map[uid];
  if (!p) return "";
  const by = p.birth_year;
  const dy = p.death_year;
  if (!by && !dy) return "";
  return `${by ?? "?"}–${dy ?? "?"}`;
}