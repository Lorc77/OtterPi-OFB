# GEDCOM-Import Implementierung

**Status:** Phase 1 (Parser) und Phase 2 (Importer) abgeschlossen

---

## 1. Überblick

Die GEDCOM-Import-Pipeline besteht aus drei Komponenten:

1. **`src/importers/gedcom_parser.py`** - Parser für GEDCOM 5.5.1 und 7.0
2. **`src/importers/gedcom551_importer.py`** - Importer für GEDCOM 5.5.1
3. **`tools/import_gedcom_report.py`** - Skript für den Importbericht

## 2. Architektur

```
GEDCOM-Datei
    ↓
GedcomParser (Phase 1)
    ↓
ParsedGedcom (Rohdaten)
    ↓
Gedcom551Importer (Phase 2)
    ├── _import_places()
    ├── _import_sources()
    ├── _import_persons()
    ├── _import_families()
    ├── _import_events()
    ├── _import_relations()
    └── _import_citations()
    ↓
OFBData + ImportReport
    ↓
validate_all()
    ↓
Importbericht (tools/import_gedcom_report.py)
```

## 3. Importphasen

| Phase | Methode | Beschreibung |
|-------|---------|--------------|
| 1 | `_import_places()` | Importiert Orte (`_LOC` → `Place`) |
| 2 | `_import_sources()` | Importiert Quellen (`SOUR` → `Source`) |
| 3 | `_import_persons()` | Importiert Personen (`INDI` → `Person`) |
| 4 | `_import_families()` | Importiert Familien (`FAM` → `Family`) |
| 5 | `_import_events()` | Importiert Ereignisse (BIRT, CHR, DEAT, BURI, MARR) |
| 6 | `_import_relations()` | Importiert Beziehungen (`_ASSO`, `_GODP`) |
| 7 | `_import_citations()` | Importiert Quellenzuordnungen (`SOUR` → `SourceCitation`) |

## 4. Wichtige Design-Entscheidungen

### Ereigniszuordnung
Die Zuordnung von Ereignissen zu GEDCOM-Knoten erfolgt über `id(event_node)`:
- Eindeutig pro Knoten
- Keine Verwechslung bei mehreren Ereignissen desselben Typs
- Zuordnung für `_ASSO`, `_GODP` und Quellenzuordnungen

### _GODP-Freitexte
- `_GODP` wird als `Relation(is_structured=False)` gespeichert
- `related_person_id` bleibt `None`
- Der Freitext bleibt in `Relation.note`

### Leere SOUR-Referenzen
- SOUR-Knoten ohne Quellen-ID werden gezählt (`sources_without_id`)
- Es wird keine künstliche Quelle erzeugt
- Keine `SourceCitation` wird erstellt

### Unbekannte Tags
- Werden in `RawData` erhalten
- Im Importbericht als Warnung aufgelistet
- Führen zum Status "MIT WARNUNGEN"

## 5. Importbericht

Der Importbericht enthält:

| Bereich | Inhalt |
|---------|--------|
| Quelldatei | Pfad zur importierten Datei |
| Format | Erkannte GEDCOM-Version |
| Dauer | Importdauer in Sekunden |
| Status | ERFOLGREICH / MIT WARNUNGEN / FEHLER |
| Datensätze | Personen, Familien, Ereignisse, Quellen, Orte |
| Beziehungen | Strukturierte, Freitext |
| Quellenzuordnungen | Anzahl |
| Details | SOUR ohne ID, nicht-referenzielle SOUR |
| Unbekannte Tags | Liste |
| Fehler | Parser-, Validierungsfehler |
| Warnungen | Parser-, Validierungswarnungen |

## 6. Bekannte Einschränkungen

| Einschränkung | Beschreibung |
|---------------|--------------|
| Unbekannte Tags | 8 Tags werden nicht normalisiert, bleiben aber in RawData |
| Weitere Ereignistypen | Nur BIRT, CHR, DEAT, BURI, MARR werden strukturiert importiert |
| Datumsvalidierung | Ungültige Kalendertage nicht vollständig abgefangen |
| Koordinaten | 21 von 23 Orten haben Koordinaten |
| Weitere GEDCOM-Formate | GEDCOM 7.0 wird vom Parser unterstützt, aber noch nicht vom Importer |

## 7. Tests

### Testdateien

| Datei | Inhalt |
|-------|--------|
| `tests/test_importers/test_gedcom_parser.py` | 29 Tests für den Parser |
| `tests/test_importers/test_gedcom551_importer.py` | 19 Tests für den Importer |

### Testausführung

```bash
# Alle Importer-Tests
python -m pytest tests/test_importers/ -v

# Nur Importer-Tests
python -m pytest tests/test_importers/test_gedcom551_importer.py -v

# Nur Parser-Tests
python -m pytest tests/test_importers/test_gedcom_parser.py -v
```

### Referenzwerte

| Kennzahl | Erwartung | Testergebnis |
|----------|-----------|--------------|
| Personen | 547 | ✅ |
| Familien | 148 | ✅ |
| Quellen | 19 | ✅ |
| Orte | 23 | ✅ |
| Strukturierte Patenbeziehungen | 166 | ✅ |
| _GODP-Freitexte | 39 | ✅ |
| Quellenzuordnungen | > 0 | ✅ |
| Validierungsfehler | 0 | ✅ |