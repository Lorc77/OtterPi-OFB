<script>
  import * as d3 from "d3";
  import { onMount } from "svelte";
  import { navigate } from "../lib/router.js";
  import { loadPerson, loadPlaces } from "../lib/data.js";
  import Icon from "../lib/Icon.svelte";
  import { SEX_LABELS, NAME_TYPE_LABELS, label, formatDate } from "../lib/labels.js";

  /** @type {{ graph: any, uid: string, maxDepth: number, resetPins?: number }} */
  let { graph, uid, maxDepth, resetPins = 0 } = $props();

  /** Person für das Sidepanel. */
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
    const sel = selectedUid;
    if (!sel) {
      personDetails = null;
      return;
    }
    loadPerson(sel)
      .then((p) => {
        personDetails = p;
      })
      .catch(() => {
        personDetails = null;
      });
  });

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
     * @returns {any}
     */
    function personData(person) {
      return {
        uid: person.uid,
        name: person.name,
        given: person.given ?? "",
        surname: person.surname ?? "",
        sex: person.sex,
        birth_year: (person.birth ?? person.chr)?.year ?? null,
        death_year: (person.death ?? person.buri)?.year ?? null,
      };
    }

    /**
     * @param {any} person
     * @param {number} depth
     * @returns {any}
     */
    function buildCouple(person, depth) {
      const fams = familiesByPartner.get(person.id) ?? [];
      const fam = fams[0] ?? null;
      const partnerId = fam
        ? fam.partner_ids.find((/** @type {string} */ pid) => pid !== person.id)
        : null;
      const partner = partnerId ? personById.get(partnerId) : null;
      const marriage = fam?.marriage
        ? { year: fam.marriage.year ?? null, type: fam.type }
        : null;
      if (depth >= maxDepth) {
        return {
          person: personData(person),
          partner: partner ? personData(partner) : null,
          marriage,
          children: [],
        };
      }
      const children = [];
      if (fam) {
        for (const childId of fam.child_ids) {
          const child = personById.get(childId);
          if (child) {
            children.push(buildCouple(child, depth + 1));
          }
        }
      }
      // Kinder chronologisch nach Geburtsjahr (ohne Jahr ans Ende).
      // Array.sort ist stabil: bei gleichem Jahr bleibt die GEDCOM-Reihenfolge.
      children.sort(
        (/** @type {any} */ a, /** @type {any} */ b) =>
          (a.person.birth_year ?? 9999) - (b.person.birth_year ?? 9999),
      );
      return {
        person: personData(person),
        partner: partner ? personData(partner) : null,
        marriage,
        children,
      };
    }

    return buildCouple(root, 0);
  });

  let ancestorData = $derived.by(() => {
    if (!graph) return null;
    const persons = new Map(graph.persons.map((/** @type {any} */ p) => [p.uid, p]));
    const root = persons.get(uid);
    if (!root) return null;

    const personById = new Map(graph.persons.map((/** @type {any} */ p) => [p.id, p]));
    const familiesByChild = new Map();
    const familiesByPartner = new Map();
    for (const fam of graph.families) {
      for (const cid of fam.child_ids) {
        if (!familiesByChild.has(cid)) familiesByChild.set(cid, []);
        familiesByChild.get(cid).push(fam);
      }
      for (const pid of fam.partner_ids) {
        if (!familiesByPartner.has(pid)) familiesByPartner.set(pid, []);
        familiesByPartner.get(pid).push(fam);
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
        given: person.given ?? "",
        surname: person.surname ?? "",
        sex: person.sex,
        birth_year: person.birth?.year ?? null,
        death_year: person.death?.year ?? null,
      };
    }

    /**
     * @param {any} person
     * @returns {any[] | null}
     */
    function getParents(person) {
      const fams = familiesByChild.get(person.id) ?? [];
      if (fams.length === 0) return null;
      const fam = fams[0];
      const parents = fam.partner_ids
        .map((/** @type {string} */ pid) => personById.get(pid))
        .filter(Boolean);
      if (parents.length === 0) return null;
      return [parents[0], parents[1] ?? null];
    }

    /**
     * @param {any} person
     * @param {any} partner
     * @returns {any | null}
     */
    function getMarriage(person, partner) {
      if (!partner) return null;
      const fams = familiesByPartner.get(person.id) ?? [];
      for (const fam of fams) {
        if (fam.partner_ids.includes(partner.id)) {
          return {
            year: fam.marriage?.year ?? null,
            type: fam.type,
          };
        }
      }
      return null;
    }

    /**
     * @param {any} person
     * @param {any} partner
     * @param {number} depth
     * @returns {any}
     */
    function buildCouple(person, partner, depth) {
      if (depth >= maxDepth) {
        return {
          person: personData(person),
          partner: partner ? personData(partner) : null,
          marriage: null,
          children: [],
        };
      }
      const children = [];
      const personParents = getParents(person);
      if (personParents) {
        children.push(buildCouple(personParents[0], personParents[1], depth + 1));
      }
      if (partner) {
        const partnerParents = getParents(partner);
        if (partnerParents) {
          children.push(buildCouple(partnerParents[0], partnerParents[1], depth + 1));
        }
      }
      return {
        person: personData(person),
        partner: partner ? personData(partner) : null,
        marriage: getMarriage(person, partner),
        children,
      };
    }

    /** @type {any[]} */
    const rootChildren = [];
    const rootNode = {
      person: personData(root),
      partner: null,
      marriage: null,
      children: rootChildren,
    };
    const parents = getParents(root);
    if (parents) {
      rootChildren.push(buildCouple(parents[0], parents[1], 1));
    }
    return rootNode;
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
    if (!selectedUid || !graph) return null;
    return graph.persons.find((/** @type {any} */ p) => p.uid === selectedUid) ?? null;
  });

  $effect(() => {
    if (!treeData) return;
    void resetPins;
    const svg = d3.select("#tree-svg");
    // Zoom/Pan über den Neuaufbau hinweg erhalten.
    const prevTransform = d3.zoomTransform(/** @type {any} */ (svg.node()));
    svg.selectAll("*").remove();

    const containerWidth = /** @type {any} */ (svg.node()).parentElement.clientWidth;
    const containerHeight = /** @type {any} */ (svg.node()).parentElement.clientHeight;
    const width = containerWidth;
    const height = containerHeight;
    svg.attr("viewBox", `0 0 ${width} ${height}`);

    const boxHeight = 48;
    const rowOffset = 60;
    const halfWidth = 110;
    const gap = 0;
    const singleWidth = 120;
    const doubleWidth = halfWidth * 2 + gap;

    /**
     * @param {string} sex
     * @returns {string}
     */
    function sexColor(sex) {
      return sex === "M" ? "#4a90d9" : sex === "F" ? "#d97a9e" : "#999";
    }

    /**
     * Stabile Seitenordnung: M links, F rechts, sonst nach uid.
     * @param {any} a
     * @param {any} b
     * @returns {boolean} true, wenn a links steht
     */
    function aIsLeft(a, b) {
      const rank = (/** @type {string} */ s) => (s === "M" ? 0 : s === "F" ? 1 : 2);
      const ra = rank(a.sex);
      const rb = rank(b.sex);
      if (ra !== rb) return ra < rb;
      return a.uid < b.uid;
    }

    /**
     * Kontur einer Hälfte: außen gerundet, an der Naht offen.
     * Mit angehängtem " Z" ergibt derselbe Pfad die Füllfläche.
     * @param {number} x
     * @param {number} y
     * @param {number} w
     * @param {number} h
     * @param {number} r
     * @param {boolean} left true = linke Hälfte (Naht rechts)
     * @returns {string}
     */
    function halfOutline(x, y, w, h, r, left) {
      if (left) {
        return [
          `M${x + w},${y}`,
          `H${x + r}`,
          `A${r},${r} 0 0 0 ${x},${y + r}`,
          `V${y + h - r}`,
          `A${r},${r} 0 0 0 ${x + r},${y + h}`,
          `H${x + w}`,
        ].join(" ");
      }
      return [
        `M${x},${y}`,
        `H${x + w - r}`,
        `A${r},${r} 0 0 1 ${x + w},${y + r}`,
        `V${y + h - r}`,
        `A${r},${r} 0 0 1 ${x + w - r},${y + h}`,
        `H${x}`,
      ].join(" ");
    }

    /**
     * @param {any} p
     * @returns {string}
     */
    function years(p) {
      const b = p.birth_year;
      const de = p.death_year;
      if (!b && !de) return "";
      return `${b ?? "?"}–${de ?? "?"}`;
    }

    /**
     * Abstand zweier Nachbarn in Einheiten von nodeSize[0].
     * Blätter mit vielen Geschwistern dürfen enger, weil sie versetzt werden.
     * @param {any} a
     * @param {any} b
     * @returns {number}
     */
    function nodeSeparation(a, b) {
      const wa = a.data.partner ? doubleWidth : singleWidth;
      const wb = b.data.partner ? doubleWidth : singleWidth;
      const base = Math.max(1, (wa + wb) / 2 / 130 + 0.2);
      // Mehr Luft zwischen verschiedenen Teilbäumen.
      if (a.parent !== b.parent) return base * 1.5;
      // Muss zu staggerLeaves passen: nur Blatt-Geschwister zählen.
      const leafSiblings = (a.parent?.children ?? []).filter(
        (/** @type {any} */ c) => !c.children,
      ).length;
      const bothLeaves = !a.children && !b.children;
      if (leafSiblings <= 2 || !bothLeaves) return base;
      // Gestaffelt: halber Abstand der breiteren Box plus derselbe Puffer
      // wie oben. Zwei Schritte (gleiche Höhe) ergeben damit den vollen Bedarf.
      return Math.max(0.3, Math.max(wa, wb) / 2 / 130 + 0.1);
    }

    /**
     * Blätter mit vielen Geschwistern abwechselnd nach unten versetzen.
     * @param {any} root
     * @param {number} offset
     */
    function staggerLeaves(root, offset) {
      const byParent = new Map();
      root.descendants().forEach((/** @type {any} */ d) => {
        if (d.children) return;
        if (!byParent.has(d.parent)) byParent.set(d.parent, []);
        byParent.get(d.parent).push(d);
      });
      for (const [, list] of byParent) {
        if (list.length <= 2) continue;
        list.sort((/** @type {any} */ a, /** @type {any} */ b) => a.x - b.x);
        list.forEach((/** @type {any} */ d, /** @type {number} */ i) => {
          if (i % 2 === 1) d.y += offset;
        });
      }
    }

    /**
     * Verkleinert die Schrift, bis der Text in die Breite passt (min. 8px).
     * @param {any} sel
     * @param {number} maxW
     * @param {number} baseSize
     */
    function fitText(sel, maxW, baseSize) {
      const el = sel.node();
      if (!el) return;
      const len = el.getComputedTextLength();
      if (len > maxW) {
        const size = Math.max(8, (baseSize * maxW) / len);
        sel.style("font-size", `${size}px`);
      }
    }

    /**
     * Vorname / Nachname / Jahre in eine Box-Hälfte schreiben.
     * @param {any} g
     * @param {any} p
     * @param {number} cx
     * @param {boolean} isFocus
     * @param {number} maxW
     */
    function renderName(g, p, cx, isFocus, maxW) {
      let line1 = p.given || p.surname || p.name;
      let line2 = p.given ? p.surname : "";
      if (!p.given && !p.surname) {
        // graph.json hat kein given/surname: am letzten Leerzeichen trennen.
        const parts = (p.name || "").trim().split(/\s+/);
        if (parts.length > 1) {
          line2 = parts.pop() ?? "";
          line1 = parts.join(" ");
        }
      }
      const color = isFocus ? "#fff" : "#2c2c2c";

      const t1 = g.append("text")
        .attr("x", cx)
        .attr("y", -9)
        .attr("text-anchor", "middle")
        .text(line1)
        .style("font-size", "11px")
        .style("font-weight", "bold")
        .style("fill", color);

      const t2 = g.append("text")
        .attr("x", cx)
        .attr("y", 4)
        .attr("text-anchor", "middle")
        .text(line2)
        .style("font-size", "11px")
        .style("font-weight", "bold")
        .style("fill", color);

      g.append("text")
        .attr("x", cx)
        .attr("y", 17)
        .attr("text-anchor", "middle")
        .text(years(p))
        .style("font-size", "9px")
        .style("fill", isFocus ? "#f0e6d8" : "#666");

      fitText(t1, maxW, 11);
      fitText(t2, maxW, 11);
    }

    /**
     * @param {any} g
     * @param {any} d
     * @param {boolean} isFocus
     * @param {boolean} showDrop
     */
    function renderCouple(g, d, isFocus, showDrop) {
      const hasPartner = !!d.data.partner;
      const personW = hasPartner ? halfWidth : singleWidth;
      const leftX = hasPartner ? -doubleWidth / 2 : -singleWidth / 2;
      const rightX = hasPartner ? gap / 2 : 0;
      // Stabile Seiten: die Person behält ihre Hälfte, auch wenn der Fokus wechselt.
      const personIsLeft = !hasPartner || aIsLeft(d.data.person, d.data.partner);
      const personX = personIsLeft ? leftX : rightX;
      const partnerX = personIsLeft ? rightX : leftX;

      const boxY = -boxHeight / 2;
      const radius = 6;

      if (hasPartner) {
        // Füllungen (ohne Stroke, damit die Naht frei bleibt)
        g.append("path")
          .attr("d", `${halfOutline(personX, boxY, personW, boxHeight, radius, personIsLeft)} Z`)
          .attr("fill", isFocus ? "#c9a87c" : "#fff")
          .attr("stroke", "none");

        g.append("path")
          .attr("d", `${halfOutline(partnerX, boxY, personW, boxHeight, radius, !personIsLeft)} Z`)
          .attr("fill", "#fff")
          .attr("stroke", "none");

        // Naht: gestrichelt, neutrales Grau
        g.append("line")
          .attr("x1", 0)
          .attr("y1", boxY)
          .attr("x2", 0)
          .attr("y2", boxY + boxHeight)
          .attr("stroke", "#666")
          .attr("stroke-width", 1)
          .attr("stroke-dasharray", "2 2");

        // Außenkonturen (Nahtkante ausgespart)
        g.append("path")
          .attr("d", halfOutline(personX, boxY, personW, boxHeight, radius, personIsLeft))
          .attr("fill", "none")
          .attr("stroke", sexColor(d.data.person.sex))
          .attr("stroke-width", 2);

        g.append("path")
          .attr("d", halfOutline(partnerX, boxY, personW, boxHeight, radius, !personIsLeft))
          .attr("fill", "none")
          .attr("stroke", sexColor(d.data.partner.sex))
          .attr("stroke-width", 2);
      } else {
        g.append("rect")
          .attr("x", personX)
          .attr("y", boxY)
          .attr("width", personW)
          .attr("height", boxHeight)
          .attr("rx", radius)
          .attr("fill", isFocus ? "#c9a87c" : "#fff")
          .attr("stroke", sexColor(d.data.person.sex))
          .attr("stroke-width", 2);
      }

      renderName(g, d.data.person, personX + personW / 2, isFocus, personW - 12);

      if (hasPartner) {
        renderName(g, d.data.partner, partnerX + personW / 2, false, personW - 12);
      }

      if (d.data.marriage) {
        const chipLabel = `⚭ ${d.data.marriage.year ?? "?"}`;
        const chipH = 13;
        const chipW = chipLabel.length * 4 + 10;
        const chipY = boxHeight / 2 - 10;

        g.append("rect")
          .attr("x", -chipW / 2)
          .attr("y", chipY - chipH / 2)
          .attr("width", chipW)
          .attr("height", chipH)
          .attr("rx", chipH / 2)
          .attr("fill", "#fff")
          .attr("stroke", "#8b5a2b")
          .attr("stroke-width", 1);

        g.append("text")
          .attr("y", chipY - 1)
          .attr("text-anchor", "middle")
          .attr("dominant-baseline", "central")
          .text(chipLabel)
          .style("font-size", "9px")
          .style("fill", "#8b5a2b");
      }

      if (showDrop) {
        g.append("path")
          .attr("d", "M12 2 C12 2 5 10 5 15 a7 7 0 0 0 14 0 C19 10 12 2 12 2 Z")
          .attr("transform", `translate(${personX + 6}, ${-boxHeight / 2 + 2}) scale(0.4)`)
          .attr("fill", "#c0392b");
      }

      // --- Interaktion ---
      const person = d.data.person;
      const partner = d.data.partner;

      /**
       * Welche Hälfte wurde getroffen? (x < 0 = Person, x > 0 = Partner)
       * @param {any} event
       * @returns {string}
       */
      function hitUid(event) {
        if (!partner) return person.uid;
        const [mx] = d3.pointer(event, g.node());
        const leftUid = personIsLeft ? person.uid : partner.uid;
        const rightUid = personIsLeft ? partner.uid : person.uid;
        return mx > 0 ? rightUid : leftUid;
      }

      g.on("click", (/** @type {any} */ event) => {
        if (event.detail > 1) return;
        selectedUid = hitUid(event);
      })
        .on("contextmenu", (/** @type {any} */ event) => {
          event.preventDefault();
          navigate(`/explore/${hitUid(event)}`);
        });
    }

    const rootG = svg.append("g").attr("transform", prevTransform.toString());

    const descRoot = d3.hierarchy(treeData);
    const descLayout = /** @type {any} */ (d3.tree());
    descLayout.nodeSize([130, 180]);
    descLayout.separation(nodeSeparation);
    descLayout(descRoot);
    staggerLeaves(descRoot, rowOffset);
    const descXs = descRoot.descendants().map((/** @type {any} */ d) => Number(d.x));
    const descXMin = Math.min(...descXs);
    const descXMax = Math.max(...descXs);
    const descOffsetX = width / 2 - (descXMin + descXMax) / 2;
    const descOffsetY = height / 2;

    const descG = rootG.append("g").attr("transform", `translate(${descOffsetX}, ${descOffsetY})`);

    const descLinkGen = /** @type {any} */ (d3.linkVertical());
    const descLinkPath = descLinkGen.x((/** @type {any} */ d) => d.x).y((/** @type {any} */ d) => d.y);

    descG.selectAll("path.link")
      .data(descRoot.links())
      .join("path")
      .attr("class", "link")
      .attr("fill", "none")
      .attr("stroke", "#8b5a2b")
      .attr("d", descLinkPath);

    const descNode = descG.selectAll("g.node")
      .data(descRoot.descendants())
      .join("g")
      .attr("class", "node")
      .attr("transform", (/** @type {any} */ d) => `translate(${d.x},${d.y})`)
      .style("cursor", "pointer");

    descNode.each((/** @type {any} */ d, /** @type {number} */ i, /** @type {any} */ nodes) => {
      renderCouple(/** @type {any} */ (d3.select(nodes[i])), d, d.depth === 0, d.depth > 0);
    });

    const ancRoot = d3.hierarchy(ancestorData);
    const ancLayout = /** @type {any} */ (d3.tree());
    ancLayout.nodeSize([130, 180]);
    ancLayout.separation(nodeSeparation);
    ancLayout(ancRoot);
    staggerLeaves(ancRoot, rowOffset);
    const ancXs = ancRoot.descendants().map((/** @type {any} */ d) => Number(d.x));
    const ancXMin = Math.min(...ancXs);
    const ancXMax = Math.max(...ancXs);
    const ancOffsetX = descOffsetX + descRoot.x - ancRoot.x;
    const ancOffsetY = height / 2;

    const ancG = rootG.append("g").attr("transform", `translate(${ancOffsetX}, ${ancOffsetY})`);

    const ancLinkGen = /** @type {any} */ (d3.linkVertical());
    const ancLinkPath = ancLinkGen.x((/** @type {any} */ d) => d.x).y((/** @type {any} */ d) => -d.y);

    ancG.selectAll("path.link")
      .data(ancRoot.links())
      .join("path")
      .attr("class", "link")
      .attr("fill", "none")
      .attr("stroke", "#8b5a2b")
      .attr("d", ancLinkPath);

    const ancNode = ancG.selectAll("g.node")
      .data(ancRoot.descendants().filter((/** @type {any} */ d) => d.depth > 0))
      .join("g")
      .attr("class", "node")
      .attr("transform", (/** @type {any} */ d) => `translate(${d.x},${-d.y})`)
      .style("cursor", "pointer");

    ancNode.each((/** @type {any} */ d, /** @type {number} */ i, /** @type {any} */ nodes) => {
      renderCouple(/** @type {any} */ (d3.select(nodes[i])), d, false, false);
    });

    // Nachkommen-Ebene über die Vorfahren-Linien heben,
    // damit die Verbindungen nicht über der Fokus-Box liegen.
    descG.raise();

    // --- Manuelles Verschieben (Fokus-Knoten bleibt fix) ---
    const dragDesc = d3.drag()
      .on("start", (/** @type {any} */ event, /** @type {any} */ d) => {
        d.fx = d.x;
        d.fy = d.y;
      })
      .on("drag", (/** @type {any} */ event, /** @type {any} */ d) => {
        d.x = event.x;
        d.y = event.y;
        descNode.attr("transform", (/** @type {any} */ n) => `translate(${n.x},${n.y})`);
        descG.selectAll("path.link").attr("d", descLinkPath);
      });

    const dragAnc = /** @type {any} */ (d3.drag())
      // Anzeigeposition ist (d.x, -d.y) – d3 muss davon den Greif-Offset rechnen.
      .subject((/** @type {any} */ event, /** @type {any} */ d) => ({ x: d.x, y: -d.y }))
      .on("start", (/** @type {any} */ event, /** @type {any} */ d) => {
        d.fx = d.x;
        d.fy = d.y;
      })
      .on("drag", (/** @type {any} */ event, /** @type {any} */ d) => {
        d.x = event.x;
        d.y = -event.y;
        ancNode.attr("transform", (/** @type {any} */ n) => `translate(${n.x},${-n.y})`);
        ancG.selectAll("path.link").attr("d", ancLinkPath);
      });

    descNode.filter((/** @type {any} */ d) => d.depth > 0).call(/** @type {any} */ (dragDesc));
    ancNode.call(/** @type {any} */ (dragAnc));

    const zoom = d3.zoom().on("zoom", (/** @type {any} */ event) => {
      rootG.attr("transform", event.transform);
    });
    svg.call(/** @type {any} */ (zoom)).on("dblclick.zoom", null);
  });
</script>

<div class="tree-layout">
  <div class="tree-container">
    <svg id="tree-svg"></svg>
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
  .tree-layout {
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