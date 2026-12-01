<script>
  import { preview, exportData } from "../lib/api.js";
  import { filterConfig } from "../lib/filterConfig.js";

  /** @type {any} */
  let previewResult = $state(null);
  /** @type {any} */
  let exportResult = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {boolean} */
  let loading = $state(false);

  async function doPreview() {
    loading = true;
    error = null;
    previewResult = null;
    exportResult = null;
    try {
      previewResult = await preview($filterConfig);
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }

  async function doExport() {
    loading = true;
    error = null;
    exportResult = null;
    try {
      exportResult = await exportData($filterConfig);
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }
</script>

<h2>Datenschutz</h2>

<section class="card">
  <h3>Filter</h3>

  <div class="filter-row">
    <label class="filter-check">
      <input type="checkbox" bind:checked={$filterConfig.max_age_years.enabled} />
      <span>Max. Alter (Jahre)</span>
    </label>
    <input type="number" class="filter-value" aria-label="Max. Alter in Jahren" bind:value={$filterConfig.max_age_years.value} />
  </div>

  <div class="filter-row">
    <label class="filter-check">
      <input type="checkbox" bind:checked={$filterConfig.embargo_years.enabled} />
      <span>Sperrfrist (Jahre)</span>
    </label>
    <input type="number" class="filter-value" aria-label="Sperrfrist in Jahren" bind:value={$filterConfig.embargo_years.value} />
  </div>

  <div class="filter-row">
    <label class="filter-check">
      <input type="checkbox" bind:checked={$filterConfig.exclude_unknown_dates.enabled} />
      <span>Unbekannte Daten ausschließen</span>
    </label>
  </div>

  <div class="filter-row">
    <label class="filter-check">
      <input
        type="checkbox"
        bind:checked={$filterConfig.exclude_events_with_excluded_person.enabled}
      />
      <span>Ereignisse mit ausgeschlossenen Personen ausschließen</span>
    </label>
  </div>

  <div class="filter-row">
    <label class="filter-check">
      <input
        type="checkbox"
        bind:checked={$filterConfig.exclude_families_with_excluded_person.enabled}
      />
      <span>Familien mit ausgeschlossenen Personen ausschließen</span>
    </label>
    <select class="filter-value" aria-label="Familien-Ausschlussmodus" bind:value={$filterConfig.exclude_families_with_excluded_person.mode}>
      <option value="all">wenn alle ausgeschlossen</option>
      <option value="any">wenn einer ausgeschlossen</option>
    </select>
  </div>

  <div class="filter-row">
    <label class="filter-check" for="reference-year">
      <span>Referenzjahr</span>
    </label>
    <input
      id="reference-year"
      type="number"
      class="filter-value"
      bind:value={$filterConfig.reference_year}
    />
  </div>
</section>

<section class="card">
  <h3>Aktionen</h3>
  <div class="actions">
    <button onclick={doPreview} disabled={loading}>
      {loading ? "Berechne …" : "Vorschau"}
    </button>
    <button onclick={doExport} disabled={loading}>
      {loading ? "Exportiere …" : "Exportieren"}
    </button>
  </div>
</section>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if previewResult}
  <section class="card">
    <h3>Vorschau</h3>
    <ul>
      <li>Ausgeschlossene Personen: {previewResult.excluded_persons}</li>
      <li>Ausgeschlossene Ereignisse: {previewResult.excluded_events}</li>
      <li>Ausgeschlossene Familien: {previewResult.excluded_families}</li>
    </ul>
    {#if Object.keys(previewResult.person_reasons ?? {}).length > 0}
      <h4>Gründe (Auszug)</h4>
      <ul>
        {#each Object.entries(previewResult.person_reasons) as [pid, reason]}
          <li>{pid}: {reason}</li>
        {/each}
      </ul>
    {/if}
  </section>
{/if}

{#if exportResult}
  <section class="card">
    <h3>Export</h3>
    <ul>
      <li>Release: {exportResult.release}</li>
      <li>Pfad: {exportResult.path}</li>
      <li>Ausgeschlossene Personen: {exportResult.excluded_persons}</li>
      <li>Ausgeschlossene Ereignisse: {exportResult.excluded_events}</li>
      <li>Ausgeschlossene Familien: {exportResult.excluded_families}</li>
    </ul>
  </section>
{/if}