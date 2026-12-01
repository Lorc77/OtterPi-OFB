<script>
  import { importGedcom, importGedcomUpload } from "../lib/api.js";

  /** @type {string} */
  let path = $state("data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged");
  /** @type {File | null} */
  let file = $state(null);
  /** @type {any} */
  let result = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {boolean} */
  let loading = $state(false);

  /**
   * @param {Event} event
   */
  function onFileChange(event) {
    const input = /** @type {HTMLInputElement} */ (event.currentTarget);
    file = input.files?.[0] ?? null;
  }

  async function doImportPath() {
    loading = true;
    error = null;
    result = null;
    try {
      result = await importGedcom(path);
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }

  async function doImportUpload() {
    if (!file) {
      error = "Bitte eine Datei auswählen.";
      return;
    }
    loading = true;
    error = null;
    result = null;
    try {
      result = await importGedcomUpload(file);
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }
</script>

<h2>Import</h2>

<section class="card">
  <h3>Datei hochladen</h3>
  <label>
    GEDCOM-Datei:
    <input type="file" accept=".ged,.gedcom" onchange={onFileChange} />
  </label>
  <button onclick={doImportUpload} disabled={loading || !file}>
    {loading ? "Importiere …" : "Hochladen & Importieren"}
  </button>
</section>

<section class="card">
  <h3>Oder Pfad auf dem Server</h3>
  <label>
    GEDCOM-Datei (Pfad):
    <input type="text" bind:value={path} />
  </label>
  <button onclick={doImportPath} disabled={loading}>
    {loading ? "Importiere …" : "Importieren"}
  </button>
</section>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if result}
  <section class="card">
    <h3>Ergebnis</h3>
    <ul>
    <li>Personen: {result.persons}</li>
    <li>Familien: {result.families}</li>
    <li>Ereignisse: {result.events}</li>
    <li>Quellen: {result.sources}</li>
    <li>Orte: {result.places}</li>
    <li>Beziehungen: {result.relations}</li>
    <li>Quellenzuordnungen: {result.citations}</li>
    <li>Status: {result.status}</li>
  </ul>

  {#if result.unknown_tags?.length > 0}
    <h4>Unbekannte Tags</h4>
    <ul>
      {#each result.unknown_tags as tag}
        <li>{tag}</li>
      {/each}
    </ul>
  {/if}

  {#if result.parser_errors?.length > 0}
    <h4>Parser-Fehler</h4>
    <ul>
      {#each result.parser_errors as err}
        <li>{err}</li>
      {/each}
    </ul>
  {/if}

  {#if result.validation_errors?.length > 0}
    <h4>Validierungsfehler</h4>
    <ul>
      {#each result.validation_errors as err}
        <li>{err}</li>
      {/each}
    </ul>
    {/if}
  </section>
{/if}