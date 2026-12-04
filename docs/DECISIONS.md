# Architecture Decision Records (DECISIONS)

**Stand:** v0.1.0
**Format:** DEC-NNN

Jede Entscheidung dokumentiert: Kontext, Entscheidung, Konsequenzen.

---

## DEC-001: GEDCOM 5.5.1 als primäres Importformat

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** GEDCOM 5.5.1 und GEDCOM 7.0 wurden verglichen. Beide sind inhaltlich identisch (547 Personen, 148 Familien, 166 Paten, 3927 Referenzen).

**Entscheidung:** GEDCOM 5.5.1 ist das primäre Importformat.

**Konsequenzen:**
- Viewer-Kompatibilität (Topola, Treemich, Family Plot)
- Ein Parser statt zwei
- GEDCOM 7.0 bleibt als spätere Erweiterung offen

---

## DEC-002: Formatneutrales Datenmodell

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Das Modell soll unabhängig vom Importformat sein.

**Entscheidung:** Das interne Datenmodell ist formatneutral. GEDCOM-spezifische Strukturen werden nicht nachgebildet.

**Konsequenzen:**
- `RawData` bewahrt die Originalstruktur
- Strukturierte Felder sind Interpretationen
- Spätere Importformate (XML, GEDCOM 7.0) möglich

---

## DEC-003: `RawData` für verlustfreie Übernahme

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Unbekannte Tags und Originalwerte sollen erhalten bleiben.

**Entscheidung:** Jedes Objekt hat ein `raw`-Feld mit dem vollständigen GEDCOM-Knotenbaum.

**Konsequenzen:**
- Unbekannte Tags bleiben erhalten
- Originalwerte bleiben erhalten
- Nicht bytegenau, aber strukturell vollständig

---

## DEC-004: `PLAC` → `_LOC` über ID

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Alle 907 `PLAC`-Knoten haben eine direkte `_LOC`-Referenz.

**Entscheidung:** `PLAC` wird über die `_LOC`-ID aufgelöst, nicht über den Namen.

**Konsequenzen:**
- Eindeutige Zuordnung
- Kein Namensvergleich nötig
- Keine künstlichen Orts-IDs

---

## DEC-005: `_ASSO` als strukturierte Patenbeziehung

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 166 `_ASSO`-Knoten, alle unter `CHR`, alle mit `RELA Godparent`.

**Entscheidung:** `_ASSO` wird als `Relation(type=GODPARENT, is_structured=True)` gespeichert.

**Konsequenzen:**
- Patenbeziehungen sind im Modell verlinkt
- Patenbaum ist möglich
- `related_person_id` verweist auf die Patenperson

---

## DEC-006: `_GODP` als Freitext (nicht parsen)

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 39 `_GODP`-Freitexte, sehr unterschiedlich (lateinisch, mehrere Personen, Klammern).

**Entscheidung:** `_GODP` wird als `Relation(type=GODPARENT, is_structured=False)` mit `note` gespeichert. Keine automatische Personenzuordnung.

**Konsequenzen:**
- Freitexte bleiben erhalten
- Keine fehlerhafte Zuordnung
- `_GODP` ist für Personen, die noch nicht im Datensatz sind

---

## DEC-007: `_GODP` + `_ASSO` sind komplementär

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 4 Fälle haben sowohl `_GODP` als auch `_ASSO`.

**Entscheidung:** Beide werden als getrennte `Relation`-Objekte gespeichert.

**Konsequenzen:**
- `_ASSO` = strukturierte Kante
- `_GODP` = Freitext-Notiz
- Kein Datenverlust

---

## DEC-008: Leere `SOUR` → keine künstliche Quelle

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 237 leere `SOUR`-Knoten ohne Quellen-ID.

**Entscheidung:** Keine künstliche Quelle erzeugen. Keine `SourceCitation` erstellen. Knoten in `RawData` sichern.

**Konsequenzen:**
- Keine erfundenen Quellen
- Zählung im Importbericht
- Originalknoten bleiben erhalten

---

## DEC-009: `BURI` ohne `DEAT` → kein künstliches `DEAT`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Manche Personen haben `BURI`, aber kein `DEAT`.

**Entscheidung:** Kein künstliches `DEAT`-Ereignis erzeugen.

**Konsequenzen:**
- `BURI` bleibt eigenständig
- Keine erfundenen Daten

---

## DEC-010: `OCCU` als Event

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 27 `OCCU`-Knoten, 23 mit `SOUR`, 3 mit `PLAC`, 2 mit `DATE`, 2 mit `NOTE`, 7 mit `DATA`/`TEXT`.

**Entscheidung:** `OCCU` wird als `Event(type=OCCUPATION)` importiert. `Event.value` = Berufstext.

**Konsequenzen:**
- Quellen unter `OCCU` werden zugeordnet
- `Person.occupations` wird entfernt
- Convenience über `OFBData.get_occupations_for_person()`

---

## DEC-011: `ADDR` als `Event.address`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 195 `ADDR`-Knoten (194 unter `CHR`, 1 unter `DEAT`).

**Entscheidung:** `ADDR` wird als `Event.address` gespeichert.

**Konsequenzen:**
- Kirchenadressen bleiben erhalten
- Konsistent mit `Event.place`

---

## DEC-012: `AGE` als `Event.age`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 11 `AGE`-Knoten, alle unter `DEAT`, alle `STILLBORN`.

**Entscheidung:** `AGE` wird als `Event.age` gespeichert.

**Konsequenzen:**
- Totgeburten bleiben erhalten
- Konsistent mit `Event.causes`

