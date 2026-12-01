<script>
  import { onMount } from "svelte";
  import { loadPlaces } from "../lib/data.js";
  import Icon from "../lib/Icon.svelte";

  /** @type {any} */
  let places = $state(null);
  /** @type {string | null} */
  let error = $state(null);

  onMount(async () => {
    try {
      places = await loadPlaces();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });

  let sorted = $derived.by(() => {
    if (!places) return [];
    return Object.entries(places).sort((/** @type {any} */ a, /** @type {any} */ b) =>
      (a[1].name ?? "").localeCompare(b[1].name ?? "", "de")
    );
  });
</script>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if places === null}
  <p>Lade Orte …</p>
{:else}
  <h2><Icon name="place" /> Ortsverzeichnis</h2>
  <p class="muted">{sorted.length} Orte</p>
  <ul class="place-list">
    {#each sorted as [id, place]}
      <li class="card">
        <strong>{place.name}</strong>
        <div class="place-meta">
          {#if place.gov}<span>GOV: {place.gov}</span>{/if}
          {#if place.state}<span>{place.state}</span>{/if}
          {#if place.country}<span>{place.country}</span>{/if}
        </div>
      </li>
    {/each}
  </ul>
{/if}