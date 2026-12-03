<script>
  import { onMount } from "svelte";
  import { getHealth } from "../lib/api.js";
  import Icon from "../lib/Icon.svelte";

  const ICONS = [
    "person", "male", "female", "birth", "baptism",
    "marriage", "divorce", "unmarried", "death", "burial",
    "occupation", "residence", "source", "place", "date",
  ];

  /** @type {any} */
  let health = $state(null);
  /** @type {string | null} */
  let error = $state(null);

  async function load() {
    error = null;
    try {
      health = await getHealth();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  }

  onMount(load);
</script>

<h2>System</h2>

<button onclick={load}>Aktualisieren</button>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if health}
  <section class="card">
    <h3>Status</h3>
    <ul>
      <li>Python: {health.python}</li>
      <li>Disk frei: {health.disk_free_gb} GB / {health.disk_total_gb} GB</li>
      <li>Import geladen: {health.import_loaded ? "ja" : "nein"}</li>
      <li>Personen: {health.import_persons}</li>
      <li>Familien: {health.import_families}</li>
      <li>Releases: {health.release_count}</li>
      <li>Neuestes Release: {health.latest_release ?? "–"}</li>
    </ul>
  </section>
{/if}

<section class="card">
  <h3>Icons</h3>
  <div class="icon-grid">
    {#each ICONS as name}
      <div class="icon-item">
        <Icon name={name} size={24} />
        <span>{name}</span>
      </div>
    {/each}
  </div>
</section>