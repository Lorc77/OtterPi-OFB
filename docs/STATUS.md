# Projektstatus

**Stand:** v0.3.0
**Letzte Aktualisierung:** 23.11.2026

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
| Dokumentation | ✅ Aktualisiert (v0.3.0) |
| Weboberfläche | ⏳ Noch nicht begonnen |

**Gesamt: 196/196 Tests bestanden.**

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
1. ⏳ Web-Oberfläche (Suche, Personenseiten, Familienansicht)
2. ⏳ SEO-Entscheidung (SPA vs. vorgerendertes HTML)

### Mittelfristig
3. ⏳ 2D-Visualisierung (Topola)
4. ⏳ Strukturierte Suche (`surname_variants`, `sex`, `place`)

### Langfristig
5. ⏳ 3D-Visualisierung (Treemich)
6. ⏳ Private Familienstammbaum
7. ⏳ Medienverwaltung

---

## 5. Laufzeitumgebung

| System | OS | Python |
|---|---|---|
| Entwicklung (lokal) | Windows | 3.13.15 |
| Produktion (otterpi) | Debian 13 (trixie) | 3.13.5 |

`requires-python = ">=3.11"` – der Code nutzt keine 3.13-spezifischen Features.

---

## 6. Verweise

- **Entscheidungen:** `DECISIONS.md`
- **Einstieg:** `../README.md`
- **Roadmap:** `ROADMAP.md`
- **Historische Dokumentation:** `legacy/` (u. a. `KONZEPT.md`, `ARCHITEKTUR.md`, `POC.md`, `RESSOURCEN.md`, `DATENANALYSE.md`, `IMPORTVERTRAG.md`, `MODELLBESCHREIBUNG.md`, `ENTWICKLUNGSSTATUS.md`, `IMPORT_IMPLEMENTIERUNG.md`)
