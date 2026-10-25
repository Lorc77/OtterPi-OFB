# Zusammenfassung der GEDCOM-Prüfungen

## Prüfungen durchgeführt mit:
- `tools/compare_gedcom.py`
- `tools/analyze_godparents.py`
- `tools/validate_references.py`

## 1. Grunddaten-Vergleich

| Datensatztyp | GEDCOM 5.5.1 | GEDCOM 7.0 | Status |
|---|---|---|---|
| Personen | 547 | 547 | OK |
| Familien | 148 | 148 | OK |
| Quellen | 19 | 19 | OK |
| Orte | 23 | 23 | OK |
| IDs | alle identisch | alle identisch | OK |

## 2. Patenanalyse

| Prüfpunkt | GEDCOM 5.5.1 | GEDCOM 7.0 | Status |
|---|---|---|---|
| Strukturierte Patenverknüpfungen | 166 | 166 | OK |
| Eindeutige Verknüpfungen | 166 | 166 | OK |
| Duplikate | 0 | 0 | OK |
| Übereinstimmung (Person -> Pate -> Ereignis) | 166 | 166 | OK |
| _GODP-Freitexte | 39 | 39 | OK |
| Freitext ohne strukturierte Verknüpfung | 35 | 35 | OK |
| Ungültige Zielpersonen | 0 | 0 | OK |
| Ereigniskontext | CHR: 166 | CHR: 166 | OK |
| Unbekannte Rollen | 0 | 0 | OK |

## 3. Referenzprüfung

| Referenztyp | GEDCOM 5.5.1 | GEDCOM 7.0 | Status |
|---|---|---|---|
| HUSB | 143 | 143 | OK |
| WIFE | 144 | 144 | OK |
| CHIL | 335 | 335 | OK |
| FAMC | 335 | 335 | OK |
| FAMS | 287 | 287 | OK |
| SOUR | 1610 | 1610 | OK |
| _LOC | 907 | 907 | OK |
| _ASSO / ASSO | 166 | 166 | OK |
| **Gesamt** | **3927** | **3927** | **OK** |

### Validierung:
- Ungültige Referenzen: 0 in beiden Formaten
- Gegenreferenz-Warnungen: 0 in beiden Formaten
- Doppelte IDs: 0 in beiden Formaten

## Gesamtfazit

Die beiden GEDCOM-Exporte (5.5.1 und 7.0) sind inhaltlich **identisch** in Bezug auf:

- Personen, Familien, Quellen und Orte
- Alle 166 Patenverknüpfungen
- Alle 3927 Referenzen
- Alle _GODP-Freitexte (39 in jedem Format, inhaltlich identisch)

Der einzige Unterschied ist die **Tag-Umbenennung** von `_ASSO` zu `ASSO` – dies betrifft genau die 166 Patenverknüpfungen und ist eine erwartete Formatänderung.

**GEDCOM 7.0 ist damit als bevorzugtes Importformat bestätigt.**

### Hinweis:
- 35 _GODP-Freitexte haben keine strukturierte Patenverknüpfung
- Diese müssen später separat ausgewertet werden
- Die Prüfung bestätigt die Übereinstimmung der Exporte, nicht die fachliche Richtigkeit der Ahnenblatt-Daten
