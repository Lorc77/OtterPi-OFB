> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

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
| 5 | `_import_events()` | Importiert Ereignisse (BIRT, CHR, DEAT, BURI, MARR, OCCU) |
| 6 | `_import_relations()` | Importiert Beziehungen (`_ASSO`, `_GODP`) |
| 7 | `_import_citations()` | Importiert Quellenzuordnungen (`SOUR` → `SourceCitation`) |

## 4. Wichtige Design-Entscheidungen

### Ereigniszuordnung
Die Zuordnung von Ereignissen zu GEDCOM-Knoten erfolgt über `id(event_node)`:
- Eindeutig pro Knoten
- Keine Verwechslung bei mehreren Ereignissen desselben Typs
- Zuordnung für `_ASSO`, `_GODP` und Quellenzuordnungen

### `OCCU` als Event
- `OCCU` wird als `Event(type=OCCUPATION)` importiert
- `Event.value` = Berufstext (z.B. "Pfarrer")
- `Event.date`, `Event.place`, `Event.notes` werden übernommen
- Quellen unter `OCCU` werden als `SourceCitation(target_type="event")` zugeordnet
- Convenience über `OFBData.get_occupations_for_person()`

### `Event.address` und `Event.age`
- `ADDR` → `Event.address` (z.B. "St. Vitus")
- `AGE` → `Event.age` (z.B. "STILLBORN")

### `Name.married_name` und `Name.call_name`
- `_MARNM` → `Name.married_name` (Ehename, nicht Mädchenname)
- `_RUFNAME` → `Name.call_name` (Rufname)

### `DATA`/`TEXT` unter `SOUR`
- `TEXT` direkt unter `SOUR` → `SourceCitation.text`
- `TEXT` unter `DATA` → `SourceCitation.text`
- Beide Varianten werden gefunden

### `_STAT`/`_MARR`/`_FREL`
- Werden in `RawData` gesichert
- Werden als `special_family_warnings` im Importbericht gemeldet
- Werden nicht interpretiert

### _GODP-Freitexte
- `_GODP` wird als `Relation(is_structured=False)` gespeichert
- `related_person_id` bleibt `None`
- Der Freitext bleibt in `Relation.note`
- `_GODP` ist für Personen, die noch nicht im Datensatz sind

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
| Besondere Familien | `_STAT`/`_MARR`/`_FREL` (als `special_family_warnings`) |
| Unbekannte Tags | Liste |
| Fehler | Parser-, Validierungsfehler |
| Warnungen | Parser-, Validierungswarnungen |

## 6. Bekannte Einschränkungen

| Einschränkung | Beschreibung |
|---------------|--------------|
| Unbekannte Tags | 8 Tags werden nicht normalisiert, bleiben aber in RawData |
| Weitere Ereignistypen | BIRT, CHR, DEAT, BURI, MARR, OCCU werden strukturiert importiert. RESI etc. bleiben in RawData |
| Datumsvalidierung | Ungültige Kalendertage nicht vollständig abgefangen |
| Koordinaten | 21 von 23 Orten haben Koordinaten |
| Weitere GEDCOM-Formate | GEDCOM 7.0 wird vom Parser unterstützt, aber noch nicht vom Importer |
| `_STAT`/`_MARR`/`_FREL` | Werden als Warnung gemeldet, nicht interpretiert |
| `_TODO` | Bleibt in `RawData` (Workflow) |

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
| `CHR` gesamt | 203 | ✅ |
| `CHR` mit `_ASSO` | 163 | ✅ |
| `CHR` mit `_GODP` | 39 | ✅ |
| `CHR` mit beiden | 4 | ✅ |
| `CHR` ohne beides | 5 | ✅ |
| `ADDR` gesamt | 195 | ✅ |
| `OCCU` gesamt | 27 | ✅ |
| `DATA` gesamt | 14 | ✅ |
| `AGE` gesamt | 11 | ✅ |
| `_MARNM` | 76 | ✅ |
| `_RUFNAME` | 1 | ✅ |
| `_STAT` | 1 | ✅ |
| `_MARR` | 1 | ✅ |
| `_FREL` | 2 | ✅ |
| `_TODO` | 46 | ✅ |