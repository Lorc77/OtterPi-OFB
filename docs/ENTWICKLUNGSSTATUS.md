# Entwicklungsstatus: OtterPi-OFB

**Stand:** Letzter dokumentierter Testlauf; GEDCOM-Import funktioniert
**Phase:** Phase 2 (GEDCOM-Import) abgeschlossen

---

## 1. Aktueller Stand

| Bereich | Status |
|---------|--------|
| Konzept & Architektur | ✅ Abgeschlossen |
| Datenanalyse (Phase 0) | ✅ Abgeschlossen |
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

## 4. Bekannte Einschränkungen

| Einschränkung | Beschreibung |
|---------------|--------------|
| Unbekannte Tags | 8 Tags werden nicht normalisiert, bleiben aber in RawData erhalten: `CORP`, `DESC`, `FILE`, `PRTY`, `_HOME`, `_NAVI`, `_NAVM`, `_STAT` |
| Weitere Ereignistypen | Nur BIRT, CHR, DEAT, BURI, MARR werden als strukturierte Events importiert. OCCU, RESI etc. bleiben in Rohdaten |
| Datumsvalidierung | Ungültige Kalendertage (z.B. 32. Monat) werden nicht vollständig abgefangen |
| BURI ohne DEAT | Kein künstliches DEAT-Ereignis wird erzeugt (gewollt) |
| Koordinaten | 21 von 23 Orten haben Koordinaten; L16 (Franken) und L17 (Schwaben) nicht |

## 5. Nächste Schritte

### Kurzfristig
1. ✅ GEDCOM-Parser (Phase 1) abgeschlossen
2. ✅ GEDCOM-Importer (Phase 2) abgeschlossen
3. ⏳ Web-Oberfläche (Phase 3): Suche, Personenseiten, Familienansicht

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
| `_STAT`/`_MARR` | Nicht automatisch gleichsetzen; Interpretation kennzeichnen |
| `CONC`/`CONT` | Als Textfortsetzung behandeln, Originalknoten erhalten |
