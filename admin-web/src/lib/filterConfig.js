import { writable } from "svelte/store";

export const filterConfig = writable({
  max_age_years: { enabled: false, value: 120 },
  embargo_years: { enabled: false, value: 30 },
  exclude_unknown_dates: { enabled: false },
  exclude_events_with_excluded_person: { enabled: false },
  exclude_families_with_excluded_person: { enabled: false, mode: "all" },
  reference_year: 2026,
});