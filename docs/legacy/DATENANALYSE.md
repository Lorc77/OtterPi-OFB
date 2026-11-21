> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Datenanalyse – Exportformate von Ahnenblatt

**Stand:** Aktualisiert nach vollständiger Analyse der echten GEDCOM-Datei

---

## 1. Vergleich der Exportformate

### 1.1 Dateigrößen

| Format | Dateigröße |
|--------|-----------|
| GEDCOM 5.5.1 | 380 KB |
| GEDCOM 7.0 | 409 KB |
| Ahnenblatt-XML | 409 KB |

### 1.2 Datensatz-Zählung (gemessen)

Die folgenden Werte wurden durch Analyse der echten Datei `Ortsfamilienbuch_Hopfgarten_initial_v551.ged` gemessen.

| Element | GEDCOM 5.5.1 | GEDCOM 7.0 |
|---------|-------------|------------|
| Personen (`INDI`) | 547 | 547 |
| Familien (`FAM`) | 148 | 148 |
| Quellen (`SOUR`) | 19 | 19 |
| Orte (`_LOC`) | 23 | 23 |
| `_ASSO`-Verknüpfungen | 166 | 166 |
| `_GODP`-Freitexte | 39 | 39 |
| `PLAC`-Knoten | 907 | 907 |
| Leere `SOUR`-Knoten | 237 | 237 |
| Ungültige Referenzen | 0 | 0 |
| `CHR` gesamt | 203 | 203 |
| `CHR` mit `_ASSO` | 163 | 163 |
| `CHR` mit `_GODP` | 39 | 39 |
| `CHR` mit beiden | 4 | 4 |
| `CHR` ohne beides | 5 | 5 |
| `ADDR` gesamt | 195 | 195 |
| `OCCU` gesamt | 27 | 27 |
| `OCCU` mit `SOUR` | 23 | 23 |
| `DATA` gesamt | 14 | 14 |
| `AGE` gesamt | 11 | 11 |
| `_MARNM` | 76 | 76 |
| `_RUFNAME` | 1 | 1 |
| `_STAT` | 1 | 1 |
| `_MARR` | 1 | 1 |
| `_FREL` | 2 | 2 |
| `_TODO` | 46 | 46 |

**Hinweis:** Die Zählungen für GEDCOM 5.5.1 und GEDCOM 7.0 stimmen in diesen geprüften Kategorien überein. Das bedeutet nicht, dass beide Exporte in jeder Hinsicht identisch sind. Bekannte Unterschiede umfassen `_ASSO` (5.5.1) vs. `ASSO` (7.0) sowie andere syntaktische Abweichungen.

### 1.3 Strukturelle Erkenntnisse aus der echten Datei

#### `_ASSO`-Struktur (alle 166 Fälle bestätigt)

- Alle `_ASSO` stehen auf Ebene 2 unter einem `CHR`-Ereignis
- Alle haben genau ein `RELA`-Unterknoten
- Alle `RELA`-Werte lauten `Godparent`
- `ADDR`, `NOTE`, `RELI` sind Geschwister von `_ASSO`, keine Kinder

#### `PLAC` → `_LOC` (907 Fälle bestätigt)

- Alle 907 `PLAC`-Knoten haben eine direkte `_LOC`-Referenz
- 904 haben zusätzlich `MAP` mit Koordinaten
- 3 haben keinen `MAP`-Knoten
- Koordinaten unter `PLAC` stimmen mit denen der referenzierten `_LOC` überein

#### Leere `SOUR`-Knoten (237 Fälle)

- 192 unter `BIRT`
- 41 unter `MARR`
- 4 unter `DEAT`
- Alle haben einen `QUAY`-Unterknoten
- Keine gültigen Quellenverweise

#### `_LOC`-Feldnamen

| GEDCOM-Tag | Bedeutung |
|-----------|-----------|
| `_POST` | Postleitzahl |
| `_GOV` | GOV-ID |
| `_STAE` | Bundesland |
| `_CTRY` | Land |
| `MAP/LATI` | Breitengrad |
| `MAP/LONG` | Längengrad |

#### `OCCU`-Struktur (27 Fälle)

- 27 `OCCU`-Knoten insgesamt
- 23 haben `SOUR` (Quelle)
- 3 haben `PLAC` (mit `_LOC`-Referenz)
- 2 haben `DATE`
- 2 haben `NOTE`
- 7 haben `DATA`/`TEXT` (Transkription)
- 2 haben leeren Text (Information in `NOTE`)

#### `ADDR`-Struktur (195 Fälle)

- 195 `ADDR`-Knoten insgesamt
- 194 unter `CHR` (Taufe)
- 1 unter `DEAT` (Tod)
- Immer auf Ebene 2 (Geschwister von `DATE`, `SOUR`, `_ASSO`, etc.)

#### `AGE`-Struktur (11 Fälle)

- 11 `AGE`-Knoten insgesamt
- Alle unter `DEAT`
- Alle mit Wert `STILLBORN`
- 7 davon redundant mit `CAUS Totgeburt`

#### `DATA`/`TEXT`-Struktur (14 Fälle)

- 14 `DATA`-Knoten unter `SOUR`
- Alle mit `TEXT` als Kind (Ebene 4)
- Verteilung: 7 OCCU, 2 CHR, 1 BURI, 1 MARR
- Zusätzlich: 11 `TEXT` direkt unter `SOUR`

#### `_MARNM`-Struktur (76 Fälle)

- 76 `_MARNM`-Knoten unter `NAME`
- Immer 1× pro Person
- Bedeutung: **Ehename** (nicht Mädchenname)

#### `_RUFNAME`-Struktur (1 Fall)

- 1 `_RUFNAME`-Knoten unter `NAME`
- Bedeutung: **Rufname**

#### `_STAT`/`_MARR`/`_FREL`-Struktur (4 Fälle)

- 1 `_STAT NOT MARRIED` (unter `FAM`)
- 1 `_MARR N` (unter `FAM`)
- 2 `_FREL step` (unter `CHIL`)
- Semantik unklar, nur als Warnung melden

#### `_TODO`-Struktur (46 Fälle)

- 46 `_TODO`-Knoten unter `INDI`
- Davon ~35 „Taufpate verlinken"
- Workflow-Tool von Ahnenblatt
- Bleibt in `RawData`

#### `CHR`-Verteilung (203 Fälle)

- 203 `CHR`-Knoten insgesamt
- 163 mit `_ASSO` (strukturiert)
- 39 mit `_GODP` (Freitext)
- 4 mit beiden
- 5 ohne beides (leer)

#### `_GODP`-Semantik

- `_GODP` ist für Personen, die **noch nicht** im Datensatz sind (oder Information)
- Wenn die Person später angelegt wird, wird `_GODP` durch `_ASSO` ersetzt
- Die 4 Fälle mit `_GODP` + `_ASSO` sind **komplementär**, nicht redundant

---

## 2. Formatentscheidung

**GEDCOM 5.5.1** wird als primäres Importformat verwendet.

### Begründung

1. Viewer-Kompatibilität (Topola, Treemich, Family Plot)
2. Inhalte sind identisch mit GEDCOM 7.0 (alle Prüfungen bestanden)
3. Geringere Komplexität – ein Parser statt zwei
4. Ahnenblatt unterstützt GEDCOM 7.0 beim Import derzeit nicht

---

## 3. Nächste Schritte

1. Importvertrag aktualisiert (siehe `docs/IMPORTVERTRAG.md`)
2. GEDCOM-5.5.1-Importer implementiert (131/131 Tests bestanden)
3. Integrationstests mit den gemessenen Referenzwerten bestanden
4. Importbericht erstellt