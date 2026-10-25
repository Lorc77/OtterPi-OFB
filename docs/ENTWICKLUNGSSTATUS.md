# Entwicklungsstatus: OtterPi-OFB

**Stand:** Letzter dokumentierter Testlauf
**Phase:** Modelle fertig, Tests bestanden, Importvertrag fachlich geprüft

---

## 1. Aktueller Stand

| Bereich | Status |
|---------|--------|
| Konzept & Architektur | ✅ Abgeschlossen |
| Datenanalyse (Phase 0) | ✅ Abgeschlossen |
| Datenmodell (Models) | ✅ Laut vorliegendem Bericht 83 Unit-Tests bestanden |
| Unit-Tests | ✅ 83/83 bestanden (laut letztem Testlauf) |
| Importvertrag | ✅ Fachlich geprüft; Implementierung ausstehend |
| GEDCOM-Importer | ⏳ Noch nicht implementiert |
| Integrationstests mit echten Daten | ⏳ Ausstehend |
| Weboberfläche | ⏳ Noch nicht begonnen |

## 2. Testergebnis

```bash
python -m pytest tests/test_models/ -v
```

**Ergebnis: 83 passed in 0.17s** (laut letztem Testlauf)

- Python 3.13.15
- pytest 9.1.1
- Alle 83 Tests bestanden, 0 Fehler

**Hinweis:** Dieses Ergebnis stammt aus dem letzten dokumentierten Testlauf. Es wurde nicht unabhängig von ChatGPT verifiziert.

## 3. Bekannte Eckwerte der Testdatei

**Datei:** `data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

| Kennzahl | Erwartung |
|----------|-----------|
| Personen | 547 |
| Familien | 148 |
| Quellen | 19 |
| Orte | 23 |
| Strukturierte Patenverknüpfungen | 166 |
| _GODP-Texteinträge | 39 |
| _GODP ohne strukturierte Verknüpfung | 35 |

**Wichtig:** Diese Werte sind Erwartungswerte aus der Datenanalyse. Sie müssen durch den Importer-Test mit der echten Datei verifiziert werden.

## 4. Nächste Schritte

### Kurzfristig (Importer)

1. GEDCOM-Datei analysieren (`_ASSO`, `PLAC`, `_LOC` Struktur verstehen)
2. GEDCOM-5.5.1-Importer implementieren (in 5 Phasen)
3. Integrationstests mit den bekannten Eckwerten
4. Importbericht erstellen

### Mittelfristig (Weboberfläche)

5. Personensuche
6. Personenseiten
7. Familienansicht

### Langfristig

8. 2D-Visualisierung (Topola)
9. 3D-Visualisierung (Treemich)
10. Private Familienstammbaum

## 5. Wichtige Architekturregeln

| Regel | Beschreibung |
|-------|-------------|
| Ahnenblatt ist Master | Ahnenblatt bleibt die führende genealogische Datenquelle |
| Read-only-Publikation | Die Webanwendung ist ausschließlich Präsentationsschicht |
| Formatneutralität | Das interne Modell ist unabhängig von GEDCOM |
| Verlustfreie Übernahme | Originalwerte werden immer bewahrt |
| Quellenzuordnung | Quellen bleiben auf ihrer ursprünglichen Ebene (Person/Familie/Ereignis) |
| BURI ohne DEAT | Kein künstliches Todesereignis erzeugen |
| _GODP-Freitext | Keine automatische Personenzuordnung |
| _ASSO-Klassifikation | Nur `RELA Godparent` → `GODPARENT` |
| Koordinaten | S/W = negativ, N/E = positiv |

## 6. Offene Fragen

| Frage | Status |
|-------|--------|
| Wie verweist `PLAC` auf `_LOC` in der echten GEDCOM-Datei? | ⏳ Zu klären |
| Wie ist `_ASSO` in der echten GEDCOM-Datei strukturiert? | ⏳ Zu klären |
| Welche unbekannten Tags enthält die echte GEDCOM-Datei? | ⏳ Zu klären |
| Sind die erwarteten 166 Patenverknüpfungen korrekt? | ⏳ Zu verifizieren |
| Sind `date1`/`date2` als Strings oder Datumsobjekte definiert? | ⏳ Zu prüfen |
