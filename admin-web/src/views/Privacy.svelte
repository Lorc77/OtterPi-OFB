<script>
  import { preview } from "../lib/api.js";
  import { filterConfig } from "../lib/filterConfig.js";

  /** @type {any} */
  let result = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {boolean} */
  let loading = $state(false);

  async function doPreview() {
    loading = true;
    error = null;
    result = null;
    try {
      result = await preview($filterConfig);
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      loading = false;
    }
  }
</script>

<h2>Datenschutz</h2>

<fieldset>
  <legend>Filter</legend>

  <label>
    <input type="checkbox" bind:checked={$filterConfig.max_age_years.enabled} />
    Max. Alter (Jahre):
    <input type="number" bind:value={$filterConfig.max_age_years.value} />
  </label>

  <label>
    <input type="checkbox" bind:checked={$filterConfig.embargo_years.enabled} />
    Sperrfrist (Jahre):
    <input type="number" bind:value={$filterConfig.embargo_years.value} />
  </label>

  <label>
    <input type="checkbox" bind:checked={$filterConfig.exclude_unknown_dates.enabled} />
    Unbekannte Daten ausschließen
  </label>

  <label>
    <input
      type="checkbox"
      bind:checked={$filterConfig.exclude_events_with_excluded_person.enabled}
    />
    Ereignisse mit ausgeschlossenen Personen ausschließen
  </label>

  <label>
    <input
      type="checkbox"
      bind:checked={$filterConfig.exclude_families_with_excluded_person.enabled}
    />
    Familien mit ausgeschlossenen Personen ausschließen
    <select bind:value={$filterConfig.exclude_families_with_excluded_person.mode}>
      <option value="all">wenn alle ausgeschlossen</option>
      <option value="any">wenn einer ausgeschlossen</option>
    </select>
  </label>

  <label>
    Referenzjahr:
    <input type="number" bind:value={$filterConfig.reference_year} />
  </label>
</fieldset>

<button onclick={doPreview} disabled={loading}>
  {loading ? "Berechne …" : "Vorschau"}
</button>

{#if error}
  <p class="error">Fehler: {error}</p>
{/if}

{#if result}
  <h3>Vorschau</h3>
  <ul>
    <li>Ausgeschlossene Personen: {result.excluded_persons}</li>
    <li>Ausgeschlossene Ereignisse: {result.excluded_events}</li>
    <li>Ausgeschlossene Familien: {result.excluded_families}</li>
  </ul>

  {#if Object.keys(result.person_reasons ?? {}).length > 0}
    <h4>Gründe (Auszug)</h4>
    <ul>
      {#each Object.entries(result.person_reasons) as [pid, reason]}
        <li>{pid}: {reason}</li>
      {/each}
    </ul>
  {/if}
{/if}