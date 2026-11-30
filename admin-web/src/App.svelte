<script>
  import Import from "./views/Import.svelte";
  import Privacy from "./views/Privacy.svelte";
  import Export from "./views/Export.svelte";
  import Releases from "./views/Releases.svelte";
  import System from "./views/System.svelte";

  /** @type {string} */
  let tab = $state("import");
</script>

<header>
  <h1>OFB Admin</h1>
  <nav>
    <button class:active={tab === "import"} onclick={() => (tab = "import")}>Import</button>
    <button class:active={tab === "datenschutz"} onclick={() => (tab = "datenschutz")}>Datenschutz</button>
    <button class:active={tab === "export"} onclick={() => (tab = "export")}>Export</button>
    <button class:active={tab === "releases"} onclick={() => (tab = "releases")}>Releases</button>
    <button class:active={tab === "system"} onclick={() => (tab = "system")}>System</button>
  </nav>
</header>

<main>
  {#if tab === "import"}
    <Import />
  {:else if tab === "datenschutz"}
    <Privacy />
  {:else if tab === "export"}
    <Export />
  {:else if tab === "releases"}
    <Releases />
  {:else if tab === "system"}
    <System />
  {/if}
</main>