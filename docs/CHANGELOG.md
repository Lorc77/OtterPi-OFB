# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).
Versionierung folgt [Semantic Versioning](https://semver.org/lang/de/).

---

## [Unreleased]

---

## [0.13.0] – 2026-12-05

### Hinzugefügt
- Linienbaum (`TreeView`) neu aufgebaut: Doppelboxen für Paare, Singleboxen für Einzelpersonen.
- Stabile Seitenordnung (M links, F rechts), unabhängig vom Fokus.
- Zweizeilige Namen (Vorname / Nachname) mit automatischer Schriftverkleinerung bei Überlauf.
- Heiratsschild als Chip im unteren Drittel der Doppelbox.
- Naht zwischen den Hälften als graue Punktlinie.
- Staffelung auf Blattebene: breite Geschwisterreihen werden eng gepackt und versetzt.
- Pin-on-Drag für alle Knoten außer dem Fokus, „Pins lösen" im Setup-Panel.
- Sidepanel im Linienbaum (Klick auf eine Hälfte).
- Kinder chronologisch nach Geburtsjahr.
- Lebensspanne mit Fallback auf Taufe/Begräbnis.

### Geändert
- Linksklick öffnet überall das Sidepanel; Rechtsklick wechselt den Fokus.
- Doppelklick-Re-Root entfernt (Linienbaum und Multilayer).
- Zoom/Pan bleibt beim Neuaufbau erhalten (Linienbaum und Multilayer).
- `pyproject.toml`: Version 0.13.0.

### Tests
- 217 Tests (unverändert; Frontend-only).

---

## [0.12.1] – 2026-12-04

### Hinzugefügt
- Cluster „Generation" (genealogisch): Fokus = 0, Eltern = −1, Großeltern = −2, Kinder = +1, Enkel = +2. Geschwister und Cousins = 0. Partner, Paten und Trauzeugen werden in die Generation ihrer Bezugsperson propagiert.
- Cluster „Graph-Tiefe" (BFS-Distanz vom Fokus, vorher „Generation").
- Cluster „Verwandtschaftsgrad" (Distanz über Eltern-Kind-Kanten, nur hoch zu gemeinsamen Vorfahren, dann runter).

### Geändert
- Fokus-Knoten: Füllung `#c9a87c` (mittleres Braun), Icon weiß.
- `pyproject.toml`: Version 0.12.1.

### Tests
- 217 Tests (unverändert; Frontend-only).

---

## [0.12.0] – 2026-12-04

### Hinzugefügt
- Sidepanel in der Multilayer-Ansicht: Klick auf einen Knoten zeigt Name, Alter, Geschlecht, Religion, Ereignisse (mit Icons und lesbaren Daten), Namensvarianten, Paten, Patenkinder, Trauzeugen und „Trauzeuge bei" (Familienname). Link zur Personenseite (neuer Tab), X zum Schließen.
- Physik-Slider: Dämpfung, Abkühlung, Abstoßung, Federlänge, Knotenabstand.
- Clustering: Familie (Geburt/Ehe), Generation, Nachname, Geschlecht, Geburts-/Sterbeort, Anzahl Kinder, Anzahl Patenkinder, Geburtsjahrzehnt, Geburtsjahrhundert. Mit Cluster-Stärke und Cluster-Radius.
- Pin-on-Drag: Knoten bleiben nach dem Ziehen an ihrer Position.
- „Pins lösen"-Button.
- Reset-Button (↺) für Cluster-, Physik- und Darstellungs-Slider.
- Kraft-Skalierung nach Containergröße.
- Personen-Icon als Platzhalter in den Knoten (Fokus-Kreis größer).
- „Dunkle Füllung"-Switch (Fokus bleibt hell).
- Sichtbarkeits- und Linienstärke-Slider.
- Hintergrund-Transparenz-Slider (wird beim Verlassen zurückgesetzt).
- Statistik-Zeile (Personen, Partner, Eltern-Kind, Geschwister, Paten, Trauzeugen), aktualisiert sich mit Tiefe/Toggles.
- Schwebendes Setup-Panel (⚙), Modus-Tabs und Sidepanel.
- Legende mit Pfeilrichtung (Eltern → Kind, Pate → Täufling, Trauzeuge → Paar).
- Partner-Linien in Rot (statt Braun).