---

## DEC-013: `DATA`/`TEXT` unter `SOUR`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 14 `DATA`-Knoten unter `SOUR`, alle mit `TEXT` als Kind. Zusätzlich 11 `TEXT` direkt unter `SOUR`.

**Entscheidung:** `_build_citation` findet `TEXT` sowohl direkt unter `SOUR` als auch unter `DATA`.

**Konsequenzen:**
- Transkriptionen bleiben erhalten
- Kein Datenverlust

---

## DEC-014: `_MARNM` = Ehename

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 76 `_MARNM`-Knoten unter `NAME`.

**Entscheidung:** `_MARNM` wird als `Name.married_name` gespeichert. Es ist der **Ehename**, nicht der Mädchenname.

**Konsequenzen:**
- Ehename bleibt erhalten
- Geburtsname ist der primäre `NAME`

---

## DEC-015: `_RUFNAME` = Rufname

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 1 `_RUFNAME`-Knoten unter `NAME` (wird bei späteren Importen häufiger).

**Entscheidung:** `_RUFNAME` wird als `Name.call_name` gespeichert.

**Konsequenzen:**
- Rufname bleibt erhalten
- Pro `NAME`-Eintrag ein `call_name`

---

## DEC-016: `_STAT`/`_MARR`/`_FREL` als Warnung

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 1 `_STAT NOT MARRIED`, 1 `_MARR N`, 2 `_FREL step`. Semantik unklar.

**Entscheidung:** Werden in `RawData` gesichert und als `special_family_warnings` im Importbericht gemeldet. Keine Interpretation.

**Konsequenzen:**
- Keine automatische Gleichsetzung
- Keine erfundenen Beziehungen
- Warnung für Redaktion

---

## DEC-017: `_TODO` bleibt in `RawData`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 46 `_TODO`-Einträge, davon ~35 „Taufpate verlinken".

**Entscheidung:** `_TODO` bleibt in `RawData`. Keine Modell-Erweiterung.

**Konsequenzen:**
- Workflow bleibt erhalten
- Keine Modell-Komplexität
- Spätere Erweiterung möglich

---

## DEC-018: `StrEnum` statt `str, Enum`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Alle Enums erbten von `str, Enum`.

**Entscheidung:** Alle Enums erben von `StrEnum` (ab Python 3.11).

**Konsequenzen:**
- `str(Sex.MALE)` gibt `"M"` (nicht `"Sex.MALE"`)
- Konsistent mit `requires-python = ">=3.11"`

---

## DEC-019: `person.occupations` entfernt

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** `OCCU` wird als Event importiert.

**Entscheidung:** `Person.occupations` wird entfernt. Convenience über `OFBData.get_occupations_for_person()`.

**Konsequenzen:**
- Keine Redundanz
- Berufe über `Event(type=OCCUPATION)`

---

## DEC-020: `ImportReport.special_family_warnings`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** `_STAT`/`_MARR`/`_FREL` sollen gemeldet werden.

**Entscheidung:** Neue Liste `special_family_warnings` im `ImportReport`.

**Konsequenzen:**
- Klare Trennung von Validierungswarnungen
- Redaktion sieht besondere Familien

---

## DEC-021: Datenschutzfilter mit 4 Parametern

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Vor dem Public Export müssen Daten gefiltert werden.

**Entscheidung:** Vier Filter-Parameter:
1. `max_age_years` (Default: 120) – ohne Todesdatum → gilt als verstorben ab 120
2. `embargo_years` (Default: 30) – Sperrfrist nach Tod
3. `exclude_unknown_dates` (Default: false) – weder Geburt noch Tod → ausschließen
4. `exclude_events_with_excluded_person` (Default: false) – Ereignisse mit ausgeschlossener Person → ausschließen

**Konsequenzen:**
- Filter sind opt-in (standardmäßig aus)
- Alle im Admin aktivierbar/deaktivierbar
- Heiraten sind ein Spezialfall von Ereignissen (kein separater Filter)

---

## DEC-022: Filter opt-in

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Filter sollen nicht standardmäßig aktiv sein.

**Entscheidung:** Alle Filter sind standardmäßig deaktiviert. Der Admin aktiviert sie bei Bedarf.

**Konsequenzen:**
- Keine Überraschungen beim Export
- Admin hat volle Kontrolle
- Default-Export enthält alle Daten

---

## DEC-023: `enabled`-Flag statt `null`

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Filter können deaktiviert sein.

**Entscheidung:** Jeder Filter hat ein `enabled`-Flag. `null` wird nicht verwendet.

**Konsequenzen:**
- Explizit: `enabled: false` ist klarer als `null`
- Erweiterbar: Später `value`, `description`, etc.
- Typsicher: Kein `null` vs. `false` vs. `0`-Durcheinander

**Beispiel:**
```json
{
  "max_age_years": { "enabled": false, "value": 120 },
  "embargo_years": { "enabled": false, "value": 30 },
  "exclude_unknown_dates": { "enabled": false },
  "exclude_events_with_excluded_person": { "enabled": false }
}
```

---

## DEC-024: Ereignisse mit ausgeschlossenen Personen ausschließen

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Wenn eine Person ausgeschlossen ist, könnten ihre Ereignisse sie indirekt offenlegen.

**Entscheidung:** Ein Ereignis wird ausgeschlossen, wenn mindestens eine beteiligte Person ausgeschlossen ist.

