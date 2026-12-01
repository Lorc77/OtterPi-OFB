<script>
  import { onMount } from "svelte";
  import { getReleases, activateRelease } from "../lib/api.js";

  /** @type {any[]} */
  let releases = $state([]);
  /** @type {string | null} */
  let active = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {boolean} */
  let loading = $state(false);

  async function load() {
    error = null;
    loading = true;
    try {
      const data = await getReleases();
      releases = data.releases ?? [];
      active = data.active ?? null;
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }

  /**
   * @param {string} name
   */
  async function activate(name) {
    error = null;
    try {
      await activateRelease(name);
      await load();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  }

  /**
   * @param {any} r
   * @returns {string}
   */
  function metaLine(r) {
    const parts = [];
    if (r.person_count != null) parts.push(`${r.person_count} Personen`);
    if (r.family_count != null) parts.push(`${r.family_count} Familien`);
    if (r.year_min != null && r.year_max != null) parts.push(`${r.year_min}–${r.year_max}`);
    return parts.join(" · ");
  }

  onMount(load);
</script>

<h2>Releases</h2>

<div class="actions">
  <button onclick={load} disabled={loading}>
    {loading ? "Lade …" : "Aktualisieren"}
  </button>
</div>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if releases.length === 0}
  <p class="muted">Noch keine Releases vorhanden.</p>
{:else}
  <ul class="release-list">
    {#each releases as r}
      <li class="card" class:active-release={r.name === active}>
        <div class="release-head">
          <strong>{r.name}</strong>
          {#if r.name === active}
            <span class="badge">aktiv</span>
          {:else}
            <button onclick={() => activate(r.name)}>Aktivieren</button>
          {/if}
        </div>
        <div class="release-meta">{metaLine(r)}</div>
      </li>
    {/each}
  </ul>
{/if}