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
| GEDCOM-Importer | ✅ 41/41 Tests bestanden |
| Integrationstests | ✅ 153/153 Tests bestanden |
| Importbericht | ✅ Implementiert |
| Dokumentation | ✅ Aktualisiert (v0.1.1) |
| Weboberfläche | ⏳ Noch nicht begonnen |

**Gesamt: 153/153 Tests bestanden.**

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

Keine.

---

## 4. Nächste Schritte

### Kurzfristig
1. ⏳ Datenschutzfilter
2. ⏳ JSON-Ausgabe

### Mittelfristig
3. ⏳ Web-Oberfläche (Suche, Personenseiten, Familienansicht)
4. ⏳ 2D-Visualisierung (Topola)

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
- **Einstieg:** `README.md`
- **Historische Dokumentation:** `KONZEPT.md`, `ARCHITEKTUR.md`, `POC.md`, `ROADMAP.md`, `RESSOURCEN.md`, `DATENANALYSE.md`, `IMPORTVERTRAG.md`, `MODELLBESCHREIBUNG.md`, `GEDCOM-Import Implementierung`, `src/models/README.md`