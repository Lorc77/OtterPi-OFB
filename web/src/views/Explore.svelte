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
  /** @type {number} */
  let bgOpacity = $state(0.85);
  /** @type {boolean} */
  let darkFill = $state(false);
  /** @type {number} */
  let contrast = $state(1.0);
  /** @type {number} */
  let linkWidth = $state(1.5);
  /** @type {boolean} */
  let showSettings = $state(true);
  /** @type {any} */
  let stats = $state(null);

  $effect(() => {
    document.documentElement.style.setProperty("--bg-overlay", String(bgOpacity));
    return () => {
      document.documentElement.style.removeProperty("--bg-overlay");
    };
  });

  function resetSettings() {
    physicsDamping = 0.4;
    physicsAlphaDecay = 0.0228;
    physicsCharge = -400;
    physicsLinkDistance = 140;
    physicsCollideRadius = 60;
    clusterBy = "none";
    clusterStrength = 0.3;
    clusterRadius = 0.45;
    darkFill = false;
    contrast = 1.0;
    linkWidth = 1.5;
    bgOpacity = 0.85;
  }

  onMount(async () => {
    try {
      graph = await loadGraph();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });
</script>

<h2>Stammbaum</h2>

<div class="chart-wrapper">
  <div class="tree-modes floating">
    <button class:active={mode === "tree"} onclick={() => (mode = "tree")}>Stammbaum (Linie)</button>
    <button class:active={mode === "couple"} onclick={() => (mode = "couple")}>Stammbaum (Paare)</button>
    <button class:active={mode === "multilayer"} onclick={() => (mode = "multilayer")}>Multilayer</button>
    <button class="settings-toggle" onclick={() => (showSettings = !showSettings)}>⚙</button>
  </div>

  {#if mode === "multilayer" && stats}
    <div class="stats floating">
      Personen: {stats.persons} · Partner: {stats.partner} · Eltern-Kind: {stats.parent} ·
      Geschwister: {stats.sibling} · Paten: {stats.godparent} · Trauzeugen: {stats.witness}
      {#if stats.persons <= 1}
        <span class="empty-hint">Keine Beziehungen für diese Person vorhanden.</span>
      {/if}
    </div>
  {/if}

  {#if showSettings}
    <div class="tree-depth floating">
  {#if mode === "tree" || mode === "couple"}
    <div class="depth-row">
      <label>
        Generationen: {maxDepth}
        <input type="range" min="2" max="10" bind:value={maxDepth} />
      </label>
      {#if mode === "tree"}
        <button onclick={() => (resetPins += 1)}>Pins lösen</button>
      {/if}
    </div>
  {/if}
  {#if mode === "couple"}
    <label>
      <input type="checkbox" bind:checked={showSpouseAncestors} />
      Vorfahren der Ehepartner
    </label>
  {/if}
  {#if mode === "multilayer"}
    <div class="depth-row">
      <label>
        <span class="slider-label">Tiefe:</span>
        <span class="slider-value">{multilayerDepth}</span>
        <input type="range" min="1" max="15" bind:value={multilayerDepth} />
      </label>
      <button
        class="reset-settings"
        onclick={resetSettings}
        title="Cluster-, Physik- und Darstellungs-Slider zurücksetzen"
      >
        ↺
      </button>
    </div>
    <div class="toggle-row">
      <label><input type="checkbox" bind:checked={showParents} /> Eltern-Kind</label>
      <span class="legend-item"><span class="legend-text">(Eltern → Kind)</span> <span class="legend-symbol"><span class="legend-line parent"></span></span></span>
    </div>
    <div class="toggle-row">
      <label><input type="checkbox" bind:checked={showPartners} /> Partner</label>
      <span class="legend-item"><span class="legend-text"></span> <span class="legend-symbol"><span class="legend-line partner"></span></span></span>
    </div>
    <div class="toggle-row">
      <label><input type="checkbox" bind:checked={showSiblings} /> Geschwister</label>
      <span class="legend-item"><span class="legend-text"></span> <span class="legend-symbol"><span class="legend-line sibling"></span></span></span>
    </div>
    <div class="toggle-row">
      <label><input type="checkbox" bind:checked={showPaten} /> Paten</label>
      <span class="legend-item"><span class="legend-text">(Pate → Täufling)</span> <span class="legend-symbol"><span class="legend-dot" style="background:#d97706"></span></span></span>
    </div>
    <div class="toggle-row">
      <label><input type="checkbox" bind:checked={showWitnesses} /> Trauzeugen</label>
      <span class="legend-item"><span class="legend-text">(Trauzeuge → Paar)</span> <span class="legend-symbol"><span class="legend-dot" style="background:#7b1fa2"></span></span></span>
    </div>
    <div class="cluster-row">
      <label title="Wonach die Knoten gruppiert werden">
        Cluster:
        <select bind:value={clusterBy}>
          <option value="none">Keine</option>
          <option value="generation">Generation</option>
          <option value="graph-depth">Graph-Tiefe</option>
          <option value="kinship-degree">Verwandtschaftsgrad</option>
          <option value="family-birth">Familie (Geburt)</option>
          <option value="family-marriage">Familie (Ehe)</option>
          <option value="surname">Nachname</option>
          <option value="sex">Geschlecht</option>
          <option value="birth-place">Geburtsort</option>
          <option value="death-place">Sterbeort</option>
          <option value="children-count">Anzahl Kinder</option>
          <option value="godchildren-count">Anzahl Patenkinder</option>
          <option value="decade">Geburtsjahrzehnt</option>
          <option value="century">Geburtsjahrhundert</option>
        </select>
      </label>
      <button onclick={() => (resetPins += 1)}>Pins lösen</button>
    </div>
    <label title="Wie stark die Knoten zu ihrem Cluster gezogen werden">
      <span class="slider-label">Cluster-Stärke:</span>
      <span class="slider-value">{clusterStrength.toFixed(2)}</span>
      <input type="range" min="0" max="1" step="0.05" bind:value={clusterStrength} />
    </label>
    <label title="Wie weit die Cluster-Zentren auseinanderliegen">
      <span class="slider-label">Cluster-Radius:</span>
      <span class="slider-value">{clusterRadius.toFixed(2)}</span>
      <input type="range" min="0.2" max="1" step="0.05" bind:value={clusterRadius} />
    </label>
    <hr />
    <label title="Niedrig = mehr Nachschwingen, hoch = steifer">
      <span class="slider-label">Dämpfung:</span>
      <span class="slider-value">{physicsDamping.toFixed(2)}</span>
      <input type="range" min="0.1" max="0.9" step="0.05" bind:value={physicsDamping} />
    </label>
    <label title="Niedrig = Simulation läuft länger, hoch = schneller ruhig">
      <span class="slider-label">Abkühlung:</span>
      <span class="slider-value">{physicsAlphaDecay.toFixed(3)}</span>
      <input type="range" min="0.005" max="0.1" step="0.005" bind:value={physicsAlphaDecay} />
    </label>
    <label title="Negativer = weiter auseinander">
      <span class="slider-label">Abstoßung:</span>
      <span class="slider-value">{physicsCharge}</span>
      <input type="range" min="-1000" max="-100" step="50" bind:value={physicsCharge} />
    </label>
    <label title="Größer = längere Kanten">
      <span class="slider-label">Federlänge:</span>
      <span class="slider-value">{physicsLinkDistance}</span>
      <input type="range" min="50" max="300" step="10" bind:value={physicsLinkDistance} />
    </label>
    <label title="Größer = mehr Platz zwischen Knoten">
      <span class="slider-label">Knotenabstand:</span>
      <span class="slider-value">{physicsCollideRadius}</span>
      <input type="range" min="30" max="100" step="5" bind:value={physicsCollideRadius} />
    </label>
    <label title="Dunkle Knotenfüllung (Fokus-Knoten bleibt hell)">
      <input type="checkbox" bind:checked={darkFill} />
      Dunkle Füllung
    </label>
    <label title="Sichtbarkeit der Kanten und Labels (0 = blass, 1 = voll)">
      <span class="slider-label">Sichtbarkeit:</span>
      <span class="slider-value">{contrast.toFixed(2)}</span>
      <input type="range" min="0" max="1" step="0.05" bind:value={contrast} />
    </label>
    <label title="Dicke der Kanten">
      <span class="slider-label">Linienstärke:</span>
      <span class="slider-value">{linkWidth.toFixed(1)}</span>
      <input type="range" min="0.5" max="3" step="0.1" bind:value={linkWidth} />
    </label>
  {/if}
  <label title="Deckkraft des Hintergrund-Overlays (0 = Bild sichtbar, 1 = verdeckt)">
    <span class="slider-label">Hintergrund:</span>
    <span class="slider-value">{bgOpacity.toFixed(2)}</span>
    <input type="range" min="0" max="1" step="0.05" bind:value={bgOpacity} />
  </label>
    </div>
  {/if}

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if graph === null}
  <p>Lade Daten …</p>
{:else if mode === "tree"}
  <TreeView {graph} {uid} {maxDepth} {resetPins} />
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
    {darkFill}
    {contrast}
    {linkWidth}
    onStats={(s) => (stats = s)}
  />
{/if}
</div>

<style>
  .chart-wrapper {
    position: relative;
  }
  .tree-modes.floating {
    position: absolute;
    top: 0.5rem;
    left: 0.5rem;
    z-index: 10;
    margin: 0;
  }
  .settings-toggle {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.25rem 0.5rem;
    cursor: pointer;
    font-size: 1rem;
  }
  .stats.floating {
    position: absolute;
    top: 3.5rem;
    left: 0.5rem;
    z-index: 10;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.25rem 0.5rem;
    font-size: 0.85rem;
    color: var(--text-muted);
  }
  .empty-hint {
    margin-left: 0.5rem;
    color: var(--text-muted);
    font-style: italic;
  }
  .legend-text {
    display: inline-block;
    width: 120px;
    text-align: left;
    white-space: nowrap;
  }
  .legend-symbol {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
  }
  .tree-depth.floating {
    position: absolute;
    top: 5.5rem;
    left: 0.5rem;
    z-index: 10;
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0.5rem;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem;
    max-height: calc(100vh - 200px);
    overflow-y: auto;
    max-width: 340px;
    margin: 0;
  }
  .depth-row {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .reset-settings {
    margin-left: auto;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.15rem 0.4rem;
    cursor: pointer;
    font-size: 0.9rem;
  }
  .reset-settings:hover {
    background: var(--accent-light);
  }
  .toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
  }
  .cluster-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
  }
  .tree-depth.floating label:has(input[type="range"]) {
    display: flex;
    align-items: center;
    gap: 0.4rem;
  }
  .slider-label {
    margin-right: auto;
  }
  .tree-depth.floating hr {
    width: 100%;
    border: none;
    border-top: 1px solid var(--border);
    margin: 0.25rem 0;
  }
</style>