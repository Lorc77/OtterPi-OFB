<script>
  import { exportData } from "../lib/api.js";
  import { filterConfig } from "../lib/filterConfig.js";

  /** @type {any} */
  let result = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {boolean} */
  let loading = $state(false);

  async function doExport() {
    loading = true;
    error = null;
    result = null;
    try {
      result = await exportData($filterConfig);
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }
</script>

<h2>Export</h2>

<p>
  Die Filter-Konfiguration aus dem Tab <strong>Datenschutz</strong> wird verwendet.
</p>

<button onclick={doExport} disabled={loading}>
  {loading ? "Exportiere …" : "Exportieren"}
</button>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if result}
  <h3>Ergebnis</h3>
  <ul>
    <li>Release: {result.release}</li>
    <li>Pfad: {result.path}</li>
    <li>Ausgeschlossene Personen: {result.excluded_persons}</li>
    <li>Ausgeschlossene Ereignisse: {result.excluded_events}</li>
    <li>Ausgeschlossene Familien: {result.excluded_families}</li>
  </ul>
{/if}