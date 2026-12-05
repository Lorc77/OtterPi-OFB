# Projektstatus

**Stand:** v0.13.0
**Letzte Aktualisierung:** 05.12.2026

---

## 1. Aktueller Stand

| Bereich | Status |
|---|---|
| Konzept & Architektur | ✅ Abgeschlossen |
| Datenanalyse (echte Datei) | ✅ Abgeschlossen |
| Datenmodell (`src/models/`) | ✅ Abgeschlossen |
| GEDCOM-Parser | ✅ Abgeschlossen |
| GEDCOM-Importer | ✅ Abgeschlossen |
| Stabile IDs (`Person.uid`, DEC-025) | ✅ Implementiert |
| Datenschutzfilter (DEC-021–024) | ✅ Implementiert |
| JSON-Exporter (DEC-027) | ✅ Implementiert |
| Trauzeugen (DEC-028) | ✅ Implementiert |
| Importbericht | ✅ Implementiert |
| Web-Schicht (Svelte, DEC-029) | ✅ Karten, Icons, Quellen, Notizen, Startseite, A–Z |
| Icon-System (DEC-035) | ✅ Implementiert |
| Geschlechtsfarben | ✅ Implementiert |
| Religion + Taufreligion | ✅ Implementiert |
| Familien-Quellen | ✅ Implementiert |
| Freitext-Quellen (`source_freetext`) | ✅ Implementiert |
| Scheidung (`DIV`) | ✅ Implementiert |
| Multilayer-Ansicht (Verwandtschaft + Paten/Trauzeugen) | ✅ Implementiert |
| Linienbaum mit Doppelboxen (Staffelung, Drag, Sidepanel) | ✅ Implementiert |
| Sidepanel (Personendetails) | ✅ Implementiert |
| Physik-Slider + Clustering | ✅ Implementiert |
| Schwebendes Setup-Panel | ✅ Implementiert |
| Admin-Backend (FastAPI, DEC-030/032) | ✅ Implementiert |
| Admin-UI (Svelte) | ✅ Implementiert (4 Tabs) |
| Admin-UI-Auslieferung (DEC-033) | ✅ Implementiert |
| Release-Symlink (DEC-034) | ✅ Implementiert |
| Dokumentation | ✅ Aktualisiert (v0.7.0) |

**Gesamt: 217/217 Tests bestanden.**

---

## 2. Import-Ergebnisse (Referenzdatei)

**Datei:** `data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

| Kennzahl | Wert |
|---|---|
| Personen | 547 |
| Familien | 148 |
| Ereignisse | 1.549 |
| Quellen | 19 |
| Orte | 23 |
| Strukturierte Patenbeziehungen | 166 |
| _GODP-Freitexte | 39 |
| Quellenzuordnungen | 1.609 |
| SOUR-Knoten ohne Quellen-ID | 237 |
| Parser-Fehler | 0 |
| Validierungsfehler | 0 |
| Unbekannte Tags | 8 (als Warnungen) |
| Importstatus | MIT WARNUNGEN |

---

## 3. Offene Bugs

Keine.

---

## 4. Nächste Schritte

### Kurzfristig
1. ⏳ Styling (öffentliche App + Admin)
2. ⏳ Deployment (nginx, otterpi)

### Mittelfristig
3. ⏳ 2D-Visualisierung (Topola)
4. ⏳ Netzwerke (Paten, Trauzeugen)
5. ⏳ SEO-Entscheidung (SPA vs. Hybrid)

### Langfristig
6. ⏳ 3D-Visualisierung (Treemich)
7. ⏳ Private Familienstammbaum
8. ⏳ Medienverwaltung

---

## 5. Laufzeitumgebung

| System | OS | Python |
|---|---|---|
| Entwicklung (lokal) | Windows | 3.13.15 |
| Produktion (otterpi) | Debian 13 (trixie) | 3.13.5 |

`requires-python = ">=3.11"` – der Code nutzt keine 3.13-spezifischen Features.

---

## 6. Aktuelle Arbeit (v0.8.1)

### Linien-Baum
- **Datei:** `web/src/views/TreeView.svelte`
- **Shell:** `web/src/views/Explore.svelte`
- ✅ Hourglass (Vorfahren + Nachfahren)
- ✅ Zoom/Pan, Slider (2–10 Generationen)
- ✅ Kollisionsvermeidung (Force-Simulation)
- ✅ Root hervorgehoben
- ⏳ **Geplant:** Toggles für Geschwister, Partner, Vorfahren der Partner

### Paar-Baum
- **Datei:** `web/src/views/CoupleTreeView.svelte`
- ⚠️ **Experimentell** – nicht weiterentwickeln
- Probleme: zu breit bei vielen Kindern, Überlappungen
- Später: entfernen oder umbauen (DEC-039)

### Relevante Dateien
- `web/src/views/Explore.svelte` (Shell: Modus-Auswahl, Slider)
- `web/src/views/TreeView.svelte` (Linien-Baum)
- `web/src/views/CoupleTreeView.svelte` (Paar-Baum, experimentell)
- `web/src/lib/persons.js` (Geschlecht + Jahre)
- `web/src/lib/router.js` (Route `/explore/<uid>`)
- `web/src/App.svelte` (Route-Mapping)
- `web/src/app.css` (Styles)

### Nächste Schritte
1. Linien-Baum: Toggles (Geschwister, Partner, Vorfahren der Partner)
2. Paar-Baum: Entscheidung (entfernen/umbauen)

## 7. Verweise

- **Entscheidungen:** `DECISIONS.md`
- **Einstieg:** `../README.md`
- **Roadmap:** `ROADMAP.md`
- **Historische Dokumentation:** `legacy/` (u. a. `KONZEPT.md`, `ARCHITEKTUR.md`, `POC.md`, `RESSOURCEN.md`, `DATENANALYSE.md`, `IMPORTVERTRAG.md`, `MODELLBESCHREIBUNG.md`, `ENTWICKLUNGSSTATUS.md`, `IMPORT_IMPLEMENTIERUNG.md`)
