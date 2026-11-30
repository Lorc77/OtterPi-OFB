<script>
  import { onMount } from "svelte";
  import { loadPerson, loadPlaces, loadSources, loadFamily } from "../lib/data.js";
  import { NAME_TYPE_LABELS, EVENT_TYPE_LABELS, SEX_LABELS, label, formatDate } from "../lib/labels.js";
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
  /** @type {any[]} */
  let families = $state([]);
  /** @type {any[]} */
  let childInFamilies = $state([]);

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
   * @param {string} sourceId
   * @returns {string}
   */
  function sourceTitle(sourceId) {
    if (!sources) return sourceId;
    return sources[sourceId]?.title ?? sourceId;
  }

  /**
   * @param {string} placeId
   * @returns {string}
   */
  function placeName(placeId) {
    if (!places) return placeId;
    return places[placeId]?.name ?? placeId;
  }

  /**
   * @param {any} name
   * @returns {string}
   */
  function displayName(name) {
    if (!name) return "";
    return (name.full ?? "").replace(/\//g, "").trim();
  }

  $effect(() => {
    const currentUid = uid;
    person = null;
    error = null;
    families = [];
    childInFamilies = [];
    loadPerson(currentUid)
      .then(async (p) => {
        person = p;
        const fams = await Promise.all(
          p.families.map((/** @type {string} */ fid) => loadFamily(fid))
        );
        families = fams;
        const childFams = await Promise.all(
          p.child_in.map((/** @type {string} */ fid) => loadFamily(fid))
        );
        childInFamilies = childFams;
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
  <h2>{displayName(person.names[0]) || person.uid}</h2>
  <p>Geschlecht: {label(SEX_LABELS, person.sex)}</p>

  <h3>Namen</h3>
  <ul>
    {#each person.names as name}
      <li>
        {displayName(name)}
        {#if name.type !== "primary"}<em>({label(NAME_TYPE_LABELS, name.type)})</em>{/if}
        {#if name.married_name}– Ehename: {name.married_name}{/if}
        {#if name.call_name}– Rufname: {name.call_name}{/if}
      </li>
    {/each}
  </ul>

  <h3>Ereignisse</h3>
  <ul>
    {#each person.events as event}
      <li>
        <strong>{label(EVENT_TYPE_LABELS, event.type)}</strong>
        {#if event.date}– {formatDate(event)}{/if}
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

  {#if childInFamilies.length > 0}
    <h3>Eltern</h3>
    <ul>
      {#each childInFamilies as fam}
        {#each fam.partner_uids as pUid, i}
          <li>
            <a
              href={`/person/${pUid}`}
              onclick={(e) => {
                e.preventDefault();
                navigate(`/person/${pUid}`);
              }}
            >
              {fam.partner_names[i] ?? pUid}
            </a>
          </li>
        {/each}
      {/each}
    </ul>
  {/if}

  {#if families.length > 0}
    <h3>Ehepartner</h3>
    <ul>
      {#each families as fam}
        {#each fam.partner_uids as pUid, i}
          {#if pUid !== person.uid}
            <li>
              <a
                href={`/person/${pUid}`}
                onclick={(e) => {
                  e.preventDefault();
                  navigate(`/person/${pUid}`);
                }}
              >
                {fam.partner_names[i] ?? pUid}
              </a>
            </li>
          {/if}
        {/each}
      {/each}
    </ul>
  {/if}

  {#if families.length > 0}
    <h3>Kinder</h3>
    <ul>
      {#each families as fam}
        {#each fam.child_uids as cUid, i}
          <li>
            <a
              href={`/person/${cUid}`}
              onclick={(e) => {
                e.preventDefault();
                navigate(`/person/${cUid}`);
              }}
            >
              {fam.child_names[i] ?? cUid}
            </a>
          </li>
        {/each}
      {/each}
    </ul>
  {/if}

  {#if person.godparent_uids?.length > 0}
    <h3>Paten</h3>
    <ul>
      {#each person.godparent_uids as gUid, i}
        <li>
          <a
            href={`/person/${gUid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${gUid}`);
            }}
          >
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
          <a
            href={`/person/${gUid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${gUid}`);
            }}
          >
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
          <a
            href={`/person/${wUid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${wUid}`);
            }}
          >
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
          <a
            href={`/family/${familyId}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/family/${familyId}`);
            }}
          >
            Familie {familyId}
          </a>
        </li>
      {/each}
    </ul>
  {/if}
{/if}