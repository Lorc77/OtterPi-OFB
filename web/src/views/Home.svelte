<script>
  import { onMount } from "svelte";
  import { loadIndex } from "../lib/data.js";
  import { navigate, route } from "../lib/router.js";

  /** @type {any} */
  let index = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {string} */
  let query = $state("");
  /** @type {string | null} */
  let selectedLetter = $state(null);

  onMount(async () => {
    try {
      index = await loadIndex();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });

  // ?q= aus der URL lesen (bei jeder Navigation)
  $effect(() => {
    $route; // Abhängigkeit: Route-Änderung
    const params = new URLSearchParams(window.location.search);
    const q = params.get("q");
    if (q) query = q;
  });

  // Token-basierte Suche (AND): jeder Token muss in Name/Varianten vorkommen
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

  // A–Z: Personen, deren Nachname mit dem Buchstaben beginnt
  let letterResults = $derived.by(() => {
    if (!index || !selectedLetter) return [];
    const uidIdx = index.fields.indexOf("uid");
    const nameIdx = index.fields.indexOf("name");
    const surnameIdx = index.fields.indexOf("surname");
    const birthIdx = index.fields.indexOf("birth_year");
    const deathIdx = index.fields.indexOf("death_year");
    const matches = [];
    for (const p of index.persons) {
      const surname = (p[surnameIdx] ?? "").toUpperCase();
      if (surname.startsWith(selectedLetter)) {
        matches.push({
          uid: p[uidIdx],
          name: p[nameIdx],
          birth: p[birthIdx],
          death: p[deathIdx],
        });
      }
    }
    return matches;
  });
</script>

{#if error}
  <p>Fehler: {error}</p>
{:else if index === null}
  <p>Lade Suchindex …</p>
{:else}
  <h2>Suche</h2>
  <input type="search" bind:value={query} placeholder="Name eingeben …" />
  <div class="az-index">
    {#each "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("") as letter}
      <button
        class:active={selectedLetter === letter}
        onclick={() => (selectedLetter = selectedLetter === letter ? null : letter)}
      >
        {letter}
      </button>
    {/each}
  </div>
  {#if query.trim()}
    <p>{results.length} Treffer</p>
    <ul>
      {#each results as r}
        <li>
          <a
            href={`/person/${r.uid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${r.uid}`);
            }}
          >
            {r.name}
            {#if r.birth || r.death}
              ({r.birth ?? "?"}–{r.death ?? "?"})
            {/if}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if selectedLetter && !query.trim()}
    <p>{letterResults.length} Personen mit „{selectedLetter}"</p>
    <ul>
      {#each letterResults as r}
        <li>
          <a
            href={`/person/${r.uid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${r.uid}`);
            }}
          >
            {r.name}
            {#if r.birth || r.death}
              ({r.birth ?? "?"}–{r.death ?? "?"})
            {/if}
          </a>
        </li>
      {/each}
    </ul>
  {/if}
{/if}