<script>
  import { onMount } from "svelte";
  import { loadFamily, loadPlaces } from "../lib/data.js";
  import { FAMILY_TYPE_LABELS, label, formatDate } from "../lib/labels.js";
  import { navigate } from "../lib/router.js";

  /** @type {{ id: string }} */
  let { id } = $props();

  /** @type {any} */
  let family = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {any} */
  let places = $state(null);

  onMount(() => {
    loadPlaces()
      .then((p) => {
        places = p;
      })
      .catch(() => {});
  });

  /**
   * @param {string} placeId
   * @returns {string}
   */
  function placeName(placeId) {
    if (!places) return placeId;
    return places[placeId]?.name ?? placeId;
  }

  $effect(() => {
    const currentId = id;
    family = null;
    error = null;
    loadFamily(currentId)
      .then((f) => {
        family = f;
      })
      .catch((e) => {
        error = e instanceof Error ? e.message : String(e);
      });
  });
</script>

{#if error}
  <p>Fehler: {error}</p>
{:else if family === null}
  <p>Lade Familie …</p>
{:else}
  <h2>Familie {family.partner_names?.join(" & ") || family.id}</h2>
  <p>Typ: {label(FAMILY_TYPE_LABELS, family.type)}</p>

  {#if family.marriage}
    <h3>Heirat</h3>
    <p>
      {formatDate(family.marriage) || "?"}
      {#if family.marriage.place_id}– Ort: {placeName(family.marriage.place_id)}{/if}
    </p>
  {/if}

  <h3>Partner</h3>
  <ul>
    {#each family.partner_uids as uid, i}
      <li>
        <a
          href={`/person/${uid}`}
          onclick={(e) => {
            e.preventDefault();
            navigate(`/person/${uid}`);
          }}
        >
          {family.partner_names[i] ?? uid}
        </a>
      </li>
    {/each}
  </ul>

  {#if family.child_uids.length > 0}
    <h3>Kinder</h3>
    <ul>
      {#each family.child_uids as uid, i}
        <li>
          <a
            href={`/person/${uid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${uid}`);
            }}
          >
            {family.child_names[i] ?? uid}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if family.witness_uids?.length > 0}
    <h3>Trauzeugen</h3>
    <ul>
      {#each family.witness_uids as wUid, i}
        <li>
          <a href={`/person/${wUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${wUid}`); }}>
            {family.witness_names[i] ?? wUid}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if family.witnesses_freetext?.length > 0}
    <h3>Trauzeugen (Freitext)</h3>
    <ul>
      {#each family.witnesses_freetext as text}
        <li>{text}</li>
      {/each}
    </ul>
  {/if}
{/if}