### Geändert
- Setup-Panel neu strukturiert (Tiefe, Toggles mit Legende, Cluster, Physik, Darstellung, Hintergrund).
- `pyproject.toml`: Version 0.12.0.

### Tests
- 217 Tests (unverändert; Frontend-only).

---

## [0.11.0] – 2026-12-04

### Hinzugefügt
- Multilayer-Ansicht (`MultilayerView.svelte`): Verwandtschaft (Partner, Eltern-Kind, Geschwister) **und** soziale Beziehungen (Paten, Trauzeugen) in einem Force-Directed-Graph.
  - Toggles für alle fünf Kantentypen.
  - Eltern-Kind-Toggle ergänzt.
- Clustering nach Geburtsort und Sterbeort.
- Cluster-Radius-Slider (0.2–1.0).
- Personen-Icon als Platzhalter in den Knoten (Fokus-Kreis größer).
- Verwandtschafts-Tiefe 1–5.

### Geändert
- `KinshipView.svelte` → `MultilayerView.svelte` (umbenannt, um soziale Kanten erweitert).
- `NetworkView.svelte` entfernt (durch Multilayer-Ansicht ersetzt).
- `pyproject.toml`: Version 0.11.0.

### Tests
- 217 Tests (unverändert; Frontend-only).

---

## [0.10.0] – 2026-12-03

### Hinzugefügt
- Netzwerk-Ansicht (`NetworkView.svelte`): Paten und Trauzeugen als Force-Directed-Graph.
  - Tiefe 1–5 (BFS), Toggles für Paten/Trauzeugen.
  - Pfeilspitzen am Patenkind bzw. Paar, Legende.
- Verwandtschafts-Ansicht (`KinshipView.svelte`): Partner, Eltern-Kind, Geschwister als Force-Directed-Graph.
  - Tiefe 1–3 (BFS), Toggles für Partner/Geschwister.
  - Pfeilspitzen an Eltern-Kind-Kanten, Legende.
- Physik-Slider (Netzwerk + Verwandtschaft): Dämpfung, Abkühlung, Abstoßung, Federlänge, Knotenabstand.
- Clustering: nach Geschlecht, Nachname, Geburtsjahrzehnt, Familie (Geburt), Familie (Ehe), mit Cluster-Stärke.
- Pin-on-Drag: Knoten bleiben nach dem Ziehen an ihrer Position.
- „Pins lösen"-Button.
- Kraft-Skalierung nach Containergröße (gleiche Dichte auf allen Bildschirmen).

### Geändert
- `pyproject.toml`: Version 0.10.0.

### Tests
- 217 Tests (unverändert; die neuen Features sind Frontend-only).

---

## [0.9.1] – 2026-12-03

### Hinzugefügt
- Scheidung (`DIV`) wird als `Event(type=DIVORCE)` importiert und der Familie zugeordnet:
  - Modell: `EventType.DIVORCE = "DIV"`.
  - Importer: `DIV` in `KNOWN_TAGS`, Behandlung in `_import_family_events` (wie `MARR`, aber in `family.events`), `SOUR` unter `DIV` als Citation in `_import_family_citations`.
  - Web: `EVENT_TYPE_LABELS["DIV"] = "Scheidung"`, Scheidungs-Icon (`divorce`, zwei Ringe + Schrägstrich) in `Icon.svelte` (öffentlich + Admin), Anzeige auf Familien- und Personenseite.
  - Admin: `divorce` in der Icon-Übersicht (`System.svelte`).

### Geändert
- `pyproject.toml`: Version 0.9.1.

### Tests
- 217 Tests (vorher 215): +2 für `DIV` (Basis + mit `PLAC`/`SOUR`).

---

## [0.9.0] – 2026-12-03

### Hinzugefügt
- Freitext-Quellen (`SOUR` ohne `@ID@`) werden importiert, exportiert und angezeigt:
  - Modell: `Person.source_freetext`, `Family.source_freetext`, `Event.source_freetext`.
  - Importer: sammelt Freitext-`SOUR` auf Personen-, Familien- und Ereignisebene (inkl. `CONT`-Fortsetzungen).
  - Exporter: `source_freetext` in Personen-/Familien-/Ereignis-JSON + neue Datei `source_freetext.json` (Lookup-Tabelle mit `label`, `target_uid`, `sex`).
  - Web: Block „Quellen (Freitext)" auf Personen-, Familien- und Quellen-Seite; strukturierte Quellen bleiben priorisiert.
