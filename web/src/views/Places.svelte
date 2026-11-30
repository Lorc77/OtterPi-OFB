<script>
  import { onMount } from "svelte";
  import { loadPlaces } from "../lib/data.js";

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
</script>

{#if error}
  <p>Fehler: {error}</p>
{:else if places === null}
  <p>Lade Orte …</p>
{:else}
  <h2>Ortsverzeichnis</h2>
  <ul>
    {#each Object.entries(places) as [id, place]}
      <li>
        <strong>{place.name}</strong>
        {#if place.gov}<br /><em>GOV: {place.gov}</em>{/if}
        {#if place.state}<br />{place.state}{/if}
        {#if place.country}<br />{place.country}{/if}
      </li>
    {/each}
  </ul>
{/if}