import { get, writable } from "svelte/store";

/** @type {import("svelte/store").Writable<Record<string, string>>} */
export const sexes = writable({});

/**
 * @param {string} uid
 * @returns {string}
 */
export function sexOf(uid) {
  return get(sexes)[uid] ?? "U";
}

/**
 * @param {string} uid
 * @returns {string}
 */
export function sexClass(uid) {
  const s = sexOf(uid);
  if (s === "M") return "sex-m";
  if (s === "F") return "sex-f";
  return "";
}