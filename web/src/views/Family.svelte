<script>
  import { onMount } from "svelte";
  import { loadFamily, loadPlaces, loadSources } from "../lib/data.js";
  import { FAMILY_TYPE_LABELS, EVENT_TYPE_LABELS, QUALITY_LABELS, label, formatDate } from "../lib/labels.js";
  import { navigate } from "../lib/router.js";
  import Icon from "../lib/Icon.svelte";
  import { persons, sexClass as sexClassRaw, lifespanOf as lifespanOfRaw } from "../lib/persons.js";
  let map = $derived($persons);
  function sexClass(/** @type {string} */ uid) { return sexClassRaw(map, uid); }
  function lifespanOf(/** @type {string} */ uid) { return lifespanOfRaw(map, uid); }

  /** @type {{ id: string }} */
  let { id } = $props();

  /** @type {any} */
  let family = $state(null);
  /** @type {string | null} */
  let error = $state(null);
  /** @type {any} */
  let places = $state(null);
  /** @type {any} */
  let sources = $state(null);

  onMount(() => {
    loadPlaces()
      .then((p) => {
        places = p;
      })
      .catch(() => {});
    loadSources()
      .then((s) => {
        sources = s;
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

  /**
   * @param {string} type
   * @returns {string | null}
   */
  function eventIcon(type) {
    switch (type) {
      case "BIRT": return "birth";
      case "CHR": return "baptism";
      case "DEAT": return "death";
      case "BURI": return "burial";
      case "MARR": return "marriage";
      case "DIV": return "divorce";
      case "OCCU": return "occupation";
      case "RESI": return "residence";
      default: return null;
    }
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
  <p class="error">Fehler: {error}</p>
{:else if family === null}
  <p>Lade Familie …</p>
{:else}
  <h2>
    Familie
    {#if family.partner_uids?.length > 0}
      {#each family.partner_uids as uid, i}
        {#if i > 0}{" & "}{/if}
        <span class={sexClass(uid)}>{family.partner_names[i] ?? uid}</span>
      {/each}
    {:else}
      {family.id}
    {/if}
  </h2>

  <section class="card">
    <h3>Familie</h3>
    <p>Typ: {label(FAMILY_TYPE_LABELS, family.type)}</p>
  </section>

  {#if family.marriage}
    {@const dateNote = family.marriage.notes?.find((/** @type {string} */ n) => n === "geschätzt" || n === "errechnet")}
    {@const otherNotes = family.marriage.notes?.filter((/** @type {string} */ n) => n !== "geschätzt" && n !== "errechnet") ?? []}
    <section class="card">
      <h3><Icon name="marriage" /> Heirat</h3>
      <p>
        {formatDate(family.marriage) || "?"}
        {#if dateNote}<span class="quality">({dateNote})</span>{/if}
        {#if family.marriage.place_id}– Ort: <Icon name="place" /> {placeName(family.marriage.place_id)}{/if}
      </p>
      {#if otherNotes.length > 0}
        <div class="event-notes">
          {#each otherNotes as note}
            <p>{note}</p>
          {/each}
        </div>
      {/if}
      {#if family.marriage.citations?.length > 0 || family.marriage.source_freetext?.length > 0}
        <h4>Quellen</h4>
        {#if family.marriage.citations?.length > 0}
          <ul>
            {#each family.marriage.citations as c}
              <li>
                Quelle: {sourceTitle(c.source_id)}
                {#if c.page}, {c.page}{/if}
                {#if c.quality != null}
                  <span class="quality">({label(QUALITY_LABELS, String(c.quality))})</span>
                {/if}
                {#if c.text}– {c.text}{/if}
                {#if c.note}– <em>{c.note}</em>{/if}
              </li>
            {/each}
          </ul>
        {/if}
        {#if family.marriage.source_freetext?.length > 0}
          <ul>
            {#each family.marriage.source_freetext as text}
              <li>Quelle (Freitext): {text}</li>
            {/each}
          </ul>
        {/if}
      {/if}
    </section>
  {/if}

  {#if family.events?.length > 0}
    <section class="card">
      <h3>Weitere Ereignisse</h3>
      <ul>
        {#each family.events as event}
          {@const icon = eventIcon(event.type)}
          <li>
            <strong>
              {#if icon}<Icon name={icon} />{/if}
              {label(EVENT_TYPE_LABELS, event.type)}
            </strong>
            {#if event.date}– {formatDate(event)}{/if}
            {#if event.place_id}– Ort: <Icon name="place" /> {placeName(event.place_id)}{/if}
            {#if event.source_freetext?.length > 0}
              <ul>
                {#each event.source_freetext as text}
                  <li>Quelle (Freitext): {text}</li>
                {/each}
              </ul>
            {/if}
          </li>
        {/each}
      </ul>
    </section>
  {/if}

  <section class="card">
    <h3>Partner</h3>
    <ul>
      {#each family.partner_uids as uid, i}
        <li>
          <a
            class={sexClass(uid)}
            href={`/person/${uid}`}
            onclick={(e) => {
              e.preventDefault();
              navigate(`/person/${uid}`);
            }}
          >
            {family.partner_names[i] ?? uid}
          </a>
          <span class="years">{lifespanOf(uid)}</span>
        </li>
      {/each}
    </ul>
  </section>

  {#if family.child_uids.length > 0}
    <section class="card">
      <h3>Kinder</h3>
      <ul>
        {#each family.child_uids as uid, i}
          <li>
            <a
              class={sexClass(uid)}
              href={`/person/${uid}`}
              onclick={(e) => {
                e.preventDefault();
                navigate(`/person/${uid}`);
              }}
            >
              {family.child_names[i] ?? uid}
            </a>
            <span class="years">{lifespanOf(uid)}</span>
          </li>
        {/each}
      </ul>
    </section>
  {/if}

  {#if family.witness_uids?.length > 0 || family.witnesses_freetext?.length > 0}
    <section class="card">
      <h3>Trauzeugen</h3>
      {#if family.witness_uids?.length > 0}
        <ul>
          {#each family.witness_uids as wUid, i}
            <li>
              <a
                class={sexClass(wUid)}
                href={`/person/${wUid}`}
                onclick={(e) => {
                  e.preventDefault();
                  navigate(`/person/${wUid}`);
                }}
              >
                {family.witness_names[i] ?? wUid}
              </a>
              <span class="years">{lifespanOf(wUid)}</span>
            </li>
          {/each}
        </ul>
      {/if}
      {#if family.witnesses_freetext?.length > 0}
        <h4>Freitext</h4>
        <ul>
          {#each family.witnesses_freetext as text}
            <li>{text}</li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}

  {#if family.citations?.length > 0 || family.source_freetext?.length > 0}
    <section class="card">
      <h3><Icon name="source" /> Quellen</h3>
      {#if family.citations?.length > 0}
        <ul>
          {#each family.citations as c}
            <li>
              Quelle: {sourceTitle(c.source_id)}
              {#if c.page}, {c.page}{/if}
              {#if c.quality != null}
                <span class="quality">({label(QUALITY_LABELS, String(c.quality))})</span>
              {/if}
              {#if c.text}– {c.text}{/if}
              {#if c.note}– <em>{c.note}</em>{/if}
            </li>
          {/each}
        </ul>
      {/if}
      {#if family.source_freetext?.length > 0}
        <h4>Quellen (Freitext)</h4>
        <ul>
          {#each family.source_freetext as text}
            <li>{text}</li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}

  {#if family.notes?.length > 0}
    <section class="card">
      <h3>Notizen</h3>
      <ul>
        {#each family.notes as note}
          <li>{note}</li>
        {/each}
      </ul>
    </section>
  {/if}
{/if}