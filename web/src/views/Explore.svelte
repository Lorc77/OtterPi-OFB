<script>
  import { onMount } from "svelte";
  import { loadGraph } from "../lib/data.js";
  import TreeView from "./TreeView.svelte";
  import CoupleTreeView from "./CoupleTreeView.svelte";

  /** @type {{ uid: string }} */
  let { uid } = $props();

  /** @type {any} */
  let graph = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {string} */
  let mode = $state("tree");
  /** @type {number} */
  let maxDepth = $state(5);
  /** @type {boolean} */
  let showSpouseAncestors = $state(false);

  onMount(async () => {
    try {
      graph = await loadGraph();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });
</script>

<h2>Stammbaum</h2>

<div class="tree-modes">
  <button class:active={mode === "tree"} onclick={() => (mode = "tree")}>Stammbaum (Linie)</button>
  <button class:active={mode === "couple"} onclick={() => (mode = "couple")}>Stammbaum (Paare)</button>
</div>

<div class="tree-depth">
  <label>
    Generationen: {maxDepth}
    <input type="range" min="2" max="10" bind:value={maxDepth} />
  </label>
  {#if mode === "couple"}
    <label>
      <input type="checkbox" bind:checked={showSpouseAncestors} />
      Vorfahren der Ehepartner
    </label>
  {/if}
</div>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if graph === null}
  <p>Lade Daten …</p>
{:else if mode === "tree"}
  <TreeView {graph} {uid} {maxDepth} />
{:else if mode === "couple"}
  <CoupleTreeView {graph} {uid} {maxDepth} {showSpouseAncestors} />
{/if}