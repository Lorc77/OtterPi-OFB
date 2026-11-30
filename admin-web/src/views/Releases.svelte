<script>
  import { onMount } from "svelte";
  import { activateRelease, getReleases } from "../lib/api.js";

  /** @type {any} */
  let data = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {boolean} */
  let loading = $state(false);

  async function load() {
    loading = true;
    error = null;
    try {
      data = await getReleases();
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

  onMount(load);
</script>

<h2>Releases</h2>

<button onclick={load} disabled={loading}>
  {loading ? "Lade …" : "Aktualisieren"}
</button>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if data}
  <p>Aktiv: <strong>{data.active ?? "–"}</strong></p>
  <ul>
    {#each data.releases as r}
      <li>
        {r.name}
        {#if r.name === data.active}
          <em>(aktiv)</em>
        {:else}
          <button onclick={() => activate(r.name)}>Aktivieren</button>
        {/if}
      </li>
    {/each}
  </ul>
{/if}