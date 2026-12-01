<script>
  import { onMount } from "svelte";
  import { loadIndex } from "../lib/data.js";
  import { navigate } from "../lib/router.js";

  /** @type {{ letter: string }} */
  let { letter } = $props();

  /** @type {any} */
  let index = $state(null);
  /** @type {string | null} */
  let error = $state(null);

  onMount(async () => {
    try {
      index = await loadIndex();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });

  let surnames = $derived.by(() => {
    if (!index) return [];
    const surnameIdx = index.fields.indexOf("surname");
    /** @type {Set<string>} */
    const set = new Set();
    for (const p of index.persons) {
      const s = p[surnameIdx];
      if (s && s[0].toUpperCase() === letter.toUpperCase()) {
        set.add(s);
      }
    }
    return [...set].sort((a, b) => a.localeCompare(b, "de"));
  });
</script>

<h2>Familiennamen: {letter}</h2>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if index === null}
  <p>Lade …</p>
{:else}
  <p class="muted">{surnames.length} Familiennamen</p>
  <ul class="surname-list">
    {#each surnames as surname}
      <li>
        <a
          href={`/name/${encodeURIComponent(surname)}`}
          onclick={(e) => {
            e.preventDefault();
            navigate(`/name/${encodeURIComponent(surname)}`);
          }}
        >
          {surname}
        </a>
      </li>
    {/each}
  </ul>
{/if}