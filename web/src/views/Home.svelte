<script>
  import { onMount } from "svelte";
  import { loadIndex, loadMeta } from "../lib/data.js";
  import { navigate, route } from "../lib/router.js";
  import { persons, sexClass as sexClassRaw } from "../lib/persons.js";
  let map = $derived($persons);
  function sexClass(/** @type {string} */ uid) { return sexClassRaw(map, uid); }

  /** @type {any} */
  let index = $state(null);
  /** @type {any} */
  let meta = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {string} */
  let query = $state("");

  onMount(async () => {
    try {
      index = await loadIndex();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
    try {
      meta = await loadMeta();
    } catch {
      // meta ist optional
    }
  });

  // ?q= aus der URL lesen (bei jeder Navigation)
  $effect(() => {
    $route;
    const params = new URLSearchParams(window.location.search);
    const q = params.get("q");
    if (q) query = q;
  });

  // Token-basierte Suche (AND)
  let results = $derived.by(() => {
    if (!index || !query.trim()) return [];
    const tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
    if (tokens.length === 0) return [];
    const fields = index.fields;
    const uidIdx = fields.indexOf("uid");
    const nameIdx = fields.indexOf("name");
    const variantsIdx = fields.indexOf("variants");
    const birthIdx = fields.indexOf("birth_year");
    const deathIdx = fields.indexOf("death_year");
    const matches = [];
    for (const p of index.persons) {
      const haystack = [p[nameIdx], ...(p[variantsIdx] ?? [])].join(" ").toLowerCase();
      if (tokens.every((t) => haystack.includes(t))) {
        matches.push({
          uid: p[uidIdx],
          name: p[nameIdx],
          birth: p[birthIdx],
          death: p[deathIdx],
        });
      }
    }
    return matches.slice(0, 100);
  });

  // Familiennamen aus index.json
  let surnames = $derived.by(() => {
    if (!index) return [];
    const surnameIdx = index.fields.indexOf("surname");
    const set = new Set();
    for (const p of index.persons) {
      const s = p[surnameIdx];
      if (s) set.add(s);
    }
    return [...set].sort((a, b) => a.localeCompare(b, "de"));
  });

  let letters = $derived.by(() => {
    const set = new Set();
    for (const s of surnames) {
      set.add(s[0].toUpperCase());
    }
    return [...set].sort((a, b) => a.localeCompare(b, "de"));
  });
</script>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if index === null}
  <p>Lade Suchindex …</p>
{:else}
  <section class="welcome">
    <h2>Willkommen im Ortsfamilienbuch Hopfgarten</h2>
    <p>
      Dieses digitale Ortsfamilienbuch dokumentiert die Familien des Ortes Hopfgarten
      über mehrere Jahrhunderte. Es basiert auf den genealogischen Daten aus den Kirchenbüchern
      und wird regelmäßig aktualisiert.
    </p>
    {#if meta}
      <p class="stats">
        {meta.person_count} Personen · {meta.family_count} Familien · {meta.year_min}–{meta.year_max}
      </p>
    {/if}
  </section>

  <section class="card">
    <h3>Person suchen</h3>
    <input type="search" bind:value={query} placeholder="Name eingeben …" />
    {#if query.trim()}
      <p class="muted">{results.length} Treffer</p>
      <ul class="person-list">
        {#each results as r}
          <li>
            <a
              class={sexClass(r.uid)}
              href={`/person/${r.uid}`}
              onclick={(e) => {
                e.preventDefault();
                navigate(`/person/${r.uid}`);
              }}
            >
              {r.name}
            </a>
            {#if r.birth || r.death}
              <span class="years">({r.birth ?? "?"}–{r.death ?? "?"})</span>
            {/if}
          </li>
        {/each}
      </ul>
    {/if}
  </section>

  <section class="card">
    <h3>Familiennamen</h3>
    <p class="muted">Wähle einen Anfangsbuchstaben:</p>
    <div class="az-index">
      {#each letters as letter}
        <button onclick={() => navigate(`/names/${encodeURIComponent(letter)}`)}>
          {letter}
        </button>
      {/each}
    </div>
  </section>
{/if}