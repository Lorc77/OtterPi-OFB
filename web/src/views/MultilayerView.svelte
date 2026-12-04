<script>
  import * as d3 from "d3";
  import { navigate } from "../lib/router.js";

  /** @type {{ graph: any, uid: string, depth: number, showPartners: boolean, showSiblings: boolean, showParents: boolean, showPaten: boolean, showWitnesses: boolean, damping: number, alphaDecay: number, charge: number, linkDistance: number, collideRadius: number, clusterBy: string, clusterStrength: number, clusterRadius: number, resetPins: number }} */
  let { graph, uid, depth, showPartners, showSiblings, showParents, showPaten, showWitnesses, damping, alphaDecay, charge, linkDistance, collideRadius, clusterBy, clusterStrength, clusterRadius, resetPins } = $props();

  let networkData = $derived.by(() => {
    if (!graph) return null;
    const persons = new Map(graph.persons.map((/** @type {any} */ p) => [p.uid, p]));
    const root = persons.get(uid);
    if (!root) return null;

    const personById = new Map(graph.persons.map((/** @type {any} */ p) => [p.id, p]));
    const familyById = new Map(graph.families.map((/** @type {any} */ f) => [f.id, f]));

    /** @type {Map<string, { personId: string, type: string, source: string, target: string }[]>} */
    const adjacency = new Map();

    /**
     * @param {string} a
     * @param {string} b
     * @param {string} type
     * @param {string} canonicalSource
     * @param {string} canonicalTarget
     */
    function addEdge(a, b, type, canonicalSource, canonicalTarget) {
      let listA = adjacency.get(a);
      if (!listA) {
        listA = [];
        adjacency.set(a, listA);
      }
      listA.push({ personId: b, type, source: canonicalSource, target: canonicalTarget });

      let listB = adjacency.get(b);
      if (!listB) {
        listB = [];
        adjacency.set(b, listB);
      }
      listB.push({ personId: a, type, source: canonicalSource, target: canonicalTarget });
    }

    for (const fam of graph.families) {
      const partners = fam.partner_ids;
      const children = fam.child_ids;

      if (showPartners) {
        for (let i = 0; i < partners.length; i++) {
          for (let j = i + 1; j < partners.length; j++) {
            addEdge(partners[i], partners[j], "partner", partners[i], partners[j]);
          }
        }
      }

      if (showParents) {
        for (const p of partners) {
          for (const c of children) {
            addEdge(p, c, "parent", p, c);
          }
        }
      }

      if (showSiblings) {
        for (let i = 0; i < children.length; i++) {
          for (let j = i + 1; j < children.length; j++) {
            addEdge(children[i], children[j], "sibling", children[i], children[j]);
          }
        }
      }
    }

    for (const rel of graph.relations) {
      if (rel.type === "godparent" && showPaten) {
        addEdge(
          rel.related_person_id,
          rel.person_id,
          "godparent",
          rel.related_person_id,
          rel.person_id
        );
      } else if (rel.type === "witness" && showWitnesses) {
        const family = familyById.get(rel.family_id);
        if (family) {
          for (const partnerId of family.partner_ids) {
            addEdge(rel.related_person_id, partnerId, "witness", rel.related_person_id, partnerId);
          }
        }
      }
    }

    /** @type {any[]} */
    const nodes = [];
    /** @type {any[]} */
    const links = [];
    const seen = new Set();
    const visited = new Set();
    const linkSeen = new Set();

    /**
     * @param {any} person
     * @param {string} role
     */
    function addNode(person, role) {
      if (!person || seen.has(person.uid)) return;
      seen.add(person.uid);
      nodes.push({
        id: person.id,
        uid: person.uid,
        name: person.name,
        sex: person.sex,
        birth_year: person.birth?.year ?? null,
        death_year: person.death?.year ?? null,
        birth_place_id: person.birth?.place_id ?? null,
        death_place_id: person.death?.place_id ?? null,
        role,
      });
    }

    addNode(root, "root");

    let frontier = [root.id];
    visited.add(root.id);

    for (let hop = 0; hop < depth; hop++) {
      const nextFrontier = [];
      for (const personId of frontier) {
        const edges = adjacency.get(personId) ?? [];
        for (const edge of edges) {
          const neighbor = personById.get(edge.personId);
          if (!neighbor) continue;
          addNode(neighbor, "related");
          const key = [edge.source, edge.target].sort().join("|");
          if (!linkSeen.has(key)) {
            linkSeen.add(key);
            links.push({ source: edge.source, target: edge.target, type: edge.type });
          }
          if (!visited.has(edge.personId)) {
            visited.add(edge.personId);
            nextFrontier.push(edge.personId);
          }
        }
      }
      frontier = nextFrontier;
    }

    const uidById = new Map(graph.persons.map((/** @type {any} */ p) => [p.id, p.uid]));
    const uidLinks = links.map((/** @type {any} */ l) => ({
      source: uidById.get(l.source),
      target: uidById.get(l.target),
      type: l.type,
    }));

    return { nodes, links: uidLinks };
  });

  $effect(() => {
    if (!networkData) return;
    void resetPins;
    const svg = d3.select("#kinship-svg");
    svg.selectAll("*").remove();

    const containerWidth = /** @type {any} */ (svg.node()).parentElement.clientWidth;
    const containerHeight = /** @type {any} */ (svg.node()).parentElement.clientHeight;
    const width = containerWidth;
    const height = containerHeight;
    svg.attr("viewBox", `0 0 ${width} ${height}`);

    const nodes = networkData.nodes.map((/** @type {any} */ n) => ({ ...n }));
    const links = networkData.links.map((/** @type {any} */ l) => ({ ...l }));

    const scale = Math.min(width, height) / 800;

    const linkForce = /** @type {any} */ (
      d3.forceLink(links).id((/** @type {any} */ d) => d.uid)
    );
    linkForce.distance(linkDistance * scale);

    const simulation = d3
      .forceSimulation(nodes)
      .force("link", linkForce)
      .force("charge", d3.forceManyBody().strength(charge * scale))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collide", d3.forceCollide().radius(collideRadius))
      .velocityDecay(damping)
      .alphaDecay(alphaDecay);

    if (clusterBy !== "none") {
      const childFamily = new Map();
      const partnerFamily = new Map();
      for (const fam of graph.families) {
        for (const c of fam.child_ids) {
          if (!childFamily.has(c)) childFamily.set(c, fam.id);
        }
        for (const p of fam.partner_ids) {
          if (!partnerFamily.has(p)) partnerFamily.set(p, fam.id);
        }
      }

      /**
       * @param {any} node
       * @returns {string}
       */
      function clusterKey(node) {
        if (clusterBy === "sex") return node.sex ?? "?";
        if (clusterBy === "surname") return (node.name ?? "").split(" ").pop() ?? "?";
        if (clusterBy === "decade")
          return node.birth_year ? String(Math.floor(node.birth_year / 10) * 10) : "?";
        if (clusterBy === "family-birth") return childFamily.get(node.id) ?? "?";
        if (clusterBy === "family-marriage") return partnerFamily.get(node.id) ?? "?";
        if (clusterBy === "birth-place") return node.birth_place_id ?? "?";
        if (clusterBy === "death-place") return node.death_place_id ?? "?";
        return "?";
      }

      const keys = new Set();
      for (const n of nodes) keys.add(clusterKey(n));
      const keyList = [...keys];
      const centers = new Map();
      const radius = Math.min(width, height) * clusterRadius;
      keyList.forEach((key, i) => {
        const angle = (i / keyList.length) * 2 * Math.PI;
        centers.set(key, {
          x: width / 2 + Math.cos(angle) * radius,
          y: height / 2 + Math.sin(angle) * radius,
        });
      });

      simulation
        .force(
          "x",
          d3
            .forceX((/** @type {any} */ d) => centers.get(clusterKey(d))?.x ?? width / 2)
            .strength(clusterStrength)
        )
        .force(
          "y",
          d3
            .forceY((/** @type {any} */ d) => centers.get(clusterKey(d))?.y ?? height / 2)
            .strength(clusterStrength)
        );
    }

    const defs = svg.append("defs");
    /**
     * @param {string} id
     * @param {string} color
     */
    function addMarker(id, color) {
      defs
        .append("marker")
        .attr("id", id)
        .attr("viewBox", "0 -4 12 8")
        .attr("refX", 12)
        .attr("refY", 0)
        .attr("markerWidth", 6)
        .attr("markerHeight", 4)
        .attr("orient", "auto")
        .append("path")
        .attr("d", "M0,-4L12,0L0,4")
        .attr("fill", color);
    }
    addMarker("arrow-parent", "#4a4a4a");
    addMarker("arrow-godparent", "#d97706");
    addMarker("arrow-witness", "#7b1fa2");

    const rootG = svg.append("g");

    const link = rootG
      .append("g")
      .selectAll("line")
      .data(links)
      .join("line")
      .attr("stroke", (/** @type {any} */ d) => {
        if (d.type === "partner") return "#8b5a2b";
        if (d.type === "sibling") return "#999";
        if (d.type === "godparent") return "#d97706";
        if (d.type === "witness") return "#7b1fa2";
        return "#4a4a4a";
      })
      .attr("stroke-width", 1.5)
      .attr("stroke-dasharray", (/** @type {any} */ d) => {
        if (d.type === "partner") return "6 4";
        if (d.type === "sibling") return "2 4";
        if (d.type === "witness") return "4 4";
        return null;
      })
      .attr("marker-end", (/** @type {any} */ d) => {
        if (d.type === "parent") return "url(#arrow-parent)";
        if (d.type === "godparent") return "url(#arrow-godparent)";
        if (d.type === "witness") return "url(#arrow-witness)";
        return null;
      });

    const node = rootG
      .append("g")
      .selectAll("g")
      .data(nodes)
      .join("g")
      .style("cursor", "pointer")
      .on("click", (/** @type {any} */ event, /** @type {any} */ d) => {
        navigate(`/explore/${d.uid}`);
      })
      .call(
        /** @type {any} */ (
          d3
            .drag()
            .on("start", (/** @type {any} */ event, /** @type {any} */ d) => {
              if (!event.active) simulation.alphaTarget(0.3).restart();
              d.fx = d.x;
              d.fy = d.y;
            })
            .on("drag", (/** @type {any} */ event, /** @type {any} */ d) => {
              d.fx = event.x;
              d.fy = event.y;
            })
            .on("end", (/** @type {any} */ event, /** @type {any} */ d) => {
              if (!event.active) simulation.alphaTarget(0);
              // Knoten bleibt gepinnt (d.fx/d.fy bleiben gesetzt)
            })
        )
      );

    node
      .append("circle")
      .attr("r", (/** @type {any} */ d) => (d.role === "root" ? 28 : 22))
      .attr("fill", (/** @type {any} */ d) => (d.role === "root" ? "#f0e6d8" : "#fff"))
      .attr("stroke", (/** @type {any} */ d) =>
        d.sex === "M" ? "#4a90d9" : d.sex === "F" ? "#d97a9e" : "#999"
      )
      .attr("stroke-width", 2);

    const icon = node
      .append("g")
      .attr("transform", (/** @type {any} */ d) =>
        d.role === "root" ? "scale(0.9) translate(-12,-12)" : "scale(0.6) translate(-12,-12)"
      )
      .attr("fill", "none")
      .attr("stroke", "#999")
      .attr("stroke-width", 2)
      .attr("stroke-linecap", "round")
      .attr("stroke-linejoin", "round");
    icon.append("path").attr("d", "M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2");
    icon.append("circle").attr("cx", 12).attr("cy", 7).attr("r", 4);

    node
      .append("text")
      .attr("y", (/** @type {any} */ d) => (d.role === "root" ? 28 : 22) + 14)
      .attr("text-anchor", "middle")
      .text((/** @type {any} */ d) => d.name)
      .style("font-size", "11px")
      .style("font-weight", "bold")
      .style("fill", "#2c2c2c");

    node
      .append("text")
      .attr("y", (/** @type {any} */ d) => (d.role === "root" ? 28 : 22) + 26)
      .attr("text-anchor", "middle")
      .text((/** @type {any} */ d) => {
        const b = d.birth_year;
        const de = d.death_year;
        if (!b && !de) return "";
        return `${b ?? "?"}–${de ?? "?"}`;
      })
      .style("font-size", "9px")
      .style("fill", "#666");

    /**
     * @param {any} d
     * @param {string} end
     */
    function shorten(d, end) {
      const dx = d.target.x - d.source.x;
      const dy = d.target.y - d.source.y;
      const dist = Math.sqrt(dx * dx + dy * dy) || 1;
      const node = end === "source" ? d.source : d.target;
      const r = node.role === "root" ? 28 : 22;
      const sign = end === "source" ? 1 : -1;
      return {
        x: node.x + sign * (dx / dist) * r,
        y: node.y + sign * (dy / dist) * r,
      };
    }

    simulation.on("tick", () => {
      link
        .attr("x1", (/** @type {any} */ d) => shorten(d, "source").x)
        .attr("y1", (/** @type {any} */ d) => shorten(d, "source").y)
        .attr("x2", (/** @type {any} */ d) => shorten(d, "target").x)
        .attr("y2", (/** @type {any} */ d) => shorten(d, "target").y);
      node.attr("transform", (/** @type {any} */ d) => `translate(${d.x},${d.y})`);
    });

    const zoom = d3.zoom().on("zoom", (/** @type {any} */ event) => {
      rootG.attr("transform", event.transform);
    });
    svg.call(/** @type {any} */ (zoom));

    return () => {
      simulation.stop();
    };
  });
</script>

{#if networkData && networkData.nodes.length <= 1}
  <p class="muted">Keine Verwandtschaft für diese Person vorhanden.</p>
{/if}

<div class="tree-container">
  <svg id="kinship-svg"></svg>
</div>