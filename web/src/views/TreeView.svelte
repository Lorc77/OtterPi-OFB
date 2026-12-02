<script>
  import * as d3 from "d3";
  import { navigate } from "../lib/router.js";

  /** @type {{ graph: any, uid: string, maxDepth: number }} */
  let { graph, uid, maxDepth } = $props();

  let treeData = $derived.by(() => {
    if (!graph) return null;
    const persons = new Map(graph.persons.map((/** @type {any} */ p) => [p.uid, p]));
    const root = persons.get(uid);
    if (!root) return null;

    const personById = new Map(graph.persons.map((/** @type {any} */ p) => [p.id, p]));
    const familiesByPartner = new Map();
    for (const fam of graph.families) {
      for (const pid of fam.partner_ids) {
        if (!familiesByPartner.has(pid)) familiesByPartner.set(pid, []);
        familiesByPartner.get(pid).push(fam);
      }
    }

    /**
     * @param {any} person
     * @param {number} depth
     * @returns {any}
     */
    function buildNode(person, depth) {
      if (depth >= maxDepth) {
        return {
          uid: person.uid,
          name: person.name,
          sex: person.sex,
          birth_year: person.birth?.year ?? null,
          death_year: person.death?.year ?? null,
          children: [],
        };
      }
      const children = [];
      const fams = familiesByPartner.get(person.id) ?? [];
      for (const fam of fams) {
        for (const childId of fam.child_ids) {
          const child = personById.get(childId);
          if (child) {
            children.push(buildNode(child, depth + 1));
          }
        }
      }
      return {
        uid: person.uid,
        name: person.name,
        sex: person.sex,
        birth_year: person.birth?.year ?? null,
        death_year: person.death?.year ?? null,
        children,
      };
    }

    return buildNode(root, 0);
  });

  let ancestorData = $derived.by(() => {
    if (!graph) return null;
    const persons = new Map(graph.persons.map((/** @type {any} */ p) => [p.uid, p]));
    const root = persons.get(uid);
    if (!root) return null;

    const personById = new Map(graph.persons.map((/** @type {any} */ p) => [p.id, p]));
    const familiesByChild = new Map();
    for (const fam of graph.families) {
      for (const cid of fam.child_ids) {
        if (!familiesByChild.has(cid)) familiesByChild.set(cid, []);
        familiesByChild.get(cid).push(fam);
      }
    }

    /**
     * @param {any} person
     * @param {number} depth
     * @returns {any}
     */
    function buildNode(person, depth) {
      if (depth >= maxDepth) {
        return {
          uid: person.uid,
          name: person.name,
          sex: person.sex,
          birth_year: person.birth?.year ?? null,
          death_year: person.death?.year ?? null,
          children: [],
        };
      }
      const parents = [];
      const fams = familiesByChild.get(person.id) ?? [];
      for (const fam of fams) {
        for (const pid of fam.partner_ids) {
          const parent = personById.get(pid);
          if (parent) {
            parents.push(buildNode(parent, depth + 1));
          }
        }
      }
      return {
        uid: person.uid,
        name: person.name,
        sex: person.sex,
        birth_year: person.birth?.year ?? null,
        death_year: person.death?.year ?? null,
        children: parents,
      };
    }

    return buildNode(root, 0);
  });

  $effect(() => {
    if (!treeData) return;
    const svg = d3.select("#tree-svg");
    /** @type {any} */ (svg).transition().duration(200).style("opacity", 0).on("end", () => {
      svg.selectAll("*").remove();

      const containerWidth = /** @type {any} */ (svg.node()).parentElement.clientWidth;
      const containerHeight = /** @type {any} */ (svg.node()).parentElement.clientHeight;
      const width = containerWidth;
      const height = containerHeight;
      const pad = 60;
      svg.attr("viewBox", `${-pad} ${-pad} ${width + 2 * pad} ${height + 2 * pad}`);

      const boxWidth = 140;
      const boxHeight = 40;

      const root = d3.hierarchy(treeData);
      const treeLayout = /** @type {any} */ (d3.tree().size([width - 100, height / 2 - 50]));
      treeLayout(root);

      if (root.descendants().length > 10) {
        root.descendants().forEach((/** @type {any} */ d) => {
          d.origX = d.x;
          d.origY = d.y;
        });
        root.fx = root.x;
        root.fy = root.y;
        const descSim = d3.forceSimulation(root.descendants())
          .force("collide", d3.forceCollide().radius(boxWidth / 2 + 5).strength(1))
          .force("x", d3.forceX((/** @type {any} */ d) => d.origX).strength(0.3))
          .force("y", d3.forceY((/** @type {any} */ d) => d.origY).strength(0.3))
          .stop();
        for (let i = 0; i < 200; i++) descSim.tick();
      }

      const tx = 50;
      const ty = height / 2;
      const rootG = svg.append("g");
      const g = rootG.append("g").attr("transform", `translate(${tx}, ${ty})`);

      const linkGen = /** @type {any} */ (d3.linkVertical());
      const linkPath = linkGen.x((/** @type {any} */ d) => d.x).y((/** @type {any} */ d) => d.y);

      g.selectAll("path")
        .data(root.links())
        .join("path")
        .attr("fill", "none")
        .attr("stroke", "#8b5a2b")
        .attr("d", linkPath);

      const node = g.selectAll("g.node")
        .data(root.descendants())
        .join("g")
        .attr("class", "node")
        .attr("transform", (/** @type {any} */ d) => `translate(${d.x},${d.y})`)
        .style("cursor", "pointer")
        .on("click", (/** @type {any} */ event, /** @type {any} */ d) => {
          navigate(`/explore/${d.data.uid}`);
        });

      node.append("rect")
        .attr("x", -boxWidth / 2)
        .attr("y", -boxHeight / 2)
        .attr("width", boxWidth)
        .attr("height", boxHeight)
        .attr("rx", 6)
        .attr("fill", (/** @type {any} */ d) => d.depth === 0 ? "#f0e6d8" : "#fff")
        .attr("stroke", (/** @type {any} */ d) => d.data.sex === "M" ? "#4a90d9" : d.data.sex === "F" ? "#d97a9e" : "#999")
        .attr("stroke-width", 2);

      node.append("text")
        .attr("dy", "-0.1em")
        .attr("text-anchor", "middle")
        .text((/** @type {any} */ d) => d.data.name)
        .style("font-size", "12px")
        .style("font-weight", "bold")
        .style("fill", "#2c2c2c");

      node.append("text")
        .attr("dy", "1.1em")
        .attr("text-anchor", "middle")
        .text((/** @type {any} */ d) => {
          const b = d.data.birth_year;
          const de = d.data.death_year;
          if (!b && !de) return "";
          return `${b ?? "?"}–${de ?? "?"}`;
        })
        .style("font-size", "10px")
        .style("fill", "#666");

      const ancRoot = d3.hierarchy(ancestorData);
      const ancLayout = /** @type {any} */ (d3.tree().size([width - 100, height / 2 - 50]));
      ancLayout(ancRoot);

      if (ancRoot.descendants().length > 10) {
        ancRoot.descendants().forEach((/** @type {any} */ d) => {
          d.origX = d.x;
          d.origY = d.y;
        });
        ancRoot.fx = ancRoot.x;
        ancRoot.fy = ancRoot.y;
        const ancSim = d3.forceSimulation(ancRoot.descendants())
          .force("collide", d3.forceCollide().radius(boxWidth / 2 + 5).strength(1))
          .force("x", d3.forceX((/** @type {any} */ d) => d.origX).strength(0.3))
          .force("y", d3.forceY((/** @type {any} */ d) => d.origY).strength(0.3))
          .stop();
        for (let i = 0; i < 200; i++) ancSim.tick();
      }

      const ancTx = tx + (/** @type {any} */ (root).x - /** @type {any} */ (ancRoot).x);
      const ancG = rootG.append("g").attr("transform", `translate(${ancTx}, ${ty})`);

      const ancLinkGen = /** @type {any} */ (d3.linkVertical());
      const ancLinkPath = ancLinkGen.x((/** @type {any} */ d) => d.x).y((/** @type {any} */ d) => -d.y);

      ancG.selectAll("path")
        .data(ancRoot.links())
        .join("path")
        .attr("fill", "none")
        .attr("stroke", "#8b5a2b")
        .attr("d", ancLinkPath);

      const ancNode = ancG.selectAll("g.node")
        .data(ancRoot.descendants().filter((/** @type {any} */ d) => d.depth > 0))
        .join("g")
        .attr("class", "node")
        .attr("transform", (/** @type {any} */ d) => `translate(${d.x},${-d.y})`)
        .style("cursor", "pointer")
        .on("click", (/** @type {any} */ event, /** @type {any} */ d) => {
          navigate(`/explore/${d.data.uid}`);
        });

      ancNode.append("rect")
        .attr("x", -boxWidth / 2)
        .attr("y", -boxHeight / 2)
        .attr("width", boxWidth)
        .attr("height", boxHeight)
        .attr("rx", 6)
        .attr("fill", "#fff")
        .attr("stroke", (/** @type {any} */ d) => d.data.sex === "M" ? "#4a90d9" : d.data.sex === "F" ? "#d97a9e" : "#999")
        .attr("stroke-width", 2);

      ancNode.append("text")
        .attr("dy", "-0.1em")
        .attr("text-anchor", "middle")
        .text((/** @type {any} */ d) => d.data.name)
        .style("font-size", "12px")
        .style("font-weight", "bold")
        .style("fill", "#2c2c2c");

      ancNode.append("text")
        .attr("dy", "1.1em")
        .attr("text-anchor", "middle")
        .text((/** @type {any} */ d) => {
          const b = d.data.birth_year;
          const de = d.data.death_year;
          if (!b && !de) return "";
          return `${b ?? "?"}–${de ?? "?"}`;
        })
        .style("font-size", "10px")
        .style("fill", "#666");

      g.raise();

      const zoom = d3.zoom().on("zoom", (/** @type {any} */ event) => {
        rootG.attr("transform", event.transform);
      });
      svg.call(/** @type {any} */ (zoom));

      /** @type {any} */ (svg).transition().duration(200).style("opacity", 1);
    });
  });
</script>

<div class="tree-container">
  <svg id="tree-svg"></svg>
</div>