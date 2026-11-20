# Projektstatus

**Stand:** v0.1.0
**Letzte Aktualisierung:** 20.11.2026

---

## 1. Aktueller Stand

| Bereich | Status |
|---|---|
| Konzept & Architektur | ✅ Abgeschlossen |
| Datenanalyse (echte Datei) | ✅ Abgeschlossen |
| Datenmodell (`src/models/`) | ✅ 83/83 Tests bestanden |
| GEDCOM-Parser | ✅ 29/29 Tests bestanden |
| GEDCOM-Importer | ✅ 19/19 Tests bestanden |
| Integrationstests | ✅ 48/48 Tests bestanden |
| Importbericht | ✅ Implementiert |
| Dokumentation | ✅ Aktualisiert (v0.1.0) |
| Weboberfläche | ⏳ Noch nicht begonnen |

**Gesamt: 131/131 Tests bestanden.**

---

## 2. Import-Ergebnisse (Referenzdatei)

**Datei:** `data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

| Kennzahl | Wert |
|---|---|
| Personen | 547 |
| Familien | 148 |
| Ereignisse | 1.522 |
| Quellen | 19 |
| Orte | 23 |
| Strukturierte Patenbeziehungen | 166 |
| _GODP-Freitexte | 39 |
| Quellenzuordnungen | 1.571 |
| SOUR-Knoten ohne Quellen-ID | 237 |
| Parser-Fehler | 0 |
| Validierungsfehler | 0 |
| Unbekannte Tags | 8 (als Warnungen) |
| Importstatus | MIT WARNUNGEN |

---

## 3. Offene Bugs

| Bug | Anzahl | Status |
|---|---|---|
| `ADDR` unter `CHR`/`DEAT` | 195 | ⏳ offen |
| `OCCU`-Quellen | 23 von 27 | ⏳ offen |
| `DATA`/`TEXT` unter `SOUR` | 14 | ⏳ offen |
| `AGE` | 11 | ⏳ offen |
| `_STAT`/`_MARR`/`_FREL`-Warnung | 4 | ⏳ offen |

---

## 4. Nächste Schritte

### Kurzfristig
1. ⏳ 4 echte Bugs fixen (`ADDR`, `OCCU`, `DATA`, `AGE`)
2. ⏳ `_STAT`/`_MARR`/`_FREL`-Warnung ergänzen
3. ⏳ Tests für die neuen Felder

### Mittelfristig
4. ⏳ Web-Oberfläche (Suche, Personenseiten, Familienansicht)
5. ⏳ 2D-Visualisierung (Topola)
6. ⏳ Datenschutzfilter
7. ⏳ JSON-Ausgabe

### Langfristig
8. ⏳ 3D-Visualisierung (Treemich)
9. ⏳ Private Familienstammbaum
10. ⏳ Medienverwaltung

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
- **Einstieg:** `README.md`
- **Historische Dokumentation:** `KONZEPT.md`, `ARCHITEKTUR.md`, `POC.md`, `ROADMAP.md`, `RESSOURCEN.md`, `DATENANALYSE.md`, `IMPORTVERTRAG.md`, `MODELLBESCHREIBUNG.md`, `GEDCOM-Import Implementierung`, `src/models/README.md`