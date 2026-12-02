// Client-Router für die OFB-Web-Schicht
import { writable } from "svelte/store";

/**
 * @param {string} path
 * @returns {{ name: string, uid?: string, id?: string, surname?: string, letter?: string }}
 */
function parseRoute(path) {
  const pathname = path.split("?")[0];
  if (pathname === "/" || pathname === "") return { name: "home" };
  if (pathname === "/sources") return { name: "sources" };
  if (pathname === "/places") return { name: "places" };
  const personMatch = pathname.match(/^\/person\/([^/]+)$/);
  if (personMatch) return { name: "person", uid: personMatch[1] };
  const exploreMatch = pathname.match(/^\/explore\/([^/]+)$/);
  if (exploreMatch) return { name: "explore", uid: exploreMatch[1] };
  const familyMatch = pathname.match(/^\/family\/([^/]+)$/);
  if (familyMatch) return { name: "family", id: familyMatch[1] };
  const surnameMatch = pathname.match(/^\/name\/([^/]+)$/);
  if (surnameMatch) return { name: "surname", surname: decodeURIComponent(surnameMatch[1]) };
  const namesMatch = pathname.match(/^\/names\/([^/]+)$/);
  if (namesMatch) return { name: "names", letter: decodeURIComponent(namesMatch[1]) };
  return { name: "notfound" };
}

export const route = writable(parseRoute(window.location.pathname));

window.addEventListener("popstate", () => {
  route.set(parseRoute(window.location.pathname));
});

/**
 * @param {string} path
 */
export function navigate(path) {
  window.history.pushState({}, "", path);
  route.set(parseRoute(path));
}