<script>
  import { onMount } from "svelte";
  import { loadPerson, loadPlaces, loadSources, loadFamily } from "../lib/data.js";
  import { NAME_TYPE_LABELS, EVENT_TYPE_LABELS, SEX_LABELS, QUALITY_LABELS, label, formatDate, formatAge } from "../lib/labels.js";
  import { navigate } from "../lib/router.js";
  import Icon from "../lib/Icon.svelte";
  import { persons, sexClass as sexClassRaw, lifespanOf as lifespanOfRaw } from "../lib/persons.js";
  let map = $derived($persons);
  function sexClass(/** @type {string} */ uid) { return sexClassRaw(map, uid); }
  function lifespanOf(/** @type {string} */ uid) { return lifespanOfRaw(map, uid); }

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
    loadSources().then((s) => { sources = s; }).catch(() => {});
    loadPlaces().then((p) => { places = p; }).catch(() => {});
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

  /**
   * @param {number} n
   * @returns {string}
   */
  function roman(n) {
    /** @type {[number, string][]} */
    const map = [
      [10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"],
    ];
    let result = "";
    for (const [value, symbol] of map) {
      while (n >= value) {
        result += symbol;
        n -= value;
      }
    }
    return result;
  }

  /**
   * @param {any} event
   * @returns {boolean}
   */
  function isExactDate(event) {
    return event.date_type === "exact" && !!event.day && !!event.month;
  }

  /**
   * @param {any} person
   * @returns {{ range: string, age: number | null, ageApprox: boolean }}
   */
  function lifespan(person) {
    const birth = person.events?.find((/** @type {any} */ e) => e.type === "BIRT" && e.year);
    const chr = person.events?.find((/** @type {any} */ e) => e.type === "CHR" && e.year);
    const death = person.events?.find((/** @type {any} */ e) => e.type === "DEAT" && e.year);
    const buri = person.events?.find((/** @type {any} */ e) => e.type === "BURI" && e.year);

    const birthEvent = birth ?? chr;
    const deathEvent = death ?? buri;

    const by = birthEvent?.year;
    const dy = deathEvent?.year;

    const bLabel = by ? String(by) : "?";
    const dLabel = dy ? String(dy) : "?";

    const age = by && dy ? dy - by : null;

    const birthApprox = !birth || !isExactDate(birth);
    const deathApprox = !death || !isExactDate(death);

    return {
      range: `${bLabel}–${dLabel}`,
      age,
      ageApprox: birthApprox || deathApprox,
    };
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

  let sortedEvents = $derived.by(() => {
    if (!person) return [];
    return [...person.events].sort((/** @type {any} */ a, /** @type {any} */ b) => {
      const ya = a.year ?? 9999;
      const yb = b.year ?? 9999;
      if (ya !== yb) return ya - yb;
      const ma = a.month ?? 0;
      const mb = b.month ?? 0;
      if (ma !== mb) return ma - mb;
      const da = a.day ?? 0;
      const db = b.day ?? 0;
      return da - db;
    });
  });

  let sortedFamilies = $derived.by(() => {
    return [...families].sort((/** @type {any} */ a, /** @type {any} */ b) => {
      const ya = a.marriage?.year ?? 9999;
      const yb = b.marriage?.year ?? 9999;
      return ya - yb;
    });
  });
</script>

{#if error}
  <p class="error">Fehler: {error}</p>
{:else if person === null}
  <p>Lade Person …</p>
{:else}
  {@const life = lifespan(person)}
  <div class="person-header">
    <h2>
      <span class={sexClass(person.uid)}>{displayName(person.names[0]) || person.uid}</span>
      {#if life.age != null}
        ({life.ageApprox ? "~" : ""}{life.age} Jahre)
      {/if}
    </h2>
    <a
      class="btn"
      href={`/explore/${person.uid}`}
      onclick={(e) => {
        e.preventDefault();
        navigate(`/explore/${person.uid}`);
      }}
    >
      Stammbaum anzeigen
    </a>
  </div>
  <p class="lifespan">{life.range}</p>

  <section class="card">
    <h3>Person</h3>
    <p class="person-meta">
      <span>
        Geschlecht:
        {#if person.sex === "M"}<Icon name="male" />{/if}
        {#if person.sex === "F"}<Icon name="female" />{/if}
        {label(SEX_LABELS, person.sex)}
      </span>
      {#if person.religion}
        <span>
          Religion: {person.religion}
          {#if person.religion_baptism}
            <span class="quality">(getauft: {person.religion_baptism})</span>
          {/if}
        </span>
      {/if}
    </p>
  </section>

  <section class="card">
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
  </section>

  <section class="card">
    <h3>Ereignisse</h3>
    <ul>
      {#each sortedEvents as event}
        {@const icon = eventIcon(event.type)}
        {@const dateNote = event.notes?.find((/** @type {string} */ n) => n === "geschätzt" || n === "errechnet")}
        {@const otherNotes = event.notes?.filter((/** @type {string} */ n) => n !== "geschätzt" && n !== "errechnet") ?? []}
        <li>
          <strong>
            {#if icon}<Icon name={icon} />{/if}
            {label(EVENT_TYPE_LABELS, event.type)}
          </strong>
          {#if event.type === "OCCU" && event.value}– {event.value}{/if}
          {#if event.date}
            – {formatDate(event)}
            {#if dateNote}<span class="quality">({dateNote})</span>{/if}
          {/if}
          {#if event.place_id}– Ort: <Icon name="place" /> {placeName(event.place_id)}{/if}
          {#if event.address}– {event.address}{/if}
          {#if event.age}– {formatAge(event.age)}{/if}
          {#if event.causes?.length > 0}– Ursache: {event.causes.join(", ")}{/if}
          {#if otherNotes.length > 0}
            <div class="event-notes">
              {#each otherNotes as note}
                <p>{note}</p>
              {/each}
            </div>
          {/if}
          {#if event.citations?.length > 0}
            <ul>
              {#each event.citations as c}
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

  {#if childInFamilies.length > 0 || families.length > 0}
    <section class="card">
      <h3>Familie</h3>

      {#if childInFamilies.length > 0}
        <h4>Eltern</h4>
        {#each childInFamilies as fam}
          <div class="family-block">
            <ul>
              {#each fam.partner_uids as pUid, i}
                <li>
                  <a class={sexClass(pUid)} href={`/person/${pUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${pUid}`); }}>
                    {fam.partner_names[i] ?? pUid}
                  </a>
                  <span class="years">{lifespanOf(pUid)}</span>
                </li>
              {/each}
            </ul>
            <a class="family-link" href={`/family/${fam.id}`} onclick={(e) => { e.preventDefault(); navigate(`/family/${fam.id}`); }}>
              Familie ansehen →
            </a>
          </div>
        {/each}
      {/if}

      {#if families.length > 0}
        <h4>Ehen</h4>
        {#each sortedFamilies as fam, idx}
          <div class="family-block">
            <p>
              {#if sortedFamilies.length > 1}<strong>{roman(idx + 1)}.</strong>{/if}
              {#each fam.partner_uids as pUid, i}
                {#if pUid !== person.uid}
                  <a class={sexClass(pUid)} href={`/person/${pUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${pUid}`); }}>
                    {fam.partner_names[i] ?? pUid}
                  </a>
                  <span class="years">{lifespanOf(pUid)}</span>
                {/if}
              {/each}
            </p>
            {#if fam.child_uids.length > 0}
              <p>Kinder:</p>
              <ul>
                {#each fam.child_uids as cUid, i}
                  <li>
                    <a class={sexClass(cUid)} href={`/person/${cUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${cUid}`); }}>
                      {fam.child_names[i] ?? cUid}
                    </a>
                    <span class="years">{lifespanOf(cUid)}</span>
                  </li>
                {/each}
              </ul>
            {/if}
            <a class="family-link" href={`/family/${fam.id}`} onclick={(e) => { e.preventDefault(); navigate(`/family/${fam.id}`); }}>
              Familie ansehen →
            </a>
          </div>
        {/each}
      {/if}
    </section>
  {/if}

  {#if person.godparent_uids?.length > 0 || person.godchildren_uids?.length > 0 || person.godparent_freetext?.length > 0 || person.witness_uids?.length > 0 || person.witness_of?.length > 0}
    <section class="card">
      <h3>Paten & Trauzeugen</h3>
      {#if person.godparent_uids?.length > 0}
        <h4>Paten</h4>
        <ul>
          {#each person.godparent_uids as gUid, i}
            <li>
              <a class={sexClass(gUid)} href={`/person/${gUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${gUid}`); }}>
                {person.godparent_names[i] ?? gUid}
              </a>
              <span class="years">{lifespanOf(gUid)}</span>
            </li>
          {/each}
        </ul>
      {/if}
      {#if person.godchildren_uids?.length > 0}
        <h4>Patenkinder</h4>
        <ul>
          {#each person.godchildren_uids as gUid, i}
            <li>
              <a class={sexClass(gUid)} href={`/person/${gUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${gUid}`); }}>
                {person.godchildren_names[i] ?? gUid}
              </a>
              <span class="years">{lifespanOf(gUid)}</span>
            </li>
          {/each}
        </ul>
      {/if}
      {#if person.godparent_freetext?.length > 0}
        <h4>Paten (Freitext)</h4>
        <ul>
          {#each person.godparent_freetext as text}
            <li>{text}</li>
          {/each}
        </ul>
      {/if}
      {#if person.witness_uids?.length > 0}
        <h4>Trauzeugen (bei meinen Ehen)</h4>
        <ul>
          {#each person.witness_uids as wUid, i}
            <li>
              <a class={sexClass(wUid)} href={`/person/${wUid}`} onclick={(e) => { e.preventDefault(); navigate(`/person/${wUid}`); }}>
                {person.witness_names[i] ?? wUid}
              </a>
              <span class="years">{lifespanOf(wUid)}</span>
            </li>
          {/each}
        </ul>
      {/if}
      {#if person.witness_of?.length > 0}
        <h4>Trauzeuge bei</h4>
        <ul>
          {#each person.witness_of as familyId}
            <li>
              <a href={`/family/${familyId}`} onclick={(e) => { e.preventDefault(); navigate(`/family/${familyId}`); }}>
                Familie {familyId}
              </a>
            </li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}

  {#if person.citations?.length > 0 || person.source_freetext?.length > 0}
    <section class="card">
      <h3><Icon name="source" /> Quellen</h3>
      {#if person.citations?.length > 0}
        <ul>
          {#each person.citations as c}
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
      {#if person.source_freetext?.length > 0}
        <h4>Quellen (Freitext)</h4>
        <ul>
          {#each person.source_freetext as text}
            <li>{text}</li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}

  {#if person.notes?.length > 0}
    <section class="card">
      <h3>Notizen</h3>
      <ul>
        {#each person.notes as note}
          <li>{note}</li>
        {/each}
      </ul>
    </section>
  {/if}
{/if}