**Konsequenzen:**
- Konservativ: Lieber zu viel ausschließen als zu viel offenlegen
- Heiraten sind ein Spezialfall (kein separater Filter)
- Gilt für alle Ereignisse (BIRT, CHR, DEAT, BURI, MARR, OCCU)

---

## DEC-025: Stabile IDs für Permalinks

**Datum:** 2026-11-20 (überarbeitet 2026-11-21 nach empirischer Verifikation)
**Status:** Entschieden

**Kontext:** GEDCOM-IDs (`I1`, `F1`, `S1`, `L1`) sind nicht garantiert stabil. Permalinks würden brechen, wenn sich IDs ändern.

**Empirische Verifikation (Testdatenbank, 5.5.1 und 7.0):**

| Operation | `@I…@` | `_UID` |
|---|---|---|
| Löschen | ✅ stabil | ✅ stabil |
| Hinzufügen | ✅ stabil | ✅ stabil |
| Re-Import | ✅ stabil | ✅ stabil |
| Merge (überlebend) | ✅ stabil | ✅ stabil |
| Merge (gemergt) | ❌ xref weg | ✅ UID eingebettet |
| Merge + neue Person | ❌ **xref wiederverwendet** (Kollision!) | ✅ neue UID |

Zusätzlich:
- `_UID`/`UID` kommt **nur bei Personen (INDI)** vor (549 Zeilen, 547 Personen).
- Familien (`FAM`), Quellen (`SOUR`), Orte (`_LOC`) haben **keine** UID.
- Orte haben `_GOV` (GOV-ID), z. B. `HOPTE1JO50OX`.
- UIDs sind zwischen 5.5.1 und 7.0 **identisch**.
- 2 Personen (`@I142@`, `@I270@`) haben zwei UIDs (Merge-Reste); die zweite ist verwaist.

**Entscheidung:**

| Objekt | Stabile ID (Permalink) | Interne ID | Begründung |
|---|---|---|---|
| Person | `_UID`/`UID` | `I1` | vorhanden, stabil, merge-fest |
| Ort | `_GOV` | `L1` | stabiler externer Schlüssel |
| Familie | – | `F1` | keine UID im Export |
| Quelle | – | `S10` | keine UID im Export |
| Event | – | `EV1` | Teil von Person/Familie |
| Beziehung | – | `REL1` | Teil von Person/Familie |

**Regeln:**
1. **Person-UID:** primär = erste UID **vor dem ersten `NAME`**. Weitere UIDs = Merge-Reste → `RawData` + Warnung.
2. **Ort:** `_GOV` als stabile ID; Fallback auf `id`, wenn `_GOV` fehlt (2 von 23 Orten).
3. **Familie/Quelle:** keine stabile ID → `id` bleibt; als „nicht stabil" dokumentiert. Keine Permalinks in v1.
4. **Modell:** `uid`-Feld **zusätzlich** zu `id`. `id` bleibt interner Schlüssel für alle Referenzen.

**Begründung für „uid zusätzlich, nicht als Primärschlüssel":**
Da nur Personen und Orte eine stabile ID haben, Familie und Quelle aber nicht, wäre ein einheitlicher stabiler Primärschlüssel nicht möglich. `uid` als zusätzliches Feld hält das Modell konsistent und liefert trotzdem stabile Permalinks. `id` erscheint nie in URLs.

**Konsequenzen:**
- Importer liest `_UID`/`UID` (Person) und `_GOV` (Ort).
- `Person.uid`, `Place.uid` neu.
- Permalinks: Person über `uid`, Ort über `uid` (GOV).
- Merge: gemergte UID bleibt eingebettet → Redirect möglich.
- Löschen: UID weg → 404 (akzeptabel).
- `validate_all` prüft `uid`-Eindeutigkeit (Personen).
- Warnung bei mehreren UIDs pro Person.
- Tests: UID-Import, Duplikat-Warnung, GOV-Fallback.

---

## DEC-026: Statische Vollpublikation statt inkrementeller Datenbank

**Datum:** 2026-11-21
**Status:** Entschieden

**Kontext:** Das OFB entwickelt sich weiter; es wird regelmäßig neu exportiert und importiert. Es stellte sich die Frage: vollständige Neugenerierung (statisch) oder inkrementelles Update mit Datenbank auf dem otterpi?

**Entscheidung:** **Vollständige Neugenerierung, statische Publikation.** Keine Datenbank auf dem otterpi.

**Begründung:**

| Kriterium | Vollständige Neugenerierung (statisch) | Inkrementelles Update (DB) |
|---|---|---|
| Sicherheit | ✅ minimal (nur nginx + Dateien) | ⚠️ DB-Prozess, SQL, mehr Angriffsfläche |
| Konsistenz | ✅ atomar, alles aus einem Guss | ⚠️ Teilupdates, Drift-Risiko |
| Aufwand | ✅ gering | ⚠️ hoch (Schema, Migration, Upsert) |
| Performance (Pi) | ✅ sehr leicht | ⚠️ DB-Last |
| Rollback | ✅ trivial (Release-Symlink) | ⚠️ DB-Snapshots |
| Datenschutz | ✅ public/private strikt getrennt | ⚠️ DB könnte mischen |

**Konsequenzen:**
- Jeder Import erzeugt ein neues Release-Verzeichnis.
- nginx zeigt auf `current` (Symlink).
- Rollback = Symlink umbiegen (letzte 5–10 Releases behalten).
- Admin-Tool (Release-Verwaltung) nur lokal/LAN, nie öffentlich.
- Stabile IDs nur für Permalinks nötig (siehe DEC-025).
- Kein Matching alter gegen neue Einträge nötig.
- Keine Inkonsistenzen durch Teilupdates.

