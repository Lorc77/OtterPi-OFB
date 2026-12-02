<script>
  import { onMount } from "svelte";
  import { loadGraph } from "../lib/data.js";
  import TreeView from "./TreeView.svelte";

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
</div>

<div class="tree-depth">
  <label>
    Generationen: {maxDepth}
    <input type="range" min="2" max="10" bind:value={maxDepth} />
  </label>
</div>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if graph === null}
  <p>Lade Daten …</p>
{:else if mode === "tree"}
  <TreeView {graph} {uid} {maxDepth} />
{/if}