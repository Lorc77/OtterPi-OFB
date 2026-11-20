# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.1.0/).
Versionierung folgt [Semantic Versioning](https://semver.org/lang/de/).

---

## [Unreleased]

### Hinzugefügt
- `DECISIONS.md` – Architecture Decision Records
- `STATUS.md` – aktueller Projektstatus
- `CHANGELOG.md` – diese Datei

### Geändert
- Dokumentation auf drei aktuelle Dateien reduziert (`README.md`, `STATUS.md`, `DECISIONS.md`)
- 10 historische Doku-Dateien mit Historisch-Header markiert

---

## [0.1.0] – 2026-11-20

### Hinzugefügt
- GEDCOM-Parser (`src/importers/gedcom_parser.py`)
- GEDCOM-5.5.1-Importer (`src/importers/gedcom551_importer.py`)
- Importbericht (`tools/import_gedcom_report.py`)
- Formatneutrales Datenmodell (`src/models/`)
- `pyproject.toml` mit Dev-Dependencies
- `ruff`-Konfiguration
- `pytest`-Konfiguration

### Geändert
- Alle Enums auf `StrEnum` umgestellt (Python 3.11+)
- `Person.occupations` entfernt (Berufe sind jetzt `Event(type=OCCUPATION)`)
- `Event` um `value`, `address`, `age` erweitert
- `Name` um `married_name`, `call_name` erweitert
- `SourceCitation.text` wird auch aus `DATA > TEXT` gefüllt
- `ImportReport` um `special_family_warnings` erweitert
- `OFBData` um `get_occupations_for_person()` erweitert
- `pytest.ini` entfernt (Konfiguration in `pyproject.toml`)
- Code mit `ruff format` und `ruff check --fix` bereinigt

### Behoben
- `NICK` wird nicht als eigener Name-Eintrag gespeichert (theoretisch, 0 Treffer in der Datei)
- `OCCU`-Quellen gehen verloren (23 von 27)
- `DATA`/`TEXT` unter `SOUR` wird nicht gefunden (14)
- `ADDR` unter `CHR`/`DEAT` wird nicht importiert (195)
- `AGE` wird nicht importiert (11)
- `_STAT`/`_MARR`/`_FREL` werden nicht als Warnung gemeldet (4)

### Entfernt
- `pytest.ini` (redundant zu `pyproject.toml`)

---

## [0.0.1] – 2026-05

### Hinzugefügt
- Konzept und Architektur dokumentiert
- Datenanalyse der echten GEDCOM-Datei
- Formatentscheidung: GEDCOM 5.5.1
- Importvertrag
- Modellbeschreibung
- POC-Dokumentation
- Roadmap
- Ressourcen-Übersicht