---

## DEC-027: JSON-Export-Struktur für die statische Publikation

**Datum:** 2026-11-23
**Status:** Entschieden

**Kontext:** Der JSON-Exporter (`src/exporters/json_exporter.py`) erzeugt den öffentlichen Datenbestand für die Web-Schicht. Die Dateistruktur muss Netzwerk-Darstellung, Suche und Detailseiten effizient bedienen.

**Entscheidung — Dateien:**

| Datei | Zweck |
|---|---|
| `graph.json` | Netzwerk-Darstellung (Personen vereinfacht, Familien, Beziehungen) |
| `index.json` | Suchindex (kompakt als Array) |
| `places.json` | Orts-Tabelle (id → name, gov, Koordinaten, PLZ, Bundesland, Land, Notizen) |
| `sources.json` | Quellen-Tabelle (id → title, abbreviation, author, publication) |
| `persons/<shard>/<uid>.json` | Personendetails (Namen, Ereignisse, Zitate, Paten, Freitext-Paten) |
| `families/<id>.json` | Familiendetails (Partner, Kinder, Heirat, Ereignisse, Notizen) |
| `redirects.json` | Alias-UID → primäre UID (Merge-Redirects) |

**Sharding:** `persons/<shard>/<uid>.json` mit `shard = uid[:shard_length]` (Default 2 → 256 Unterordner). Zukunftssicher für 15.000+ Dateien.

**Konfigurierbarkeit (`GraphExportConfig`):**
- `include_dates` (volle Datumsstrings vs. nur Jahre)
- `include_places` (Orts-IDs)
- `include_christening` (Taufe)
- `include_burial` (Begräbnis)
- `shard_length` (Sharding)

Änderungen an der Struktur sind billig (Serializer-Config + Rebuild), keine Datenmigration.

**`graph.json`-Struktur:**
- `persons`: id, uid, name, sex, birth/chr/death/buri (year, date, place_id)
- `families`: id, type, partner_ids, child_ids, marriage
- `relations`: type, person_id, related_person_id (generisch, aktuell nur `godparent`)

**`index.json`-Struktur:**
- `fields`: ["uid", "name", "given", "surname", "birth_year", "death_year", "variants"]
- `persons`: Array von Arrays (kompakt)

**Bewusst weggelassen (YAGNI):**
- Interne IDs (`Event.id`, `Relation.id`)
- `Relation.event_id`, `Relation.role_original`
- `RawData`
- `Event.participants`, `Event.families` (implizit)

**Notizen für später:**
- **Suche**: token-basiert (AND), nicht Substring. Findet „Gertrud Schröpfer" auch bei getrennten Varianten.
- **Strukturierte Suche** (später): `surname_variants`, `sex`, `birth_place_id`, `death_place_id` in `index.json`.
- **Patenschafts-Richtung**: `person_id` = Kind, `related_person_id` = Pate.
- **Trauzeugennetzwerk** (später): dritte soziale Ebene. Erfordert Modell-Erweiterung (Familie-Person / Familie-Familie) und Importer-Anpassung.
- **Generisches `relations`**: bereits umgesetzt (mit `type`), erweiterbar für `witness`.

**Konsequenzen:**
- Statische Dateien, kein DB (DEC-026).
- Permalinks: Person über `uid`, Ort über `gov`.
- Merge-Redirects über `redirects.json`.

---

## DEC-028: Trauzeugen als Familie-Person-Beziehung

**Datum:** 2026-11-23
**Status:** Entschieden

**Kontext:** Trauzeugen sollen als dritte soziale Ebene im OFB dargestellt werden. In GEDCOM stehen sie unter `MARR` als `_ASSO` (strukturiert) oder `_WITN` (Freitext).

**Entscheidung:** Trauzeugen sind eine **Familie-Person-Beziehung** (nicht Person-Person):
- `RelationType.WITNESS`
- `Relation.family_id` = die Ehe (Familie)
- `Relation.related_person_id` = der Trauzeuge
- `Relation.person_id` = None

**Begründung:**
- Der Trauzeuge ist Zeuge der **Eheschließung** (beider Partner), nicht einer Einzelperson.
- Familie-Familie (Trauzeuge als Paar) ist selten und nicht in den Daten → YAGNI.

**Konsequenzen:**
- `Relation.person_id` wird optional (None bei Familie-Person).
- `Relation.family_id` neu.
- Importer: `_ASSO` unter `MARR`, `_WITN`.
- Export: `relations` mit `type: "witness"` + `family_id`.
- `families/<id>.json`: `witnesses`, `witnesses_freetext`.
- `persons/<uid>.json`: `witnesses` (Ehepartner), `witness_of` (Trauzeuge).

---

## DEC-029: Svelte 5 + Vite als Web-Framework

**Datum:** 2026-11-23
**Status:** Entschieden

**Kontext:** Die öffentliche Web-Schicht braucht ein Framework für die interaktiven Teile (Suche, Personenseiten, später Netzwerke). Zur Wahl standen Vanilla JS, Svelte, Preact, Alpine.js.

**Entscheidung:** **Svelte 5 + Vite**.

**Begründung:**
- **Compiler** (kein Runtime-Framework im Browser, ~2–3 KB).
- **Reaktiv** (Formulare, Live-Vorschau, Suche).
- **Ergonomisch** (Komponenten, Runes).
- **Ein Stack** für Public + Admin.
- **Kein otterpi-Overhead** (statische Dateien).

