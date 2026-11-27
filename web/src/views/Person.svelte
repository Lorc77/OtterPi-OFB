<script>
  import { onMount } from "svelte";
  import { loadPerson, loadPlaces, loadSources } from "../lib/data.js";
  import { navigate } from "../lib/router.js";

  /** @type {{ uid: string }} */
  let { uid } = $props();

  /** @type {any} */
  let person = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {any} */
  let sources = $state(null);
  /** @type {any} */
  let places = $state(null);

  onMount(() => {
    loadSources()
      .then((s) => {
        sources = s;
      })
      .catch(() => {});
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

  /**
   * @param {string} sourceId
   * @returns {string}
   */
  function sourceTitle(sourceId) {
    if (!sources) return sourceId;
    return sources[sourceId]?.title ?? sourceId;
  }

  $effect(() => {
    const currentUid = uid;
    person = null;
    error = null;
    loadPerson(currentUid)
      .then((p) => {
        person = p;
      })
      .catch((e) => {
        error = e instanceof Error ? e.message : String(e);
      });
  });
</script>

{#if error}
  <p>Fehler: {error}</p>
{:else if person === null}
  <p>Lade Person …</p>
{:else}
  <h2>{person.names[0]?.full ?? person.uid}</h2>
  <p>Geschlecht: {person.sex}</p>

  <h3>Namen</h3>
  <ul>
    {#each person.names as name}
      <li>
        {name.full}
        {#if name.type !== "primary"}<em>({name.type})</em>{/if}
        {#if name.married_name}– Ehename: {name.married_name}{/if}
        {#if name.call_name}– Rufname: {name.call_name}{/if}
      </li>
    {/each}
  </ul>

  <h3>Ereignisse</h3>
  <ul>
    {#each person.events as event}
      <li>
        <strong>{event.type}</strong>
        {#if event.date}– {event.date}{/if}
        {#if event.place_id}– Ort: {placeName(event.place_id)}{/if}
        {#if event.citations?.length > 0}
          <ul>
            {#each event.citations as c}
              <li>
                Quelle: {sourceTitle(c.source_id)}
                {#if c.page}, {c.page}{/if}
                {#if c.text}– {c.text}{/if}
              </li>
            {/each}
          </ul>
        {/if}
      </li>
    {/each}
  </ul>

  {#if person.citations?.length > 0}
    <h3>Quellen (Person)</h3>
    <ul>
      {#each person.citations as c}
        <li>
          Quelle: {sourceTitle(c.source_id)}
          {#if c.page}, {c.page}{/if}
          {#if c.text}– {c.text}{/if}
        </li>
      {/each}
    </ul>
  {/if}

  {#if person.notes?.length > 0}
    <h3>Notizen</h3>
    <ul>
      {#each person.notes as note}
        <li>{note}</li>
      {/each}
    </ul>
  {/if}

  {#if person.religion}
    <h3>Religion</h3>
    <p>{person.religion}</p>
  {/if}

  {#if person.families.length > 0}
    <h3>Familien (als Partner)</h3>
    <ul>
      {#each person.families as familyId}
        <li>
          <a href={`/family/${familyId}`} onclick={(e) => { e.preventDefault(); navigate(`/family/${familyId}`); }}>
            {familyId}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if person.child_in.length > 0}
    <h3>Elternfamilie</h3>
    <ul>
      {#each person.child_in as familyId}
        <li>
          <a href={`/family/${familyId}`} onclick={(e) => { e.preventDefault(); navigate(`/family/${familyId}`); }}>
            {familyId}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if person.godparent_uids?.length > 0}
    <h3>Paten</h3>
    <ul>
      {#each person.godparent_uids as gUid, i}
        <li>
          <a href={`/person/${gUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${gUid}`); }}>
            {person.godparent_names[i] ?? gUid}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if person.godchildren_uids?.length > 0}
    <h3>Patenkinder</h3>
    <ul>
      {#each person.godchildren_uids as gUid, i}
        <li>
          <a href={`/person/${gUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${gUid}`); }}>
            {person.godchildren_names[i] ?? gUid}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if person.godparent_freetext?.length > 0}
    <h3>Paten (Freitext)</h3>
    <ul>
      {#each person.godparent_freetext as text}
        <li>{text}</li>
      {/each}
    </ul>
  {/if}

  {#if person.witness_uids?.length > 0}
    <h3>Trauzeugen (bei meinen Ehen)</h3>
    <ul>
      {#each person.witness_uids as wUid, i}
        <li>
          <a href={`/person/${wUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${wUid}`); }}>
            {person.witness_names[i] ?? wUid}
          </a>
        </li>
      {/each}
    </ul>
  {/if}

  {#if person.witness_of?.length > 0}
    <h3>Trauzeuge bei</h3>
    <ul>
      {#each person.witness_of as familyId}
        <li>
          <a href={`/family/${familyId}`} onclick={(e) => { e.preventDefault(); navigate(`/family/${familyId}`); }}>
            {familyId}
          </a>
        </li>
      {/each}
    </ul>
  {/if}
{/if}