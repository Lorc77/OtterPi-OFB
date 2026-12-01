<script>
  import { onMount } from "svelte";
  import { loadIndex } from "../lib/data.js";
  import { navigate } from "../lib/router.js";
  import { persons as personsStore, sexClass as sexClassRaw } from "../lib/persons.js";
  let map = $derived($personsStore);
  function sexClass(/** @type {string} */ uid) { return sexClassRaw(map, uid); }

  /** @type {{ surname: string }} */
  let { surname } = $props();

  /** @type {any} */
  let index = $state(null);
  /** @type {string | null} */
  let error = $state(null);

  onMount(async () => {
    try {
      index = await loadIndex();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    }
  });

  let persons = $derived.by(() => {
    if (!index) return [];
    const fields = index.fields;
    const uidIdx = fields.indexOf("uid");
    const nameIdx = fields.indexOf("name");
    const surnameIdx = fields.indexOf("surname");
    const birthIdx = fields.indexOf("birth_year");
    const deathIdx = fields.indexOf("death_year");
    return index.persons
      .filter((/** @type {any} */ p) => p[surnameIdx] === surname)
      .map((/** @type {any} */ p) => ({
        uid: p[uidIdx],
        name: p[nameIdx],
        birth: p[birthIdx],
        death: p[deathIdx],
      }))
      .sort((/** @type {any} */ a, /** @type {any} */ b) => (a.birth ?? 9999) - (b.birth ?? 9999));
  });
</script>

<h2>Familienname: {surname}</h2>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if index === null}
  <p>Lade …</p>
{:else}
  <p class="muted">{persons.length} Personen</p>
  <ul class="person-list">
    {#each persons as p}
      <li>
        <a
          class={sexClass(p.uid)}
          href={`/person/${p.uid}`}
          onclick={(e) => {
            e.preventDefault();
            navigate(`/person/${p.uid}`);
          }}
        >
          {p.name}
        </a>
        {#if p.birth || p.death}
          <span class="years">({p.birth ?? "?"}–{p.death ?? "?"})</span>
        {/if}
      </li>
    {/each}
  </ul>
{/if}