**Konsequenzen:**
- Build-Schritt (Vite) auf dem Entwicklungsrechner.
- Svelte-Extension für VSCode.
- Node.js 24 (LTS) als Voraussetzung.
- `web/` als Projektordner.

---

## DEC-030: FastAPI als Admin-Backend

**Datum:** 2026-11-23
**Status:** Entschieden

**Kontext:** Die Admin-Oberfläche (Import, Datenschutzfilter, Export, Release-Verwaltung) braucht ein Backend, das die Python-Pipeline aufruft. Die UI (Browser) kann Python nicht direkt ausführen.

**Entscheidung:** **FastAPI** (Python) als Admin-Backend, **uvicorn** als ASGI-Server.

**Begründung:**
- **Python** (nutzt die bestehende Pipeline).
- **FastAPI** (modern, async, Typ-Hints, Auto-Doku).
- **BLAST-Muster** (bereits auf dem otterpi etabliert: venv + systemd + uvicorn).
- **Port 8001** (8000 = BLAST).

**Konsequenzen:**
- Admin läuft auf dem otterpi (LAN-only, später extern mit Login).
- systemd-Service (`otterpi-ofb-admin.service`).
- Eigene venv (`/opt/otterpi-ofb-admin/app/.venv/`).
- Schreibzugriff auf Release-Verzeichnisse → Schutz nötig.

---

## DEC-031: SEO-Strategie (SPA jetzt, Hybrid später)

**Datum:** 2026-11-23
**Status:** Entschieden

**Kontext:** Die Web-Schicht ist eine SPA (Client-Rendering aus JSON). SEO ist schwach (Suchmaschinen sehen nur die leere Shell). Für ein öffentliches OFB ist SEO wichtig (Leute suchen nach Vorfahren).

**Entscheidung:** **SPA jetzt, C-fähig designen, Hybrid später.**

- **Jetzt**: SPA (schnell sichtbar, einfach).
- **Später**: Hybrid (vorgerendertes HTML für SEO + JSON für Interaktivität).

**C-fähig designen:**
- Daten und Rendering getrennt.
- JS reichert die DOM an (statt neu zu bauen).
- Kein Tight Coupling an SPA.

**Begründung:**
- Die späteren Schritte (Netzwerke, Suche) profitieren **nicht** von Hybrid (beide nutzen JSON + Client-Rendering).
- Hybrid gewinnt nur bei **SEO** und **erstem Render** der statischen Seiten.
- Der Wechsel ist **billig**, wenn das JS hydrationsfähig ist.

**Konsequenzen:**
- Jetzt: kein SEO.
- Später: HTML-Generator ergänzen (Build-Schritt).
- Die JSON-Daten bleiben unverändert.

---

## DEC-032: Admin als Teil der Haupt-Pipeline

**Datum:** 2026-11-30
**Status:** Entschieden

**Kontext:** Der Admin (FastAPI-Backend) braucht die Haupt-Pipeline (Importer, Filter, Exporter). Ein separates Projekt (`admin/`) würde Path-Hacks (`sys.path.insert`) oder eine installierbare Haupt-Pipeline erfordern.

**Entscheidung:** Der Admin ist **Teil der Haupt-Pipeline** (`src/admin/`), mit den Web-Dependencies als **optionale** Dependencies (`[admin]`).

**Begründung:**
- **Eine venv** (die Haupt-venv + `pip install -e ".[admin]"`).
- **Kein Path-Hack** (der Admin importiert die Pipeline direkt).
- **Einfacher** (ein Projekt, eine venv).

**Konsequenzen:**
- `pyproject.toml`: `[project.optional-dependencies] admin = ["fastapi", "uvicorn"]`.
- Admin-Paket: `src/admin/`.
- Admin-UI: `admin-web/` (separates Svelte-Projekt, LAN-only).
- Start: `uvicorn admin.main:app --port 8001`.

---

## DEC-033: Admin-UI wird vom FastAPI-Backend ausgeliefert

**Datum:** 2026-12-01
**Status:** Entschieden

**Kontext:** Die Admin-UI (`admin-web/`) ist ein separates Svelte-Projekt. Im Dev-Betrieb läuft sie auf Port 5174 (Vite) und ruft das Backend auf Port 8001 direkt auf (CORS). Im Produktivbetrieb muss sie von irgendwo ausgeliefert werden.

**Entscheidung:** Das FastAPI-Backend liefert `admin-web/dist/` als statische Dateien unter `/` aus (`StaticFiles`-Mount in `src/admin/main.py`). Die API bleibt unter `/api/*`.

**Begründung:**
- Ein Dienst, eine Origin → kein CORS in Produktion.
- Minimaler Eingriff (kein nginx-Vhost, kein Cert).
- Passt zum LAN-only-Charakter des Admins.
- Späterer Wechsel zu nginx (A2a) ist ein reiner Infrastruktur-Schritt.

**Konsequenzen:**
- `admin-web/src/lib/api.js` nutzt im Dev-Betrieb `http://localhost:8001`, in Produktion relative Pfade (`""`).
- `deploy.sh` baut `admin-web/` mit.
- Admin erreichbar unter `http://otterpi:8001/`.
- HTTPS/externer Zugriff erfordert später einen nginx-Reverse-Proxy (A2a).

---

## DEC-034: Release-Symlink zeigt auf das öffentliche Datenverzeichnis

**Datum:** 2026-12-01
**Status:** Entschieden

