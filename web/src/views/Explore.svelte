<script>
  import { onMount } from "svelte";
  import { loadGraph } from "../lib/data.js";
  import TreeView from "./TreeView.svelte";
  import CoupleTreeView from "./CoupleTreeView.svelte";
  import MultilayerView from "./MultilayerView.svelte";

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
  /** @type {number} */
  let multilayerDepth = $state(2);
  /** @type {boolean} */
  let showPartners = $state(true);
  /** @type {boolean} */
  let showSiblings = $state(true);
  /** @type {boolean} */
  let showParents = $state(true);
  /** @type {boolean} */
  let showPaten = $state(true);
  /** @type {boolean} */
  let showWitnesses = $state(true);
  /** @type {number} */
  let physicsDamping = $state(0.4);
  /** @type {number} */
  let physicsCharge = $state(-400);
  /** @type {number} */
  let physicsLinkDistance = $state(140);
  /** @type {number} */
  let physicsCollideRadius = $state(60);
  /** @type {number} */
  let physicsAlphaDecay = $state(0.0228);
  /** @type {string} */
  let clusterBy = $state("none");
  /** @type {number} */
  let clusterStrength = $state(0.3);
  /** @type {number} */
  let clusterRadius = $state(0.45);
  /** @type {number} */
  let resetPins = $state(0);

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
  <button class:active={mode === "multilayer"} onclick={() => (mode = "multilayer")}>Multilayer</button>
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
  {#if mode === "multilayer"}
    <label>
      Tiefe: {multilayerDepth}
      <input type="range" min="1" max="5" bind:value={multilayerDepth} />
    </label>
    <label>
      <input type="checkbox" bind:checked={showPartners} />
      Partner
    </label>
    <label>
      <input type="checkbox" bind:checked={showSiblings} />
      Geschwister
    </label>
    <label>
      <input type="checkbox" bind:checked={showParents} />
      Eltern-Kind
    </label>
    <label>
      <input type="checkbox" bind:checked={showPaten} />
      Paten
    </label>
    <label>
      <input type="checkbox" bind:checked={showWitnesses} />
      Trauzeugen
    </label>
    <label title="Niedrig = mehr Nachschwingen, hoch = steifer">
      Dämpfung: {physicsDamping.toFixed(2)}
      <input type="range" min="0.1" max="0.9" step="0.05" bind:value={physicsDamping} />
    </label>
    <label title="Niedrig = Simulation läuft länger, hoch = schneller ruhig">
      Abkühlung: {physicsAlphaDecay.toFixed(3)}
      <input type="range" min="0.005" max="0.1" step="0.005" bind:value={physicsAlphaDecay} />
    </label>
    <label title="Negativer = weiter auseinander">
      Abstoßung: {physicsCharge}
      <input type="range" min="-1000" max="-100" step="50" bind:value={physicsCharge} />
    </label>
    <label title="Größer = längere Kanten">
      Federlänge: {physicsLinkDistance}
      <input type="range" min="50" max="300" step="10" bind:value={physicsLinkDistance} />
    </label>
    <label title="Größer = mehr Platz zwischen Knoten">
      Knotenabstand: {physicsCollideRadius}
      <input type="range" min="30" max="100" step="5" bind:value={physicsCollideRadius} />
    </label>
    <label title="Wonach die Knoten gruppiert werden">
      Cluster:
      <select bind:value={clusterBy}>
        <option value="none">Keine</option>
        <option value="sex">Geschlecht</option>
        <option value="surname">Nachname</option>
        <option value="decade">Geburtsjahrzehnt</option>
        <option value="family-birth">Familie (Geburt)</option>
        <option value="family-marriage">Familie (Ehe)</option>
        <option value="birth-place">Geburtsort</option>
        <option value="death-place">Sterbeort</option>
      </select>
    </label>
    <label title="Wie stark die Knoten zu ihrem Cluster gezogen werden">
      Cluster-Stärke: {clusterStrength.toFixed(2)}
      <input type="range" min="0" max="1" step="0.05" bind:value={clusterStrength} />
    </label>
    <label title="Wie weit die Cluster-Zentren auseinanderliegen">
      Cluster-Radius: {clusterRadius.toFixed(2)}
      <input type="range" min="0.2" max="1" step="0.05" bind:value={clusterRadius} />
    </label>
    <button onclick={() => (resetPins += 1)}>Pins lösen</button>
    <span class="legend-item"><span class="legend-line partner"></span> Partner</span>
    <span class="legend-item"><span class="legend-line parent"></span> Eltern → Kind</span>
    <span class="legend-item"><span class="legend-line sibling"></span> Geschwister</span>
    <span class="legend-item"><span class="legend-dot" style="background:#d97706"></span> Pate → Patenkind</span>
    <span class="legend-item"><span class="legend-dot" style="background:#7b1fa2"></span> Trauzeuge → Paar</span>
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
{:else if mode === "multilayer"}
  <MultilayerView
    {graph}
    {uid}
    depth={multilayerDepth}
    {showPartners}
    {showSiblings}
    {showParents}
    {showPaten}
    {showWitnesses}
    damping={physicsDamping}
    alphaDecay={physicsAlphaDecay}
    charge={physicsCharge}
    linkDistance={physicsLinkDistance}
    collideRadius={physicsCollideRadius}
    {clusterBy}
    {clusterStrength}
    {clusterRadius}
    {resetPins}
  />
{/if}