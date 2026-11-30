<script>
  import { onMount } from "svelte";
  import { loadSources } from "../lib/data.js";

  /** @type {any} */
  let sources = $state(null);
  /** @type {string | null} */
  let error = $state(null);

  onMount(async () => {
    try {
      sources = await loadSources();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });
</script>

{#if error}
  <p>Fehler: {error}</p>
{:else if sources === null}
  <p>Lade Quellen …</p>
{:else}
  <h2>Quellenverzeichnis</h2>
  <ul>
    {#each Object.entries(sources) as [id, source]}
      <li>
        <strong>{source.title}</strong>
        {#if source.abbreviation && source.abbreviation !== source.title}
          <br /><em>{source.abbreviation}</em>
        {/if}
        {#if source.author}<br />Autor: {source.author}{/if}
        {#if source.publication}<br />{source.publication}{/if}
      </li>
    {/each}
  </ul>
{/if}