**Kontext:** Der Admin verwaltete Releases unter `build/releases/` und legte den Symlink `build/current` an. Die öffentliche Seite liest ihre Daten aber aus `/var/www/hopfgarten/data`. Der „Aktivieren“-Button im Admin hatte damit keine Wirkung auf die öffentliche Seite.

**Entscheidung:** `activate_release` schreibt den Symlink nach `/var/www/hopfgarten/data` (konfigurierbar via Env-Variable `OFB_PUBLIC_DATA_LINK`). `prune_releases` löscht nie das aktive Release. Die Symlink-Ersetzung erfolgt atomar (`tmp` + `os.replace`).

**Konsequenzen:**
- „Aktivieren“ im Admin schaltet die öffentliche Seite sofort um.
- Rollback funktioniert über den Admin.
- `OFB_PUBLIC_DATA_LINK` erlaubt abweichende nginx-Roots ohne Code-Change.

---

## DEC-035: Icon-System (Lucide + Custom-SVGs)

**Datum:** 2026-12-01
**Status:** Entschieden

**Kontext:** Die öffentliche App braucht Icons für Ereignisse (Geburt, Taufe, Heirat, Tod, Begräbnis, Beruf, Wohnort), Geschlecht und Quellen. Ein einheitliches Set ist wichtig für die visuelle Konsistenz.

**Entscheidung:** Zentrale `Icon.svelte`-Komponente mit:
- **Lucide** (MIT, Inline-SVG) für die meisten Icons (Person, Geschlecht, Taufe, Begräbnis, Beruf, Wohnort, Quelle, Ort, Datum).
- **Custom-SVGs** im Lucide-Stil (gleiche Strichstärke, `currentColor`) für Heirat (Doppelringe), unverheiratet (getrennte Ringe), Geburt (Stern + Sparkle), Tod (lateinisches Kreuz, stroke 2.5).

**Begründung:**
- Einheitlicher Stil (Strichstärke, Farbe).
- Keine Runtime-Dependency (SVG inline).
- Zentrale Änderbarkeit (eine Datei).
- Genealogische Symbole (Doppelringe, Kreuz) sind in Lucide nicht vorhanden.

**Konsequenzen:**
- `web/src/lib/Icon.svelte` (öffentliche App) und `admin-web/src/lib/Icon.svelte` (Admin, Kopie).
- Icons erben `currentColor` (Akzentfarbe in Überschriften, Textfarbe im Fließtext).
- `vertical-align: -0.15em` für optische Zentrierung.

---

## DEC-036: D3.js als Visualisierungsbibliothek

**Datum:** 2026-12-02
**Status:** Entschieden

**Kontext:** Die Visualisierung (Stammbaum, Familiennetz, Paten, Trauzeugen, Multi-Layer) braucht eine Bibliothek. Kandidaten: Topola (GEDCOM-Viewer), Cytoscape.js (Graph), D3.js (Baukasten).

**Entscheidung:** **D3.js** (v7).

**Begründung:**
- **Ein Tool für beides:** Tree (Tidy Tree) und Netzwerk (Force-Directed).
- **Multi-Layer:** Kanten farblich/gestrichelt unterscheidbar (Paten, Trauzeugen).
- **JSON:** arbeitet direkt mit `graph.json` (kein GEDCOM-Umweg).
- **Flexibel:** volle Kontrolle über Layout und Styling.
- **Interaktiv:** Zoom, Pan, Drag, Klick.

**Konsequenzen:**
- `d3` als Dependency in `web/package.json`.
- `Explore.svelte` + `TreeView.svelte` (später `NetworkView.svelte`).
- Topola bleibt als Referenz (Demo), wird nicht eingebunden.

---

## DEC-037: Visualisierungs-Architektur (Explore + TreeView)

**Datum:** 2026-12-02
**Status:** Entschieden

**Kontext:** Die Visualisierung umfasst mehrere Modi (Stammbaum, Familiennetz, Paten, Trauzeugen, Alles, 3D). Eine einzige große Komponente würde unübersichtlich.

**Entscheidung:** **`Explore.svelte` als Shell** (Modus-Auswahl, Slider, Daten laden) + **eigene Komponenten pro Modus** (`TreeView.svelte`, später `NetworkView.svelte`, `CoupleTreeView.svelte`, `Network3D.svelte`).

**Begründung:**
- Jede Ansicht ist eine eigene Datei (überschaubar).
- `Explore.svelte` bleibt schlank (nur Shell + Daten).
- Neue Modi = neue Datei, kein Wachstum der Shell.

**Konsequenzen:**
- `Explore.svelte` lädt `graph.json` und reicht es an die Modus-Komponenten weiter.
- `TreeView.svelte` enthält den Stammbaum (Daten + D3-Rendering).
- Spätere Modi als eigene Komponenten.

---

## DEC-038: Geschlechtsfarben

**Datum:** 2026-12-02
**Status:** Entschieden

**Kontext:** Namen sollen nach Geschlecht unterscheidbar sein (visuelle Orientierung).

**Entscheidung:** Namen werden nach Geschlecht gefärbt:
- **männlich:** hellblau (`#4a90d9`)
- **weiblich:** rosa (`#d97a9e`)
- **unbekannt:** normale Textfarbe

**Quelle:** `web/src/lib/persons.js` (Store mit `{ sex, birth_year, death_year }`, geladen aus `index.json`).

**Begründung:**
- Dezente visuelle Unterscheidung (keine Symbole nötig).
- Eine Quelle (`persons.js`) für alle Ansichten.
- Reaktiv via `$persons` (Svelte 5).

