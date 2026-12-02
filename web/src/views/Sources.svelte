<script>
  import { onMount } from "svelte";
  import { loadSources } from "../lib/data.js";
  import Icon from "../lib/Icon.svelte";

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

  let sorted = $derived.by(() => {
    if (!sources) return [];
    return Object.entries(sources).sort((/** @type {any} */ a, /** @type {any} */ b) =>
      (a[1].title ?? "").localeCompare(b[1].title ?? "", "de")
    );
  });
</script>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if sources === null}
  <p>Lade Quellen …</p>
{:else}
  <h2><Icon name="source" /> Quellenverzeichnis</h2>
  <p class="muted">{sorted.length} Quellen</p>
  <ul class="source-list">
    {#each sorted as [id, source]}
      <li class="card">
        <strong>{source.title}</strong>
        {#if source.abbreviation && source.abbreviation !== source.title}
          <p class="muted">{source.abbreviation}</p>
        {/if}
        {#if source.author}<p>Autor: {source.author}</p>{/if}
        {#if source.publication}<p>{source.publication}</p>{/if}
      </li>
    {/each}
  </ul>

  <section class="card">
    <h3>Hintergrund</h3>
    <p>
      Ausschnitt aus „Streit, Friedrich Wilhelm (1813). Topographisch-militairische Charte von Teutschland :
      in 204 Sectionen, unternommen von dem Geographisches Institut zu Weimar 1807.
      Geographisches Institut (Weimar). S. 82"
    </p>
  </section>
{/if}