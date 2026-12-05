<script>
  import * as d3 from "d3";
  import { onMount } from "svelte";
  import { loadPerson, loadPlaces } from "../lib/data.js";
  import { navigate } from "../lib/router.js";
  import Icon from "../lib/Icon.svelte";
  import { SEX_LABELS, NAME_TYPE_LABELS, label, formatDate } from "../lib/labels.js";

  /** @type {{ graph: any, uid: string, depth: number, showPartners: boolean, showSiblings: boolean, showParents: boolean, showPaten: boolean, showWitnesses: boolean, damping: number, alphaDecay: number, charge: number, linkDistance: number, collideRadius: number, clusterBy: string, clusterStrength: number, clusterRadius: number, resetPins: number, darkFill: boolean, contrast: number, linkWidth: number, onStats?: (stats: any) => void }} */
  let { graph, uid, depth, showPartners, showSiblings, showParents, showPaten, showWitnesses, damping, alphaDecay, charge, linkDistance, collideRadius, clusterBy, clusterStrength, clusterRadius, resetPins, darkFill, contrast, linkWidth, onStats } = $props();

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
     * @param {number} graphDepth
     */
    function addNode(person, role, graphDepth) {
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
        graphDepth,
        role,
      });
    }

    addNode(root, "root", 0);

    let frontier = [root.id];
    visited.add(root.id);

    for (let hop = 0; hop < depth; hop++) {
      const nextFrontier = [];
      for (const personId of frontier) {
        const edges = adjacency.get(personId) ?? [];
        for (const edge of edges) {
          const neighbor = personById.get(edge.personId);
          if (!neighbor) continue;
          addNode(neighbor, "related", hop + 1);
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
   * @param {any} event
   * @returns {boolean}
   */
  function isExactDate(event) {
    return event.date_type === "exact" && !!event.day && !!event.month;
  }

  /**
   * @param {any} person
   * @returns {{ age: number | null, ageApprox: boolean }}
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

    const age = by && dy ? dy - by : null;

    const birthApprox = !birth || !isExactDate(birth);
    const deathApprox = !death || !isExactDate(death);

    return { age, ageApprox: birthApprox || deathApprox };
  }

  /**
   * @param {string} familyId
   * @returns {string}
   */
  function familyLabel(familyId) {
    if (!graph) return familyId;
    const fam = graph.families.find((/** @type {any} */ f) => f.id === familyId);
    if (!fam) return familyId;
    const names = fam.partner_ids
      .map((/** @type {string} */ pid) => {
        const p = graph.persons.find((/** @type {any} */ pp) => pp.id === pid);
        return p?.name ?? pid;
      })
      .filter(Boolean);
    return names.length > 0 ? names.join(" & ") : familyId;
  }

  /** @type {string | null} */
  let selectedUid = $state(null);
  /** @type {any} */
  let personDetails = $state(null);
  /** @type {any} */
  let places = $state(null);

  onMount(() => {
    loadPlaces()
      .then((p) => {
        places = p;
      })
      .catch(() => {});
  });

  $effect(() => {
    const uid = selectedUid;
    if (!uid) {
      personDetails = null;
      return;
    }
    loadPerson(uid)
      .then((p) => {
        personDetails = p;
      })
      .catch(() => {
        personDetails = null;
      });
  });

  let sortedEvents = $derived.by(() => {
    if (!personDetails?.events) return [];
    return [...personDetails.events].sort((/** @type {any} */ a, /** @type {any} */ b) => {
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

  let selectedNode = $derived.by(() => {
    if (!selectedUid || !networkData) return null;
    return networkData.nodes.find((/** @type {any} */ n) => n.uid === selectedUid) ?? null;
  });

  let stats = $derived.by(() => {
    if (!networkData) return null;
    const count = (/** @type {string} */ type) =>
      networkData.links.filter((/** @type {any} */ l) => l.type === type).length;
    return {
      persons: networkData.nodes.length,
      partner: count("partner"),
      parent: count("parent"),
      sibling: count("sibling"),
      godparent: count("godparent"),
      witness: count("witness"),
    };
  });

  $effect(() => {
    if (onStats) onStats(stats);
  });

  $effect(() => {
    if (!networkData) return;
    void resetPins;
    const svg = d3.select("#kinship-svg");
    // Zoom/Pan über den Neuaufbau hinweg erhalten.
    const prevTransform = d3.zoomTransform(/** @type {any} */ (svg.node()));
    svg.selectAll("*").remove();

    const containerWidth = /** @type {any} */ (svg.node()).parentElement.clientWidth;
    const containerHeight = /** @type {any} */ (svg.node()).parentElement.clientHeight;
    const width = containerWidth;
    const height = containerHeight;
    svg.attr("viewBox", `0 0 ${width} ${height}`);

    const nodes = networkData.nodes.map((/** @type {any} */ n) => ({ ...n }));
    const links = networkData.links.map((/** @type {any} */ l) => ({ ...l }));

    const nodeFill = darkFill ? "#4a4a4a" : "#fff";
    const rootFill = "#c9a87c";
    const textColor = "#2c2c2c";
    const yearsColor = "#666";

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
      const childrenCount = new Map();
      const godchildrenCount = new Map();
      const familiesByChild = new Map();
      const familiesByPartner = new Map();
      for (const fam of graph.families) {
        for (const c of fam.child_ids) {
          if (!childFamily.has(c)) childFamily.set(c, fam.id);
          if (!familiesByChild.has(c)) familiesByChild.set(c, []);
          familiesByChild.get(c).push(fam);
        }
        for (const p of fam.partner_ids) {
          if (!partnerFamily.has(p)) partnerFamily.set(p, fam.id);
          childrenCount.set(p, (childrenCount.get(p) ?? 0) + fam.child_ids.length);
          if (!familiesByPartner.has(p)) familiesByPartner.set(p, []);
          familiesByPartner.get(p).push(fam);
        }
      }
      for (const rel of graph.relations) {
        if (rel.type === "godparent") {
          godchildrenCount.set(
            rel.related_person_id,
            (godchildrenCount.get(rel.related_person_id) ?? 0) + 1
          );
        }
      }

      const rootNode = nodes.find((/** @type {any} */ n) => n.role === "root");
      const rootId = rootNode?.id;
      const kinshipDegree = new Map();
      if (rootId) {
        kinshipDegree.set(rootId, 0);
        /** @type {[string, number, string][]} */
        const kQueue = [[rootId, 0, "up"]];
        while (kQueue.length > 0) {
          const entry = kQueue.shift();
          if (!entry) break;
          const [pid, deg, dir] = entry;
          if (dir === "up") {
            const childFams = familiesByChild.get(pid) ?? [];
            for (const fam of childFams) {
              for (const parentId of fam.partner_ids) {
                if (!kinshipDegree.has(parentId)) {
                  kinshipDegree.set(parentId, deg + 1);
                  kQueue.push([parentId, deg + 1, "up"]);
                }
              }
            }
          }
          const partnerFams = familiesByPartner.get(pid) ?? [];
          for (const fam of partnerFams) {
            for (const childId of fam.child_ids) {
              if (!kinshipDegree.has(childId)) {
                kinshipDegree.set(childId, deg + 1);
                kQueue.push([childId, deg + 1, "down"]);
              }
            }
          }
        }
      }
      const generation = new Map();
      if (rootId) {
        generation.set(rootId, 0);
        const queue = [rootId];
        while (queue.length > 0) {
          const pid = queue.shift();
          const gen = generation.get(pid);
          const childFams = familiesByChild.get(pid) ?? [];
          for (const fam of childFams) {
            for (const parentId of fam.partner_ids) {
              if (!generation.has(parentId)) {
                generation.set(parentId, gen - 1);
                queue.push(parentId);
              }
            }
          }
          const partnerFams = familiesByPartner.get(pid) ?? [];
          for (const fam of partnerFams) {
            for (const childId of fam.child_ids) {
              if (!generation.has(childId)) {
                generation.set(childId, gen + 1);
                queue.push(childId);
              }
            }
          }
        }

        let changed = true;
        while (changed) {
          changed = false;

          for (const fam of graph.families) {
            let gen = null;
            for (const p of fam.partner_ids) {
              if (generation.has(p)) {
                gen = generation.get(p);
                break;
              }
            }
            if (gen !== null) {
              for (const p of fam.partner_ids) {
                if (!generation.has(p)) {
                  generation.set(p, gen);
                  changed = true;
                }
              }
            }
          }

          for (const rel of graph.relations) {
            if (rel.type === "godparent") {
              if (generation.has(rel.person_id) && !generation.has(rel.related_person_id)) {
                generation.set(rel.related_person_id, generation.get(rel.person_id));
                changed = true;
              }
            } else if (rel.type === "witness") {
              const fam = graph.families.find((/** @type {any} */ f) => f.id === rel.family_id);
              if (fam) {
                let gen = null;
                for (const p of fam.partner_ids) {
                  if (generation.has(p)) {
                    gen = generation.get(p);
                    break;
                  }
                }
                if (gen !== null && !generation.has(rel.related_person_id)) {
                  generation.set(rel.related_person_id, gen);
                  changed = true;
                }
              }
            }
          }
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
        if (clusterBy === "century")
          return node.birth_year ? String(Math.floor(node.birth_year / 100) * 100) : "?";
        if (clusterBy === "family-birth") return childFamily.get(node.id) ?? "?";
        if (clusterBy === "family-marriage") return partnerFamily.get(node.id) ?? "?";
        if (clusterBy === "birth-place") return node.birth_place_id ?? "?";
        if (clusterBy === "death-place") return node.death_place_id ?? "?";
        if (clusterBy === "generation") return String(generation.get(node.id) ?? "?");
        if (clusterBy === "graph-depth") return String(node.graphDepth ?? "?");
        if (clusterBy === "kinship-degree") return String(kinshipDegree.get(node.id) ?? "?");
        if (clusterBy === "children-count") return String(childrenCount.get(node.id) ?? 0);
        if (clusterBy === "godchildren-count") return String(godchildrenCount.get(node.id) ?? 0);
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

    const rootG = svg.append("g").attr("transform", prevTransform.toString());

    const link = rootG
      .append("g")
      .selectAll("line")
      .data(links)
      .join("line")
      .attr("stroke", (/** @type {any} */ d) => {
        if (d.type === "partner") return "#c0392b";
        if (d.type === "sibling") return "#999";
        if (d.type === "godparent") return "#d97706";
        if (d.type === "witness") return "#7b1fa2";
        return "#4a4a4a";
      })
      .attr("stroke-width", linkWidth)
      .attr("opacity", contrast)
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
        selectedUid = d.uid;
      })
      .on("contextmenu", (/** @type {any} */ event, /** @type {any} */ d) => {
        event.preventDefault();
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
      .attr("fill", (/** @type {any} */ d) => (d.role === "root" ? rootFill : nodeFill))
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
      .attr("stroke", (/** @type {any} */ d) => (d.role === "root" ? "#fff" : "#999"))
      .attr("stroke-width", 2)
      .attr("stroke-linecap", "round")
      .attr("stroke-linejoin", "round");
    icon.append("path").attr("d", "M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2");
    icon.append("circle").attr("cx", 12).attr("cy", 7).attr("r", 4);

    node
      .append("text")
      .attr("y", (/** @type {any} */ d) => (d.role === "root" ? 28 : 22) + 14)
      .attr("text-anchor", "middle")
      .attr("opacity", 0.5 + 0.5 * contrast)
      .text((/** @type {any} */ d) => d.name)
      .style("font-size", "11px")
      .style("font-weight", "bold")
      .style("fill", textColor);

    node
      .append("text")
      .attr("y", (/** @type {any} */ d) => (d.role === "root" ? 28 : 22) + 26)
      .attr("text-anchor", "middle")
      .attr("opacity", 0.5 + 0.5 * contrast)
      .text((/** @type {any} */ d) => {
        const b = d.birth_year;
        const de = d.death_year;
        if (!b && !de) return "";
        return `${b ?? "?"}–${de ?? "?"}`;
      })
      .style("font-size", "9px")
      .style("fill", yearsColor);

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
    svg.call(/** @type {any} */ (zoom)).on("dblclick.zoom", null);

    return () => {
      simulation.stop();
    };
  });
</script>

<div class="multilayer-layout">
  <div class="tree-container">
    <svg id="kinship-svg"></svg>
  </div>
  {#if selectedNode}
    <aside class="node-panel">
      <button class="panel-close" onclick={() => (selectedUid = null)} aria-label="Schließen">×</button>
      <h3 class={selectedNode.sex === "M" ? "sex-m" : selectedNode.sex === "F" ? "sex-f" : ""}>
        {selectedNode.name}
      </h3>
      {#if personDetails}
        {@const life = lifespan(personDetails)}
        {#if life.age != null}
          <p class="muted">({life.ageApprox ? "~" : ""}{life.age} Jahre)</p>
        {/if}
      {/if}
      <p>
        Geschlecht:
        {#if selectedNode.sex === "M"}<Icon name="male" />{/if}
        {#if selectedNode.sex === "F"}<Icon name="female" />{/if}
        {label(SEX_LABELS, selectedNode.sex)}
      </p>
      {#if personDetails}
        {#if personDetails.names?.length > 1}
          <ul>
            {#each personDetails.names.filter((/** @type {any} */ n) => n.type !== "primary") as name}
              <li>
                {name.full?.replace(/\//g, "").trim()}
                <em>({label(NAME_TYPE_LABELS, name.type)})</em>
              </li>
            {/each}
          </ul>
        {/if}
        {#if personDetails.religion}
          <p>Religion: {personDetails.religion}</p>
        {/if}
        {#if sortedEvents.length > 0}
          <h4>Ereignisse</h4>
          <ul class="event-list">
            {#each sortedEvents as event}
              {@const icon = eventIcon(event.type)}
              <li>
                {#if icon}<Icon name={icon} />{/if}
                {#if event.type === "OCCU" && event.value}{event.value}{/if}
                {#if event.date} {formatDate(event)}{/if}
                {#if event.place_id} – {places?.[event.place_id]?.name ?? event.place_id}{/if}
              </li>
            {/each}
          </ul>
        {/if}
        {#if personDetails.godparent_names?.length > 0}
          <h4>Paten</h4>
          <ul>
            {#each personDetails.godparent_names as name}
              <li>{name}</li>
            {/each}
          </ul>
        {/if}
        {#if personDetails.godchildren_names?.length > 0}
          <h4>Patenkinder</h4>
          <ul>
            {#each personDetails.godchildren_names as name}
              <li>{name}</li>
            {/each}
          </ul>
        {/if}
        {#if personDetails.witness_names?.length > 0}
          <h4>Trauzeugen</h4>
          <ul>
            {#each personDetails.witness_names as name}
              <li>{name}</li>
            {/each}
          </ul>
        {/if}
        {#if personDetails.witness_of?.length > 0}
          <h4>Trauzeuge bei</h4>
          <ul>
            {#each personDetails.witness_of as familyId}
              <li>{familyLabel(familyId)}</li>
            {/each}
          </ul>
        {/if}
      {/if}
      <a href={`/person/${selectedNode.uid}`} target="_blank" rel="noopener noreferrer">
        Personenseite öffnen →
      </a>
    </aside>
  {/if}
</div>

<style>
  .multilayer-layout {
    position: relative;
  }
  .node-panel {
    position: absolute;
    top: 0;
    right: 0;
    width: 260px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem;
    max-height: calc(100vh - 140px);
    overflow-y: auto;
    z-index: 10;
  }
  .event-list {
    list-style: none;
    padding-left: 0;
  }
  .panel-close {
    position: absolute;
    top: 0.5rem;
    right: 0.5rem;
    background: none;
    border: none;
    font-size: 1.25rem;
    line-height: 1;
    cursor: pointer;
    color: var(--text-muted);
  }
</style>