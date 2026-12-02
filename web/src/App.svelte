<script>
  import { onMount } from "svelte";
  import { route, navigate } from "./lib/router.js";
  import { loadMeta, loadIndex } from "./lib/data.js";
  import { persons } from "./lib/persons.js";
  import Home from "./views/Home.svelte";
  import Person from "./views/Person.svelte";
  import Explore from "./views/Explore.svelte";
  import Family from "./views/Family.svelte";
  import Sources from "./views/Sources.svelte";
  import Places from "./views/Places.svelte";
  import Surname from "./views/Surname.svelte";
  import Names from "./views/Names.svelte";
  import NotFound from "./views/NotFound.svelte";

  /** @type {string} */
  let searchQuery = $state("");
  /** @type {any} */
  let meta = $state(null);

  onMount(() => {
    loadMeta()
      .then((m) => {
        meta = m;
      })
      .catch(() => {});
    loadIndex()
      .then((idx) => {
        /** @type {Record<string, { sex: string, birth_year: number | null, death_year: number | null }>} */
        const map = {};
        const fields = idx.fields;
        const uidIdx = fields.indexOf("uid");
        const birthIdx = fields.indexOf("birth_year");
        const deathIdx = fields.indexOf("death_year");
        const sexIdx = fields.indexOf("sex");
        for (const p of idx.persons) {
          map[p[uidIdx]] = {
            sex: p[sexIdx],
            birth_year: p[birthIdx],
            death_year: p[deathIdx],
          };
        }
        persons.set(map);
      })
      .catch(() => {});
  });

  /**
   * @param {SubmitEvent} e
   */
  function submitSearch(e) {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  }

  /**
   * @param {string} iso
   * @returns {string}
   */
  function formatIsoDate(iso) {
    if (!iso) return "";
    const [y, m, d] = iso.split("-");
    return `${d}.${m}.${y}`;
  }
</script>

<header>
  <h1>
    <a
      href="/"
      onclick={(e) => {
        e.preventDefault();
        navigate("/");
      }}
    >
      Ortsfamilienbuch
    </a>
  </h1>
  <nav>
    <a
      href="/places"
      onclick={(e) => {
        e.preventDefault();
        navigate("/places");
      }}
    >
      Orte
    </a>
    <a
      href="/sources"
      onclick={(e) => {
        e.preventDefault();
        navigate("/sources");
      }}
    >
      Quellen
    </a>
  </nav>
  {#if $route.name !== "home"}
    <form onsubmit={submitSearch}>
      <input type="search" bind:value={searchQuery} placeholder="Name suchen …" />
    </form>
  {/if}
</header>

<main class:wide={$route.name === "explore"}>
  {#if $route.name === "home"}
    <Home />
  {:else if $route.name === "sources"}
    <Sources />
  {:else if $route.name === "places"}
    <Places />
  {:else if $route.name === "person" && $route.uid}
    <Person uid={$route.uid} />
  {:else if $route.name === "explore" && $route.uid}
    <Explore uid={$route.uid} />
  {:else if $route.name === "family" && $route.id}
    <Family id={$route.id} />
  {:else if $route.name === "surname" && $route.surname}
    <Surname surname={$route.surname} />
  {:else if $route.name === "names" && $route.letter}
    <Names letter={$route.letter} />
  {:else}
    <NotFound />
  {/if}
</main>

<footer>
  {#if meta}
    <p>
      Datenstand ({formatIsoDate(meta.import_date)}):
      {meta.year_min}–{meta.year_max} ·
      {meta.person_count} Personen ·
      {meta.family_count} Familien
    </p>
  {:else}
    <p>Datenstand: …</p>
  {/if}
</footer>