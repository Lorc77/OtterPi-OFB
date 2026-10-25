# Entwicklungsstatus: OtterPi-OFB

**Stand:** Letzter dokumentierter Testlauf; GEDCOM-Datei vollständig analysiert
**Phase:** Models fertig, Importvertrag aktualisiert, Importer noch nicht implementiert

---

## 1. Aktueller Stand

| Bereich | Status |
|---------|--------|
| Konzept & Architektur | ✅ Abgeschlossen |
| Datenanalyse (Phase 0) | ✅ Abgeschlossen (GEDCOM-Datei analysiert; untersuchte Strukturen bestätigt) |
| Datenmodell (Models) | ✅ 83/83 Unit-Tests bestanden |
| Importvertrag | ✅ Fachlich geprüft; basierend auf echter Datei aktualisiert |
| GEDCOM-Importer | ⏳ Noch nicht implementiert |
| Integrationstests mit echten Daten | ⏳ Ausstehend |

## 2. Testergebnis (Models)

```bash
python -m pytest tests/test_models/ -v
```

**Ergebnis: 83 passed in 0.17s** (laut letztem Testlauf)

- Python 3.13.15
- pytest 9.1.1

## 3. Gemessene Werte der Testdatei

**Datei:** `data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

| Kennzahl | Erwartung |
|----------|-----------|
| Personen | 547 |
| Familien | 148 |
| Quellen | 19 |
| Orte | 23 |
| Strukturierte Patenverknüpfungen (`_ASSO`) | 166 |
| _GODP-Freitexte | 39 |
| PLAC-Knoten mit `_LOC`-Referenz | 907 |
| PLAC mit `MAP` | 904 |
| PLAC ohne `MAP` | 3 |
| Leere SOUR-Referenzen | 237 |
| Ungültige Referenzen | 0 |

**Diese Werte wurden von ChatGPT und DeepSeek unabhängig gemessen!**

## 4. Nächste Schritte

### Kurzfristig (Importer)

1. ✅ GEDCOM-Datei analysiert (Strukturen bestätigt)
2. ✅ Importvertrag aktualisiert
3. ⏳ GEDCOM-5.5.1-Importer implementieren (in 5 Phasen)
4. ⏳ Integrationstests mit den gemessenen Referenzwerten
5. ⏳ Importbericht erstellen

### Mittelfristig (Weboberfläche)

6. Personensuche
7. Personenseiten
8. Familienansicht

## 5. Wichtige Architekturregeln

| Regel | Beschreibung |
|-------|-------------|
| Ahnenblatt ist Master | Ahnenblatt bleibt die führende genealogische Datenquelle |
| Read-only-Publikation | Die Webanwendung ist ausschließlich Präsentationsschicht |
| Formatneutralität | Das interne Modell ist unabhängig von GEDCOM |
| Verlustfreie Übernahme | Vollständige GEDCOM-Struktur in `RawData` |
| Quellenzuordnung | Quellen bleiben auf ihrer ursprünglichen Ebene |
| `PLAC` → `_LOC` | Direkte Zuordnung über `_LOC`-ID (kein Namensvergleich!) |
| BURI ohne DEAT | Kein künstliches Todesereignis erzeugen |
| _GODP-Freitext | Keine automatische Personenzuordnung |
| Leere SOUR | Keine künstliche Quelle erzeugen |
| `_ASSO`-Struktur | `ADDR`/`NOTE`/`RELI` sind Geschwister, nicht Kinder |
