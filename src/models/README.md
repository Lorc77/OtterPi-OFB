> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `STATUS.md` und `DECISIONS.md`.

# Internes Datenmodell

Dieses Verzeichnis enthält das formatneutrale Datenmodell für OtterPi-OFB.

## Grundsätze

1. **Formatneutralität:** Das Modell ist unabhängig von GEDCOM 5.5.1, GEDCOM 7.0 oder XML.
2. **Verlustfreie Datenerhaltung:** Originalwerte werden immer bewahrt; strukturierte Werte sind zusätzliche Interpretationen.
3. **Quellenzuordnung:** Jede Quellenzuordnung bleibt ihrem konkreten Ziel (Person, Ereignis, Familie, Beziehung) zugeordnet.
4. **Beziehungen:** Paten werden als eigenständige Beziehungen gespeichert (`RelationType.GODPARENT`).
5. **Erweiterbarkeit:** Unbekannte Daten werden als strukturierte Rohdaten (`RawNode`) erhalten.
6. **Datenschutz:** Veröffentlichungsregeln werden NICHT im Datenmodell vermischt, sondern in einer separaten Schicht behandelt.

## Kernbereiche

| Bereich | Modell |
|---------|--------|
| Personen | `Person`, `Name`, `Sex` |
| Familien | `Family`, `FamilyPartner`, `FamilyType` |
| Ereignisse | `Event`, `EventType`, `DateValue`, `DateType` |
| Quellen | `Source`, `SourceCitation` |
| Orte | `Place` |
| Beziehungen | `Relation`, `RelationType` |
| Originaldaten | `RawData`, `RawNode` |
| Gesamtmodell | `OFBData`, `ValidationResult` |

## Wichtige Design-Entscheidungen

1. **Familienrollen:** Familien haben eine Liste von `FamilyPartner` statt fester `husband`/`wife`-Felder.
2. **Ereignisse:** Personen haben eine `events`-Liste; Geburt/Tod sind Ereignisse, keine direkten Personenfelder.
3. **Datumswerte:** `DateValue.original` ist immer der Originaltext; strukturierte Werte sind optional. `is_approximate` gilt nur für `APPROXIMATE`, `is_bounded` für `BEFORE`/`AFTER`.
4. **Koordinaten:** `Place.latitude`/`longitude` sind `float`; Originaldarstellung bleibt im `RawData`.
5. **Quellenzuordnung:** `SourceCitation` verweist auf konkrete Ziele (`target_type`, `target_id`). Die zentrale Liste liegt in `OFBData.citations`.
6. **Rohdaten:** `RawNode`-Baumstruktur erhält unbekannte Tags, Werte und Hierarchie.
7. **Ereigniszuordnung:** `Person.events` ist maßgeblich für die Zuordnung Person ↔ Ereignis. `Event.participants` ist der Rückverweis und muss konsistent sein.
8. **Familienzuordnung:** `Person.families` ist maßgeblich für Partner ↔ Familie. `Family.partners` ist der Rückverweis.
9. **Kind-Zuordnung:** `Person.child_in` ist maßgeblich für Kind ↔ Familie. `Family.children` ist der Rückverweis.
10. **Familien-Ereignis-Zuordnung:** `Family.events`/`Family.marriage` ist maßgeblich für Familie ↔ Ereignis. `Event.families` ist der Rückverweis.
11. **Beziehungsrichtung:** Bei `Relation` ist `person_id` immer die Person, auf die sich die Beziehung bezieht. `related_person_id` ist die Person in der Beziehungsrolle.
12. **`OCCU` als Event:** Berufe sind `Event(type=OCCUPATION)` in `Person.events`, nicht `Person.occupations`. Convenience über `OFBData.get_occupations_for_person()`.
13. **`Event.value`:** Der Text des Events (für `OCCU` der Beruf, z.B. "Pfarrer").
14. **`Event.address`:** Die Adresse des Events (z.B. "St. Vitus").
15. **`Event.age`:** Das Alter (z.B. "STILLBORN").
16. **`Name.married_name`:** Ehename (aus `_MARNM`, nicht Mädchenname).
17. **`Name.call_name`:** Rufname (aus `_RUFNAME`).

## Beziehungstypen und ihre Richtung

| Typ | person_id | related_person_id |
|-----|-----------|-------------------|
| `GODPARENT` | Das Kind | Der Pate/die Patin |
| `PARENT` | Das Kind | Der Elternteil |
| `CHILD` | Der Elternteil | Das Kind |
| `SPOUSE` | Person A | Person B (symmetrisch) |
| `OTHER` | Kontextabhängig | Kontextabhängig |

Diese Konvention muss der Importer einheitlich anwenden.

## Importreihenfolge

Da `add_citation()` existierende Quelle und Ziel voraussetzt, sollte der GEDCOM-Import in dieser Reihenfolge ablaufen:

1. **Objekte anlegen:** Personen, Familien, Ereignisse, Orte und Quellen über die jeweiligen `add_*`-Methoden.
2. **Beziehungen aufbauen:** `Relation`-Objekte über `add_relation()` hinzufügen.
3. **Quellenzuordnungen hinzufügen:** `SourceCitation`-Objekte über `add_citation()` hinzufügen.
4. **Gesamtvalidierung:** `validate_all()` ausführen und alle Fehler protokollieren.

So bleibt die strenge Validierung erhalten, ohne den Import unnötig zu erschweren.

## Validierung

Das Modell bietet zwei Validierungsebenen:

1. **Einzelvalidierung:** `OFBData.validate_citation(citation)` prüft eine einzelne Quellenzuordnung.
2. **Gesamtvalidierung:** `OFBData.validate_all()` prüft alle Referenzen im gesamten Datenbestand.

`validate_all()` gibt ein `ValidationResult`-Objekt zurück mit:

- **errors:** Harte Fehler (ungültige Referenzen, inkonsistente Rückverweise)
- **warnings:** Hinweise (doppelte Einträge in Listen, ungewöhnliche aber möglicherweise zulässige Daten)

## Duplikatprüfung

Alle `add_*`-Methoden prüfen, ob eine ID bereits existiert, und werfen einen `ValueError`, wenn das der Fall ist.

Zusätzlich erkennt `validate_all()` doppelte Einträge in Listen (z.B. doppelte Event-IDs in `Person.events`) und meldet sie als Warnung.

Bei Quellenzuordnungen gelten nur **identische** Einträge (gleiche Quelle, gleiches Ziel, gleiche Seitenangabe) als Duplikat. Unterschiedliche Seitenangaben derselben Quelle für dasselbe Ziel sind gültig.

## Verwendung

```python
from models import OFBData, Person, Name, Sex

ofb = OFBData()

person = Person(
    id="I1",
    names=[Name(full="Catharina /SCHELL/", given="Catharina", surname="SCHELL")],
    sex=Sex.FEMALE,
)
ofb.add_person(person)
```
