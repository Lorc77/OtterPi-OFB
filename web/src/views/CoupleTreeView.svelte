<script>
  import * as d3 from "d3";
  import { navigate } from "../lib/router.js";

  /** @type {{ graph: any, uid: string, maxDepth: number, showSpouseAncestors: boolean }} */
  let { graph, uid, maxDepth, showSpouseAncestors } = $props();

  let treeData = $derived.by(() => {
    if (!graph) return null;
    const persons = new Map(graph.persons.map((/** @type {any} */ p) => [p.uid, p]));
    const root = persons.get(uid);
    if (!root) return null;

    const personById = new Map(graph.persons.map((/** @type {any} */ p) => [p.id, p]));
    const familiesByPartner = new Map();
    const familiesByChild = new Map();
    for (const fam of graph.families) {
      for (const pid of fam.partner_ids) {
        if (!familiesByPartner.has(pid)) familiesByPartner.set(pid, []);
        familiesByPartner.get(pid).push(fam);
      }
      for (const cid of fam.child_ids) {
        if (!familiesByChild.has(cid)) familiesByChild.set(cid, []);
        familiesByChild.get(cid).push(fam);
      }
    }

    /**
     * @param {any} person
     * @returns {any}
     */
    function personData(person) {
      return {
        uid: person.uid,
        name: person.name,
        sex: person.sex,
        birth_year: person.birth?.year ?? null,
        death_year: person.death?.year ?? null,
      };
    }

    /**
     * @param {any} person
     * @param {number} depth
     * @returns {any[]}
     */
    function buildAncestors(person, depth) {
      if (depth >= maxDepth) return [];
      const fams = familiesByChild.get(person.id) ?? [];
      const couples = [];
      for (const fam of fams) {
        const partners = [];
        for (const pid of fam.partner_ids) {
          const parent = personById.get(pid);
          if (parent) {
            partners.push({
              ...personData(parent),
              ancestors: buildAncestors(parent, depth + 1),
            });
          }
        }
        couples.push({
          partners,
          year: fam.marriage?.year ?? null,
        });
      }
      return couples;
    }

    /**
     * @param {any} person
     * @param {number} depth
     * @returns {any}
     */
    function buildNode(person, depth) {
      if (depth >= maxDepth) {
        return { ...personData(person), marriages: [] };
      }
      const fams = familiesByPartner.get(person.id) ?? [];
      const marriages = [];
      for (const fam of fams) {
        const spouseId = fam.partner_ids.find((/** @type {any} */ pid) => pid !== person.id);
        const spouse = spouseId ? personById.get(spouseId) : null;
        const children = [];
        for (const childId of fam.child_ids) {
          const child = personById.get(childId);
          if (child) {
            children.push(buildNode(child, depth + 1));
          }
        }
        marriages.push({
          spouse: spouse ? personData(spouse) : null,
          year: fam.marriage?.year ?? null,
          children,
          spouseAncestors:
            spouse && showSpouseAncestors ? buildAncestors(spouse, depth + 1) : [],
        });
      }
      return { ...personData(person), marriages };
    }

    const rootNode = buildNode(root, 0);
    rootNode.ancestors = buildAncestors(root, 0);
    return rootNode;
  });

  $effect(() => {
    if (!treeData) return;
    const svg = d3.select("#couple-tree-svg");
    svg.selectAll("*").remove();

    const containerWidth = /** @type {any} */ (svg.node()).parentElement.clientWidth;
    const containerHeight = /** @type {any} */ (svg.node()).parentElement.clientHeight;
    const width = containerWidth;
    const height = containerHeight;
    const pad = 60;
    svg.attr("viewBox", `${-pad} ${-pad} ${width + 2 * pad} ${height + 2 * pad}`);

    const boxWidth = 140;
    const boxHeight = 40;
    const gapX = 20;
    const gapY = 80;

    /** @type {any[]} */
    const positions = [];
    /** @type {any[]} */
    const links = [];

    /**
     * @param {any[]} couples
     * @param {any} childPos
     * @param {number} ancestorY
     */
    function layoutAncestors(couples, childPos, ancestorY) {
      const n = couples.length;
      for (let i = 0; i < n; i++) {
        const couple = couples[i];
        const coupleX = childPos.x + (i - (n - 1) / 2) * (boxWidth * 2 + gapX * 2);
        const partners = couple.partners;
        const pn = partners.length;
        for (let j = 0; j < pn; j++) {
          const partner = partners[j];
          const px = coupleX + (j - (pn - 1) / 2) * (boxWidth + gapX);
          const partnerPos = { type: "person", data: partner, x: px, y: ancestorY };
          positions.push(partnerPos);
          links.push({ type: "vertical", source: childPos, target: partnerPos });
          if (partner.ancestors && partner.ancestors.length > 0) {
            layoutAncestors(partner.ancestors, partnerPos, ancestorY - gapY - boxHeight);
          }
        }
        if (pn === 2) {
          positions.push({
            type: "marriage",
            data: couple,
            x: coupleX,
            y: ancestorY + boxHeight / 2,
          });
        }
      }
    }

    /**
     * @param {any} node
     * @param {number} x
     * @param {number} y
     */
    function layoutNode(node, x, y) {
      const personPos = { type: "person", data: node, x, y, isRoot: node === treeData };
      positions.push(personPos);

      if (node.ancestors && node.ancestors.length > 0) {
        layoutAncestors(node.ancestors, personPos, y - gapY - boxHeight);
      }

      let leftCount = 0;
      let rightCount = 0;
      for (let i = 0; i < node.marriages.length; i++) {
        const marriage = node.marriages[i];
        const side = i % 2 === 0 ? -1 : 1;
        const offset = side === -1 ? ++leftCount : ++rightCount;
        const spouseX = x + side * offset * (boxWidth * 2 + gapX * 2);

        let spousePos = null;
        if (marriage.spouse) {
          spousePos = { type: "spouse", data: marriage.spouse, x: spouseX, y };
          positions.push(spousePos);
          links.push({ type: "horizontal", source: personPos, target: spousePos });
        }

        if (marriage.spouseAncestors && marriage.spouseAncestors.length > 0) {
          layoutAncestors(marriage.spouseAncestors, spousePos, y - gapY - boxHeight);
        }

        positions.push({
          type: "marriage",
          data: marriage,
          x: (x + spouseX) / 2,
          y: y + boxHeight / 2,
        });

      }

      const allChildren = [];
      for (const marriage of node.marriages) {
        for (const child of marriage.children) {
          allChildren.push(child);
        }
      }
      const n = allChildren.length;
      for (let j = 0; j < n; j++) {
        const child = allChildren[j];
        const childX = x + (j - (n - 1) / 2) * (boxWidth * 3 + gapX * 2);
        const childY = y + gapY + boxHeight;
        const childPos = layoutNode(child, childX, childY);
        links.push({ type: "vertical", source: personPos, target: childPos });
      }

      return personPos;
    }

    layoutNode(treeData, 0, 0);

    const tx = width / 2;
    const ty = height / 2;

    const rootG = svg.append("g");
    const g = rootG.append("g").attr("transform", `translate(${tx}, ${ty})`);

    g.selectAll("path.link")
      .data(links)
      .join("path")
      .attr("class", "link")
      .attr("fill", "none")
      .attr("stroke", "#8b5a2b")
      .attr("stroke-width", 1.5)
      .attr("d", (/** @type {any} */ d) => {
        const x1 = d.source.x;
        const y1 = d.source.y;
        const x2 = d.target.x;
        const y2 = d.target.y;
        if (d.type === "horizontal") {
          return `M${x1},${y1} L${x2},${y2}`;
        }
        const midY = (y1 + y2) / 2;
        return `M${x1},${y1} C${x1},${midY} ${x2},${midY} ${x2},${y2}`;
      });

    const node = g.selectAll("g.node")
      .data(positions)
      .join("g")
      .attr("class", "node")
      .attr("transform", (/** @type {any} */ d) => `translate(${d.x},${d.y})`)
      .style("cursor", (/** @type {any} */ d) => d.type === "person" || d.type === "spouse" ? "pointer" : "default")
      .on("click", (/** @type {any} */ event, /** @type {any} */ d) => {
        if (d.type === "person" || d.type === "spouse") {
          navigate(`/explore/${d.data.uid}`);
        }
      });

    node.append("rect")
      .attr("x", (/** @type {any} */ d) => d.type === "marriage" ? -30 : -boxWidth / 2)
      .attr("y", (/** @type {any} */ d) => d.type === "marriage" ? -12 : -boxHeight / 2)
      .attr("width", (/** @type {any} */ d) => d.type === "marriage" ? 60 : boxWidth)
      .attr("height", (/** @type {any} */ d) => d.type === "marriage" ? 24 : boxHeight)
      .attr("rx", 6)
      .attr("fill", (/** @type {any} */ d) => d.type === "marriage" || d.isRoot ? "#f0e6d8" : "#fff")
      .attr("stroke", (/** @type {any} */ d) => d.type === "marriage" ? "#8b5a2b" : d.data.sex === "M" ? "#4a90d9" : d.data.sex === "F" ? "#d97a9e" : "#999")
      .attr("stroke-width", 2);

    node.append("text")
      .attr("dy", (/** @type {any} */ d) => d.type === "marriage" ? "0.31em" : "-0.1em")
      .attr("text-anchor", "middle")
      .text((/** @type {any} */ d) => d.type === "marriage" ? `⚭ ${d.data.year ?? "?"}` : d.data.name)
      .style("font-size", (/** @type {any} */ d) => d.type === "marriage" ? "11px" : "12px")
      .style("font-weight", (/** @type {any} */ d) => d.type === "marriage" ? "normal" : "bold")
      .style("fill", "#2c2c2c");

    node.filter((/** @type {any} */ d) => d.type !== "marriage")
      .append("text")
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

    const zoom = d3.zoom().on("zoom", (/** @type {any} */ event) => {
      rootG.attr("transform", event.transform);
    });
    svg.call(/** @type {any} */ (zoom));
  });
</script>

<div class="tree-container">
  <svg id="couple-tree-svg"></svg>
</div>