- `web/src/lib/data.js`: `loadSourceFreetext()`.

### Geändert
- `pyproject.toml`: Version 0.9.0.

### Tests
- 215 Tests (vorher 204): +11 für Freitext-Quellen (Importer 6, Exporter 5).

---

## [0.8.3] – 2026-12-03

### Behoben
- Importer: `PLAC` ohne (auflösbare) `_LOC`-Referenz erzeugt jetzt einen Text-Ort (`PLAC:<name>`) statt den Ort zu verwerfen. Behebt fehlende Orte bei Exporten ohne Ahnenblatt-Ortsverwaltung (z. B. `Ahnenblatt_Familie_Hering.ged`: 70 Orte statt 1).
- Importer: `_STAT` in `KNOWN_TAGS` aufgenommen – wird nicht mehr doppelt als unbekannter Tag und als `special_family_warning` gemeldet.
- Importer: `CORP`, `FILE`, `_HOME`, `_NAVI`, `_NAVM` in `KNOWN_TAGS` aufgenommen (bekannt, aber nicht normalisiert; bleiben in `RawData`).

### Geändert
- `tools/import_gedcom_report.py`: Berichtsdatei enthält jetzt den Input-Dateinamen (`import_report_<basename>.txt`) statt immer `import_report.txt`.
- `pyproject.toml`: Version 0.8.3.

### Tests
- 204 Tests (davon 6 neu für den Place-Fallback: ohne `_LOC`, Dedup, gültige `_LOC`, dangling `_LOC`, leerer `PLAC`, Hering-Integration).

---

## [0.8.2] – 2026-12-02

### Behoben
- Importer: `child_in` und `children` werden nach dem Import abgeglichen (fehlende `FAMC`/`CHIL`-Rückverweise werden ergänzt, mit Warnung). Behebt Validierungsfehler bei inkonsistenten GEDCOM-Daten (z. B. Familie F4 mit Kindern I11/I8 ohne `FAMC`).

### Geändert
- `pyproject.toml`: Version 0.8.2.

---

## [0.8.1] – 2026-12-02