**Konsequenzen:**
- `sex` im Index-JSON (Exporter).
- `persons.js` als Single Source of Truth (Geschlecht + Jahre).
- `sexClass(uid)` in den Views.

---

## DEC-039: Linien-Baum mit Optionen statt Paar-Baum

**Datum:** 2026-12-02
**Status:** Entschieden

**Kontext:** Der Paar-Baum (`CoupleTreeView.svelte`) zeigt Person + Ehepartner + Kinder + Vorfahren der Ehepartner. Bei vielen Kindern wird er sehr breit und stößt an die Grenzen der Darstellbarkeit (Tidy-Tree).

**Entscheidung:** Fokus auf den **Linien-Baum** (`TreeView.svelte`) mit **zu-/abschaltbaren Optionen**:
- Geschwister einblenden
- Partner einblenden
- Vorfahren der Partner
- (weitere nach Bedarf)

Der Paar-Baum bleibt vorerst als experimenteller Modus (später entfernen oder umbauen).

**Begründung:**
- Der Linien-Baum (Hourglass) ist übersichtlicher.
- Optionen erlauben schrittweise Erweiterung.
- Wiederverwendung der bestehenden Infrastruktur (Zoom, Pan, Slider, Kollisionsvermeidung).

**Konsequenzen:**
- `TreeView.svelte` bekommt Schalter für die Optionen.
- `CoupleTreeView.svelte` bleibt (experimentell), wird nicht weiterentwickelt.
- Später: Paar-Baum entfernen oder umbauen.

**Umsetzungsskizze:**

1. **Geschwister einblenden** (`showSiblings`):
   - Daten: `treeData`/`ancestorData` um `siblings` erweitern (Geschwister = andere Kinder derselben Eltern).
   - Layout: Geschwister neben der Person (oder unter den Eltern).
   - Schalter: `showSiblings` in `Explore.svelte`, an `TreeView.svelte` durchreichen.

2. **Partner einblenden** (`showPartners`):
   - Daten: `treeData`/`ancestorData` um `spouse` + `marriage` erweitern.
   - Layout: Ehepartner neben der Person (mit Heirats-Box), mehr Abstand (`nodeSize` breiter).
   - Schalter: `showPartners`.

3. **Vorfahren der Partner** (`showSpouseAncestors`):
   - Daten: `spouseAncestors` (wie im Paar-Baum).
   - Layout: Vorfahren über dem Ehepartner.
   - Schalter: `showSpouseAncestors`.

**Reihenfolge:** 1 → 2 → 3 (jeweils Schalter + Daten + Layout).

---

## DEC-040: Inseln + Paten/Trauzeugen-Netzwerke (Vision)

**Datum:** 2026-12-03
**Status:** Vision (langfristig)

**Kontext:** Das OFB soll nicht nur Blutsverwandtschaft zeigen, sondern die **soziale Struktur** des Ortes (Paten, Trauzeugen). Bei 15.000 Personen ist eine Vollansicht unübersichtlich.

**Vision:** Alle Familien/Inseln des Ortes als „Wolken" darstellen, dann die Paten/Trauzeugen-Netzwerke darauf togglen, um zu sehen, wie die Inseln verbunden sind.

**Mapping:**
- **Wolken (Inseln):** zusammenhängende Komponenten des Familien-Graphen (Personen, die über Familien verbunden sind).
- **Kanten:** Paten- und Trauzeugen-Beziehungen **zwischen** den Inseln.
- **Toggle:** Paten/Trauzeugen ein-/ausblenden.

**Lösungsansätze:**

1. **2D (D3 Force mit Clustering):**
   - Jede Insel als Cluster (Knoten gruppiert).
   - Kanten zwischen Clustern (Paten/Trauzeugen).
   - Oder Meta-Graph: Inseln als Knoten, Paten/Trauzeugen als Kanten.

2. **3D (Three.js):**
   - Cluster als „Wolken" (Kugeln).
   - Kanten als Linien.
   - Kamera schwebt drumherum (Orbit, Zoom, Pan).
   - „Geschwister-Dimension" (z-Achse) für Geschwister/Partner.

3. **Daten:**
   - `graph.json` hat `relations` (godparent, witness).
   - Inseln aus Familien ableiten (connected components).

**Warum stark:**
- Soziale Struktur statt nur Blutsverwandtschaft.
- Inseln als Cluster lösen das Platzproblem (nicht 15.000 Personen, sondern ~50–100 Inseln).
- Toggle macht es explorativ (erst Inseln, dann Paten, dann Trauzeugen).
- **Einzoombar:** Jede Insel/Wolke lässt sich vergrößern, um dort die **Blutsverwandtschaft** zu explorieren (Detailansicht).

**Einordnung:** Langfristig (nach Linien-Baum + Toggles). Nordstern für die „Genealogy Presentation Engine" (Phase 6).

**Konsequenzen:**
- Später: Insel-Berechnung (connected components), Cluster-Layout, Toggle.
- Daten: `relations` bereits vorhanden.

---

## DEC-041: Scheidung (`DIV`) als Familien-Ereignis

**Datum:** 2026-12-03
**Status:** Entschieden

**Kontext:** GEDCOM enthält `DIV` (Scheidung) als Standard-Ereignis unter `FAM`, strukturell wie `MARR`. In den Daten (z. B. `Ahnenblatt_Familie_Hering.ged`, Familie F2) tritt `DIV` mit `DATE` auf; `PLAC` und `SOUR` sind möglich, Trauzeugen (`_ASSO`/`_WITN`) eher nicht.

