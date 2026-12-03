<script>
  import { onMount } from "svelte";
  import { loadSources, loadSourceFreetext } from "../lib/data.js";
  import { navigate } from "../lib/router.js";
  import Icon from "../lib/Icon.svelte";

  /** @type {any} */
  let sources = $state(null);
  /** @type {any[]} */
  let sourceFreetext = $state([]);
  /** @type {string | null} */
  let error = $state(null);

  onMount(async () => {
    try {
      sources = await loadSources();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
    try {
      sourceFreetext = await loadSourceFreetext();
    } catch {
      sourceFreetext = [];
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

  {#if sourceFreetext.length > 0}
    <section class="card">
      <h3>Quellen (Freitext)</h3>
      <ul>
        {#each sourceFreetext as entry}
          <li>
            {entry.text}
            {#if entry.target_type === "family"}
              <small>(<a
                href={`/family/${entry.target_id}`}
                onclick={(e) => { e.preventDefault(); navigate(`/family/${entry.target_id}`); }}
              >{entry.label ?? entry.target_id}</a>)</small>
            {:else if entry.target_uid}
              <small>(<a
                class={entry.sex === "M" ? "sex-m" : entry.sex === "F" ? "sex-f" : ""}
                href={`/person/${entry.target_uid}`}
                onclick={(e) => { e.preventDefault(); navigate(`/person/${entry.target_uid}`); }}
              >{entry.label ?? entry.target_uid}</a>)</small>
            {/if}
          </li>
        {/each}
      </ul>
    </section>
  {/if}

  <section class="card">
    <h3>Hintergrund</h3>
    <p>
      Ausschnitt aus „Streit, Friedrich Wilhelm (1813). Topographisch-militairische Charte von Teutschland :
      in 204 Sectionen, unternommen von dem Geographisches Institut zu Weimar 1807.
      Geographisches Institut (Weimar). S. 82"
    </p>
  </section>
{/if}