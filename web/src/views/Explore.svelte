<script>
  import { onMount } from "svelte";
  import { loadGraph } from "../lib/data.js";
  import TreeView from "./TreeView.svelte";
  import CoupleTreeView from "./CoupleTreeView.svelte";
  import NetworkView from "./NetworkView.svelte";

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
  /** @type {boolean} */
  let showPaten = $state(true);
  /** @type {boolean} */
  let showWitnesses = $state(true);
  /** @type {number} */
  let networkDepth = $state(1);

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
  <button class:active={mode === "network"} onclick={() => (mode = "network")}>Netzwerk</button>
</div>

<div class="tree-depth">
  {#if mode === "tree" || mode === "couple"}
    <label>
      Generationen: {maxDepth}
      <input type="range" min="2" max="10" bind:value={maxDepth} />
    </label>
  {/if}
  {#if mode === "couple"}
    <label>
      <input type="checkbox" bind:checked={showSpouseAncestors} />
      Vorfahren der Ehepartner
    </label>
  {/if}
  {#if mode === "network"}
    <label>
      Tiefe: {networkDepth}
      <input type="range" min="1" max="5" bind:value={networkDepth} />
    </label>
    <label>
      <input type="checkbox" bind:checked={showPaten} />
      Paten
    </label>
    <label>
      <input type="checkbox" bind:checked={showWitnesses} />
      Trauzeugen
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
{:else if mode === "network"}
  <NetworkView {graph} {uid} {showPaten} {showWitnesses} depth={networkDepth} />
{/if}