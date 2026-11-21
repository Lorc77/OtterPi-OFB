> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Entwicklungsstatus: OtterPi-OFB

**Stand:** Aktueller Testlauf; GEDCOM-Import funktioniert (131/131 Tests)
**Phase:** Phase 2 (GEDCOM-Import) abgeschlossen; Analyse der echten Datei abgeschlossen

---

## 1. Aktueller Stand

| Bereich | Status |
|---------|--------|
| Konzept & Architektur | ✅ Abgeschlossen |
| Datenanalyse (Phase 0) | ✅ Abgeschlossen |
| Datenanalyse (echte Datei) | ✅ Abgeschlossen (vollständige Analyse) |
| Datenmodell (Models) | ✅ 83/83 Unit-Tests bestanden |
| Importvertrag | ✅ Fachlich freigegeben |
| GEDCOM-Parser (Phase 1) | ✅ 29/29 Tests bestanden |
| GEDCOM-Importer (Phase 2) | ✅ 19/19 Tests bestanden |
| Integrationstests | ✅ 48/48 Tests bestanden |
| Importbericht | ✅ Implementiert (`tools/import_gedcom_report.py`) |
| Weboberfläche | ⏳ Noch nicht begonnen |

## 2. Testergebnisse

### Models (Unit-Tests)
```bash
python -m pytest tests/test_models/ -v
```
**Ergebnis: 83 passed**

### Parser und Importer
```bash
python -m pytest tests/test_importers/ -v
```
**Ergebnis: 48 passed in 3.43s**

### Import-Tests einzeln
```bash
python -m pytest tests/test_importers/test_gedcom551_importer.py -v
```
**Ergebnis: 19 passed in 2.22s**

## 3. Import-Ergebnisse für die Testdatei

**Datei:** `data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

| Kennzahl | Wert |
|----------|------|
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
| `CHR` gesamt | 203 |
| `CHR` mit `_ASSO` | 163 |
| `CHR` mit `_GODP` | 39 |
| `CHR` mit beiden | 4 |
| `CHR` ohne beides | 5 |
| `ADDR` gesamt | 195 |
| `OCCU` gesamt | 27 |
| `DATA` gesamt | 14 |
| `AGE` gesamt | 11 |
| `_MARNM` | 76 |
| `_RUFNAME` | 1 |
| `_STAT` | 1 |
| `_MARR` | 1 |
| `_FREL` | 2 |
| `_TODO` | 46 |

## 4. Bekannte Einschränkungen

| Einschränkung | Beschreibung |
|---------------|--------------|
| Unbekannte Tags | 8 Tags werden nicht normalisiert, bleiben aber in RawData erhalten: `CORP`, `DESC`, `FILE`, `PRTY`, `_HOME`, `_NAVI`, `_NAVM`, `_STAT` |
| Weitere Ereignistypen | BIRT, CHR, DEAT, BURI, MARR, OCCU werden als strukturierte Events importiert. RESI etc. bleiben in Rohdaten |
| Datumsvalidierung | Ungültige Kalendertage (z.B. 32. Monat) werden nicht vollständig abgefangen |
| BURI ohne DEAT | Kein künstliches DEAT-Ereignis wird erzeugt (gewollt) |
| Koordinaten | 21 von 23 Orten haben Koordinaten; L16 (Franken) und L17 (Schwaben) nicht |
| `_STAT`/`_MARR`/`_FREL` | Werden als Warnung gemeldet, nicht interpretiert |
| `_TODO` | Bleibt in `RawData` (Workflow) |

## 5. Nächste Schritte

### Kurzfristig
1. ✅ GEDCOM-Parser (Phase 1) abgeschlossen
2. ✅ GEDCOM-Importer (Phase 2) abgeschlossen
3. ✅ Datenanalyse (echte Datei) abgeschlossen
4. ⏳ 4 echte Bugs fixen (ADDR, OCCU, DATA, AGE)
5. ⏳ Web-Oberfläche (Phase 3): Suche, Personenseiten, Familienansicht

### Mittelfristig
4. 2D-Visualisierung (Topola)
5. 3D-Visualisierung (Treemich)

### Langfristig
6. Private Familienstammbaum
7. Datenschutzfilter
8. Medienverwaltung

## 6. Wichtige Architekturregeln

| Regel | Beschreibung |
|-------|-------------|
| Ahnenblatt ist Master | Ahnenblatt bleibt die führende genealogische Datenquelle |
| Read-only-Publikation | Die Webanwendung ist ausschließlich Präsentationsschicht |
| Formatneutralität | Das interne Modell ist unabhängig von GEDCOM |
| Verlustfreie Übernahme | Strukturelle Erhaltung in `RawData`; nicht bytegenau |
| Quellenzuordnung | Quellen bleiben auf ihrer ursprünglichen Ebene |
| `PLAC` → `_LOC` | Direkte Zuordnung über `_LOC`-ID (kein Namensvergleich!) |
| BURI ohne DEAT | Kein künstliches Todesereignis erzeugen |
| _GODP-Freitext | Keine automatische Personenzuordnung |
| Leere SOUR | Keine künstliche Quelle erzeugen |
| `_ASSO`-Struktur | `ADDR`/`NOTE`/`RELI` sind Geschwister, nicht Kinder |
| `_STAT`/`_MARR`/`_FREL` | Nicht automatisch gleichsetzen; als `special_family_warnings` melden |
| `CONC`/`CONT` | Als Textfortsetzung behandeln, Originalknoten erhalten |
| `_MARNM` | Ehename (nicht Mädchenname) |
| `_RUFNAME` | Rufname |
