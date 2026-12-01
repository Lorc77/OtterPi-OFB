<script>
  import { onMount } from "svelte";
  import { route, navigate } from "./lib/router.js";
  import { loadMeta, loadGraph } from "./lib/data.js";
  import { sexes } from "./lib/sexes.js";
  import Home from "./views/Home.svelte";
  import Person from "./views/Person.svelte";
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
    loadGraph()
      .then((g) => {
        /** @type {Record<string, string>} */
        const map = {};
        for (const p of g.persons) {
          map[p.uid] = p.sex;
        }
        sexes.set(map);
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
      href="/sources"
      onclick={(e) => {
        e.preventDefault();
        navigate("/sources");
      }}
    >
      Quellen
    </a>
    <a
      href="/places"
      onclick={(e) => {
        e.preventDefault();
        navigate("/places");
      }}
    >
      Orte
    </a>
  </nav>
  {#if $route.name !== "home"}
    <form onsubmit={submitSearch}>
      <input type="search" bind:value={searchQuery} placeholder="Name suchen …" />
    </form>
  {/if}
</header>

<main>
  {#if $route.name === "home"}
    <Home />
  {:else if $route.name === "sources"}
    <Sources />
  {:else if $route.name === "places"}
    <Places />
  {:else if $route.name === "person" && $route.uid}
    <Person uid={$route.uid} />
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