**Entscheidung:** `DIV` wird wie `MARR` behandelt:
- Neuer `EventType.DIVORCE = "DIV"`.
- Importer: `DIV` in `KNOWN_TAGS`; in `_import_family_events` wird ein `Event(type=DIVORCE)` angelegt, beide Partner als `participants`, `event.families` = Familie, `family.events` enthält die Event-ID (nicht `family.marriage`).
- `DATE`, `PLAC`, `SOUR`, `NOTE`, `ADDR`, `AGE`, `CAUS` werden über `_build_event` generisch übernommen.
- `SOUR` unter `DIV` wird in `_import_family_citations` als `SourceCitation` importiert (wie `MARR`).
- `_ASSO`/`_WITN` unter `DIV` werden **nicht** als Trauzeugen-Relation importiert (bleiben in `RawData`).
- Web: `EVENT_TYPE_LABELS["DIV"] = "Scheidung"`, Scheidungs-Icon (`divorce`, zwei Ringe + Schrägstrich) in `Icon.svelte` (öffentlich + Admin), Anzeige auf Familien- und Personenseite.

**Begründung:**
- `DIV` ist ein Standard-GEDCOM-Ereignis, keine Ahnenblatt-Erweiterung.
- Strukturell identisch zu `MARR` (Familien-Ereignis mit Datum/Ort/Quelle).
- Keine Sonderbehandlung nötig; `_build_event` deckt alle Kinder ab.
- Trauzeugen bei Scheidungen sind in den Daten nicht vorhanden und fachlich unüblich → YAGNI.

**Konsequenzen:**
- `EventType.DIVORCE` neu.
- `DIV` erscheint in `family.events` und `person.events` (beide Partner).
- Anzeige auf Familien- und Personenseite mit eigenem Icon.
- `DIV` verschwindet aus „Unbekannte Tags".
- Tests: `test_import_divorce`, `test_import_divorce_with_place_and_source`.

---

## DEC-042: Multilayer-Ansicht (Verwandtschaft + soziale Beziehungen)

**Datum:** 2026-12-03 (überarbeitet 2026-12-04)
**Status:** Entschieden

**Kontext:** Neben dem Linien-Baum (DEC-039) sollen soziale Beziehungen (Paten, Trauzeugen) und das erweiterte Verwandtschaftsnetz (2-Hop) explorierbar werden. Der Paar-Baum (DEC-039) ist experimentell und wird nicht weiterentwickelt.

**Entscheidung:** Eine gemeinsame Force-Directed-Ansicht (`MultilayerView.svelte`) als Modus in `Explore.svelte`:
- **Verwandtschaft** (Datenquelle `graph.json` → `families`): Partner, Eltern-Kind, Geschwister.
- **Sozial** (Datenquelle `graph.json` → `relations`): Paten, Trauzeugen.
- BFS-Tiefe 1–10. Toggles für alle fünf Kantentypen.
- Pfeilspitzen: Eltern → Kind, Pate → Patenkind, Trauzeuge → Paar.
- **Sidepanel** (rechts, schwebend): Klick auf einen Knoten zeigt Personendetails (Name, Alter, Geschlecht, Religion, Ereignisse, Namensvarianten, Paten, Patenkinder, Trauzeugen, „Trauzeuge bei"), Link zur Personenseite (neuer Tab), X zum Schließen. Doppelklick/Rechtsklick = Re-Root.

**Gemeinsame Steuerung** (in `Explore.svelte`, schwebendes Setup-Panel):
- Physik-Slider: Dämpfung (`velocityDecay`), Abkühlung (`alphaDecay`), Abstoßung (`charge`), Federlänge (`link.distance`), Knotenabstand (`collide.radius`).
- Clustering: Familie (Geburt/Ehe), Generation (genealogisch, mit Propagation über Partner/Paten/Trauzeugen), Graph-Tiefe (BFS-Distanz), Verwandtschaftsgrad (Eltern-Kind-Distanz, nur hoch zu gemeinsamen Vorfahren), Nachname, Geschlecht, Geburts-/Sterbeort, Anzahl Kinder, Anzahl Patenkinder, Geburtsjahrzehnt, Geburtsjahrhundert. Mit Cluster-Stärke und Cluster-Radius (`forceX`/`forceY`).
- Pin-on-Drag: Knoten bleiben nach dem Ziehen an ihrer Position.
- „Pins lösen"-Button, Reset-Button (↺).
- Kraft-Skalierung nach Containergröße (`Math.min(width, height) / 800`).
- Personen-Icon als Platzhalter in den Knoten (Fotos später). Fokus-Knoten: Füllung `#c9a87c`, Icon weiß.
- „Dunkle Füllung"-Switch, Sichtbarkeit, Linienstärke, Hintergrund-Transparenz.
- Statistik-Zeile (Personen, Partner, Eltern-Kind, Geschwister, Paten, Trauzeugen).

**Begründung:**
- Eine Ansicht statt zwei = weniger Code, ein gemeinsames Physik-/Cluster-Modell.
- Die soziale Ebene ist additiv (Toggles), die Verwandtschaft bleibt unverändert.
- Multilayer ist der inhaltliche Schritt Richtung 3D.

**Konsequenzen:**
- `MultilayerView.svelte` (aus `KinshipView.svelte` hervorgegangen).
- `NetworkView.svelte` entfernt (redundant).
- `Explore.svelte` hat drei Modi: Linie, Paare, Multilayer.
- Der Paar-Baum bleibt vorerst, wird aber nicht weiterentwickelt.