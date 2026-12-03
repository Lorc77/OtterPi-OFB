// Übersetzungen für technische Codes (GEDCOM, Modell) → lesbare Labels

export const NAME_TYPE_LABELS = {
  primary: "Primärname",
  variant: "Namensvariante",
  unified: "Stammname",
  nickname: "Spitzname",
  aka: "auch bekannt als",
};

export const EVENT_TYPE_LABELS = {
  BIRT: "Geburt",
  CHR: "Taufe",
  DEAT: "Tod",
  BURI: "Begräbnis",
  MARR: "Heirat",
  DIV: "Scheidung",
  OCCU: "Beruf",
  RESI: "Wohnort",
  OTHER: "Sonstiges",
};

export const SEX_LABELS = {
  M: "männlich",
  F: "weiblich",
  U: "unbekannt",
};

export const FAMILY_TYPE_LABELS = {
  marriage: "Ehe",
  unknown: "unbekannt",
};

export const RELATION_TYPE_LABELS = {
  godparent: "Pate",
  witness: "Trauzeuge",
  parent: "Elternteil",
  child: "Kind",
  spouse: "Ehepartner",
  other: "Sonstiges",
};

/**
 * @param {Record<string, string>} map
 * @param {string} key
 * @returns {string}
 */
export function label(map, key) {
  return map[key] ?? key;
}

const MONTHS = [
  "Januar", "Februar", "März", "April", "Mai", "Juni",
  "Juli", "August", "September", "Oktober", "November", "Dezember",
];

/**
 * @param {any} event
 * @returns {string}
 */
export function formatDate(event) {
  if (!event || !event.date) return "";
  const type = event.date_type;
  const original = event.date ?? "";
  if (type === "exact") {
    if (event.day && event.month && event.year) {
      return `${event.day}. ${MONTHS[event.month - 1]} ${event.year}`;
    }
    if (event.month && event.year) {
      return `${MONTHS[event.month - 1]} ${event.year}`;
    }
    if (event.year) return `${event.year}`;
    return original;
  }
  if (type === "approx") return `um ${event.year ?? original.replace(/^ABT\s+/, "")}`;
  if (type === "before") return `vor ${event.year ?? original.replace(/^BEF\s+/, "")}`;
  if (type === "after") return `nach ${event.year ?? original.replace(/^AFT\s+/, "")}`;
  if (type === "between") return `zwischen ${event.date1 ?? "?"} und ${event.date2 ?? "?"}`;
  if (type === "range") {
    if (event.date1 && event.date2) return `von ${event.date1} bis ${event.date2}`;
    if (event.date2) return `bis ${event.date2}`;
    return original;
  }
  return original;
}

export const QUALITY_LABELS = {
  0: "unzuverlässig",
  1: "fragwürdig",
  2: "glaubwürdig",
  3: "sicher",
};

/**
 * @param {string} age
 * @returns {string}
 */
export function formatAge(age) {
  if (!age) return "";
  const upper = age.toUpperCase();
  if (upper === "STILLBORN") return "totgeboren";
  if (upper === "INFANT") return "Säugling";
  if (upper === "CHILD") return "Kind";
  const match = age.match(/^(\d+)([ymd])$/);
  if (match) {
    const [, num, unit] = match;
    if (unit === "y") return `${num} Jahre`;
    if (unit === "m") return `${num} Monate`;
    if (unit === "d") return `${num} Tage`;
  }
  return age;
}