### Hinzugefügt
- Paar-Baum (`CoupleTreeView.svelte`, Modus „Stammbaum (Paare)") – **experimentell**.
  - Person in der Mitte, Ehepartner links/rechts (abwechselnd).
  - Kinder unter der Person.
  - Vorfahren der Ehepartner (per Schalter).
  - Heirats-Boxen, geschwungene Linien, Zoom/Pan.

### Geändert
- `pyproject.toml`: Version 0.8.1.

### Dokumentation
- DEC-039: Linien-Baum mit Optionen statt Paar-Baum (neues Konzept).

---

## [0.8.0] – 2026-12-02

### Hinzugefügt
- Stammbaum-Ansicht (`/explore/<uid>`, `Explore.svelte` + `TreeView.svelte`).
  - Hourglass (Vorfahren oben, Nachfahren unten).
  - D3 (Tidy Tree + Force-Simulation für Kollisionsvermeidung).
  - Zoom/Pan (Mausrad + Ziehen).
  - Klick auf Person → re-center (neuer Root).
  - Slider für Generationen (2–10).
  - Dynamische Größe (Bildschirmbreite + -höhe).
  - Root-Box hervorgehoben (Pastell-Beige).
  - Boxen mit Name + Lebensdaten, Rahmenfarbe nach Geschlecht.
- Button „Stammbaum anzeigen" auf der Personenseite.

### Geändert
- `pyproject.toml`: Version 0.8.0.

---

## [0.7.4] – 2026-12-01

### Geändert
- Hintergrundbild von PNG (7 MB) auf WebP (~200–500 KB) optimiert.
- `pyproject.toml`: Version 0.7.4.

---

## [0.7.3] – 2026-12-01

### Hinzugefügt
- Hintergrundbild für öffentliche App und Admin (`web/public/background.png`, `admin-web/public/background.png`) mit hellem Overlay.
- Hintergrund-Nachweis in `Sources.svelte` (Karte „Hintergrund").

### Geändert
- `pyproject.toml`: Version 0.7.3.

---

## [0.7.2] – 2026-12-01

### Hinzugefügt
- Quellen-Seite: Karten, alphabetisch sortiert, Icon.
- Orte-Seite: Karten, alphabetisch sortiert, Icon, kompakte Meta-Zeile.
- `sex` im Index-JSON (Single Source of Truth für Geschlecht + Jahre).
- `persons.js`: Store mit `{ sex, birth_year, death_year }`, reaktiv via `$persons`.
- Lebensspanne hinter jedem Namen (Familie, Paten, Partner, Kinder).
- `lifespan`: CHR/BURI-Fallback (nur Ereignisse mit Jahr).

### Geändert
- Header-Tabs getauscht (Orte, Quellen).
- Geschlechtsfarben: reaktiv via `$persons` (robust).
- `pyproject.toml`: Version 0.7.2.

### Entfernt
- `web/src/lib/sexes.js` (durch `persons.js` ersetzt).

---

## [0.7.1] – 2026-12-01

### Hinzugefügt
- `uninstall.sh` (komplette Deinstallation: Service, nginx-Site, Zertifikat optional, Web-Root, Repo).

### Geändert
- `pyproject.toml`: Version 0.7.1.

---

## [0.7.0] – 2026-12-01

### Hinzugefügt
- Icon-System (`web/src/lib/Icon.svelte`): Lucide-Icons + Custom-SVGs (Heirat, unverheiratet, Geburt, Tod).
- Personenseite: Karten (Person, Namen, Ereignisse, Familie, Paten & Trauzeugen, Quellen, Notizen).
- Familienseite: Karten (Familie, Heirat, weitere Ereignisse, Partner, Kinder, Trauzeugen, Quellen, Notizen).
- Startseite: Willkommenstext, Suche, A–Z-Übersicht der Familiennamen.
- Neue Seiten: `/names/<letter>` (Familiennamen unter einem Buchstaben), `/name/<surname>` (Personen mit einem Familiennamen).
- Quellen-Qualität (QUAY) wird angezeigt (kursiv).
- Notizen werden angezeigt (Ereignis, Zitat, Familie, Heirat).
- „geschätzt"/„errechnet" werden inline neben dem Datum angezeigt (kursiv).
- Alter + Lebensdaten auf der Personenseite (mit `~` bei approximierten Daten).
- Ehen werden nummeriert (I., II., …) und chronologisch sortiert.
- Ereignisse werden chronologisch sortiert.
- Geschlechtsfarben: Namen in Blau (männlich) / Rosa (weiblich), sonst normale Textfarbe.
- Religion + Taufreligion (`person.religion_baptism`, nur wenn abweichend).
- Familien-Quellen (family-level citations) im JSON + Anzeige.
- Admin: Karten auf allen Seiten, Export-Button in Datenschutz integriert, Releases mit Metadaten (Personen, Familien, Jahre), Icon-Übersicht im System-Tab.
- Dev-freundliches „Aktivieren" (Kopie auf Windows, Symlink auf Linux).

### Geändert
- `deploy.sh`: konditionaler Deploy, Symlink-Recovery, Health-Checks.
- `pyproject.toml`: Version 0.7.0.

### Entfernt
- `admin-web/src/views/Export.svelte` (in Datenschutz integriert).

---

## [0.6.4] – 2026-12-01

### Behoben
- `deploy.sh`: Symlink `/var/www/hopfgarten/data` wird nach dem rsync automatisch wiederhergestellt, falls er fehlt oder defekt ist (setzt auf das neueste Release).

### Geändert
- `deploy.sh`: konditionaler Deploy – `pip install` nur bei geändertem `pyproject.toml`, `npm install` nur bei geändertem `package-lock.json` oder fehlendem `node_modules`.
- `pyproject.toml`: Version 0.6.4.

---

## [0.6.3] – 2026-12-01

### Behoben
- `deploy.sh`: `rsync --exclude data/` löschte den Symlink `/var/www/hopfgarten/data` (weil `data/` nur Verzeichnisse matcht, keine Symlinks). Jetzt `--exclude data` (ohne Slash).
- `deploy.sh`: Warnung, wenn `/var/www/hopfgarten/data` nach dem Deploy fehlt oder defekt ist.

### Geändert
- `deploy.sh`: `npm install` statt `npm ci` (schneller, inkrementell; `npm ci` nur bei Bedarf).
- `pyproject.toml`: Version 0.6.3.

---

## [0.6.2] – 2026-12-01

### Hinzugefügt
- GEDCOM-Upload im Admin (`POST /api/import/upload`, `UploadFile`). Datei wird temporär gespeichert, importiert und danach gelöscht.
- `python-multipart` als Admin-Dependency (für `UploadFile`).
- `deploy.sh`: Health-Check für die öffentliche Seite (`https://hopfgarten.makki.route64.de/`).

### Behoben
- `web/package-lock.json`: `cross-spawn` auf gepatchte Version (GHSA-ghv9-86vm-4v8m, `npm audit fix`).

### Geändert
- `pyproject.toml`: Version 0.6.2.

---

## [0.6.1] – 2026-12-01

### Behoben
- Admin-UI wird jetzt vom FastAPI-Backend ausgeliefert (`admin-web/dist` als Static-Mount in `src/admin/main.py`). Vorher war die UI im Produktivbetrieb nicht erreichbar.
- `admin-web/src/lib/api.js`: API-Base ist im Dev-Betrieb `http://localhost:8001`, in Produktion relativ (`""`). Vorher war `http://localhost:8001` hartkodiert und hätte im Browser auf den Client-Rechner gezeigt.
- `activate_release` schreibt den Symlink jetzt nach `/var/www/hopfgarten/data` (konfigurierbar via `OFB_PUBLIC_DATA_LINK`) statt nach `build/current`. Der „Aktivieren“-Button im Admin schaltet damit tatsächlich die öffentliche Seite um.
- `prune_releases` löscht nie das aktive Release.
- `activate_release` erzeugt den Symlink atomar (`tmp` + `os.replace`).

### Geändert
- `deploy.sh`: baut jetzt auch `admin-web/`, führt `pip install -e ".[admin]"` aus und nutzt `npm ci` statt `npm install`.
- `deploy.sh`: Health-Check nach dem Admin-Restart (`/api/health`).
- `admin/config.json` → `build/admin-config.json` (Ablage unter `build/`, ohnehin gitignored).
- `pyproject.toml`: Version 0.6.1.

---

## [0.6.0] – 2026-11-30

### Hinzugefügt
- `docs/DEPLOYMENT.md` (Deployment-Anleitung: erster Deploy, Updates, Rollback)
- `deploy.sh` (Deploy-Skript: pull, build, deploy, Admin neu starten)

### Geändert
- `pyproject.toml`: Version 0.6.0

---

## [0.5.0] – 2026-11-30

### Hinzugefügt
- Admin-Backend (`src/admin/`, FastAPI, DEC-030)
  - `POST /api/import` (GEDCOM importieren)
  - `POST /api/preview` (Datenschutz-Vorschau)
  - `POST /api/export` (JSON exportieren, neues Release)
  - `GET /api/releases` (Liste + aktives Release)
  - `POST /api/releases/<name>/activate` (Rollback)
  - `GET/PUT /api/config/max-releases` (max. Releases)
  - `GET /api/health` (Health-Check)
- Admin-UI (`admin-web/`, Svelte 5)
  - 5 Tabs: Import, Datenschutz, Export, Releases, System
  - Gemeinsame Filter-Konfiguration (Store)
- `admin-web/README.md` (Admin-UI-Guide)

### Geändert
- `pyproject.toml`: `[admin]`-Extra (FastAPI, uvicorn)
- `docs/WEB.md`: Admin-Architektur

---

## [0.4.0] – 2026-11-23

### Hinzugefügt
- Web-Schicht (`web/`, Svelte 5 + Vite, DEC-029)
  - Client-Router (`src/lib/router.js`)
  - Daten-Loader (`src/lib/data.js`)
  - Views: Home (Suche), Person, Family, NotFound
  - Token-basierte Suche (AND)
  - Personenseite: Namen, Ereignisse, Quellen, Orte, Paten, Trauzeugen
  - Familienseite: Partner, Kinder, Heirat, Trauzeugen
  - Header-Suche (`?q=`) auf Nicht-Startseiten
- DEC-029: Svelte 5 + Vite als Web-Framework
- DEC-030: FastAPI als Admin-Backend
- DEC-031: SEO-Strategie (SPA jetzt, Hybrid später)
- `web/README.md` (Entwickler-Guide)
- `docs/WEB.md` (Architektur)

### Geändert
- Exporter: `partner_uids`, `child_uids`, `partner_names`, `child_names`, `witness_uids`, `witness_names`, `godparent_uids`, `godchildren_uids`, `godparent_names`, `godchildren_names`
- `web/.gitignore`: `public/data/` (generiert)

---

## [0.3.0] – 2026-11-23

### Hinzugefügt
- Trauzeugen (DEC-028)
  - `RelationType.WITNESS`
  - `Relation.family_id` (Familie-Person-Beziehung)
  - `Relation.person_id` optional (None bei Familie-Person)
  - Importer: `_ASSO` unter `MARR` (strukturiert), `_WITN` (Freitext)
  - Export: `relations` mit `type: "witness"` + `family_id`
  - `families/<id>.json`: `witnesses`, `witnesses_freetext`
  - `persons/<uid>.json`: `witnesses` (Ehepartner), `witness_of` (Trauzeuge)

### Behoben
- `_godparent_data`/`_godparent_freetext` filtern nach `RelationType.GODPARENT` (Trauzeugen wurden fälschlich als Paten interpretiert)

### Tests
- 196 Tests (vorher 186): +10 für Trauzeugen (Import, Export, Pipeline, Abgrenzung zu Paten)

---

## [0.2.0] – 2026-11-23

### Hinzugefügt
- JSON-Exporter (`src/exporters/json_exporter.py`)
  - `graph.json` (Netzwerk: Personen, Familien, Beziehungen; konfigurierbar via `GraphExportConfig`)
  - `index.json` (Suchindex: uid, name, given, surname, birth_year, death_year, variants)
  - `places.json` (Orte mit GOV, Koordinaten, PLZ, Bundesland, Land, Notizen)
  - `sources.json` (Quellen)
  - `persons/<shard>/<uid>.json` (Personendetails: Namen, Ereignisse, Zitate, Paten, Freitext-Paten)
  - `families/<id>.json` (Familiendetails: Partner, Kinder, Heirat, Ereignisse, Notizen)
  - `redirects.json` (Alias-UID → primäre UID für Merge-Redirects)
  - Sharding nach UID-Präfix (konfigurierbar via `shard_length`)
- Datenschutzfilter (`src/filters/privacy.py`, DEC-021 bis DEC-024)
  - `PrivacyFilterConfig` mit 5 Parametern + `reference_year`
  - `PrivacyFilter.apply()` liefert `FilterResult` (excluded_persons/events/families + person_reasons)
  - Personen-Filter: `max_age_years`, `embargo_years`, `exclude_unknown_dates`
  - Ereignis-Filter: `exclude_events_with_excluded_person`
  - Familien-Filter: `exclude_families_with_excluded_person` (Modus `any`/`all`)
  - Ausschlussgründe pro Person (`person_reasons`) für Admin-Vorschau
- `Person.uid` als stabile Permalink-ID (aus `_UID`, DEC-025)
- `Person.uid_aliases` für Merge-Reste (alte UIDs, für Redirects)
- `ImportReport.special_uid_warnings` für Personen mit mehreren/fehlenden UIDs
- `validate_all` prüft `uid`-Eindeutigkeit bei Personen
- UID-Statistik im Importbericht (`tools/import_gedcom_report.py`)
- DEC-026: statische Vollpublikation statt inkrementeller Datenbank (Release-Rollback via Symlink)

### Geändert
- DEC-025 überarbeitet nach empirischer Verifikation: UID für Personen, `_GOV` für Orte; Familie/Quelle ohne stabile ID
- Importer liest `_UID` (erste UID vor dem ersten `NAME`) für Personen
- `Place.gov_id` dient als stabile Permalink-ID (kein neues Feld)
- Datenschutzfilter: BIRT→CHR und DEAT→BURI als Proxies; `exclude_unknown_dates` prüft auf bekanntes Datum (nicht auf Jahr)
- Importer setzt `Family.type = MARRIAGE` bei vorhandenem `MARR`-Event

### Tests
- 186 Tests (vorher 153): +33 für UID-Import, Aliase, Duplikat-Warnung, Validierung, Datenschutzfilter, JSON-Exporter

---

## [0.1.1] – 2026-11-20

### Hinzugefügt
- `Event.value` – OCCU-Text (z.B. "Pfarrer")
- `Event.address` – ADDR (z.B. "St. Vitus")
- `Event.age` – AGE (z.B. "STILLBORN")
- `Name.married_name` – Ehename (aus `_MARNM`)
- `Name.call_name` – Rufname (aus `_RUFNAME`)
- `OFBData.get_occupations_for_person()` – Convenience-Methode
- `ImportReport.special_family_warnings` – `_STAT`/`_MARR`/`_FREL`
- 22 neue Tests (153/153 gesamt)

### Geändert
- `OCCU` wird als `Event(type=OCCUPATION)` importiert (statt `Person.occupations`)
- `ADDR` wird als `Event.address` importiert (195 Events)
- `AGE` wird als `Event.age` importiert (11 Events)
- `TEXT` unter `DATA` wird als `SourceCitation.text` importiert (14 Citations)
- `_MARNM` wird als `Name.married_name` importiert (76 Personen)
- `_RUFNAME` wird als `Name.call_name` importiert (1 Person)
- `SOUR` unter `OCCU` wird als `SourceCitation` importiert (25 Citations)
- `_STAT`/`_MARR`/`_FREL` werden als `special_family_warnings` gemeldet (3 Warnungen)
- `Person.occupations` entfernt

### Behoben
- `ADDR` unter `CHR`/`DEAT` wurde nicht importiert (195)
- `OCCU`-Quellen gingen verloren (25)
- `DATA`/`TEXT` unter `SOUR` wurde nicht gefunden (14)
- `AGE` wurde nicht importiert (11)
- `_MARNM` wurde nicht importiert (76)
- `_RUFNAME` wurde nicht importiert (1)
- `_STAT`/`_MARR`/`_FREL` wurden nicht als Warnung gemeldet (3)

---

## [0.1.0] – 2026-11-20

### Hinzugefügt
- `DECISIONS.md` – Architecture Decision Records
- `STATUS.md` – aktueller Projektstatus
- `CHANGELOG.md` – diese Datei

### Geändert
- Dokumentation auf drei aktuelle Dateien reduziert (`README.md`, `STATUS.md`, `DECISIONS.md`)
- 10 historische Doku-Dateien mit Historisch-Header markiert

---

## [0.1.0] – 2026-11-20

### Hinzugefügt
- GEDCOM-Parser (`src/importers/gedcom_parser.py`)
- GEDCOM-5.5.1-Importer (`src/importers/gedcom551_importer.py`)
- Importbericht (`tools/import_gedcom_report.py`)
- Formatneutrales Datenmodell (`src/models/`)
- `pyproject.toml` mit Dev-Dependencies
- `ruff`-Konfiguration
- `pytest`-Konfiguration

### Geändert
- Alle Enums auf `StrEnum` umgestellt (Python 3.11+)
- `Person.occupations` entfernt (Berufe sind jetzt `Event(type=OCCUPATION)`)
- `Event` um `value`, `address`, `age` erweitert
- `Name` um `married_name`, `call_name` erweitert
- `SourceCitation.text` wird auch aus `DATA > TEXT` gefüllt
- `ImportReport` um `special_family_warnings` erweitert
- `OFBData` um `get_occupations_for_person()` erweitert
- `pytest.ini` entfernt (Konfiguration in `pyproject.toml`)
- Code mit `ruff format` und `ruff check --fix` bereinigt

### Behoben
- `NICK` wird nicht als eigener Name-Eintrag gespeichert (theoretisch, 0 Treffer in der Datei)
- `OCCU`-Quellen gehen verloren (23 von 27)
- `DATA`/`TEXT` unter `SOUR` wird nicht gefunden (14)
- `ADDR` unter `CHR`/`DEAT` wird nicht importiert (195)
- `AGE` wird nicht importiert (11)
- `_STAT`/`_MARR`/`_FREL` werden nicht als Warnung gemeldet (4)

### Entfernt
- `pytest.ini` (redundant zu `pyproject.toml`)

---

## [0.0.1] – 2026-05

### Hinzugefügt
- Konzept und Architektur dokumentiert
- Datenanalyse der echten GEDCOM-Datei
- Formatentscheidung: GEDCOM 5.5.1
- Importvertrag
- Modellbeschreibung
- POC-Dokumentation
- Roadmap
- Ressourcen-Übersicht