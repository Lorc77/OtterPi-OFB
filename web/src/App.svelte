<script>
  import { route, navigate } from "./lib/router.js";
  import Home from "./views/Home.svelte";
  import Person from "./views/Person.svelte";
  import Family from "./views/Family.svelte";
  import NotFound from "./views/NotFound.svelte";

  /** @type {string} */
  let searchQuery = $state("");

  /**
   * @param {SubmitEvent} e
   */
  function submitSearch(e) {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/?q=${encodeURIComponent(searchQuery.trim())}`);
    }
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
  {#if $route.name !== "home"}
    <form onsubmit={submitSearch}>
      <input type="search" bind:value={searchQuery} placeholder="Name suchen …" />
    </form>
  {/if}
</header>

<main>
  {#if $route.name === "home"}
    <Home />
  {:else if $route.name === "person" && $route.uid}
    <Person uid={$route.uid} />
  {:else if $route.name === "family" && $route.id}
    <Family id={$route.id} />
  {:else}
    <NotFound />
  {/if}
</main>

<footer>
  <p>Datenstand: …</p>
</footer>