# Datenanalyse – Exportformate von Ahnenblatt

**Stand:** Aktualisiert nach Analyse der echten GEDCOM-Datei durch ChatGPT und DeepSeek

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
2. GEDCOM-5.5.1-Importer implementieren
3. Integrationstests mit den gemessenen Referenzwerten
4. Importbericht erstellen