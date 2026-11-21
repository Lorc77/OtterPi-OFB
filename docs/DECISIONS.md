# Architecture Decision Records (DECISIONS)

**Stand:** v0.1.0
**Format:** DEC-NNN

Jede Entscheidung dokumentiert: Kontext, Entscheidung, Konsequenzen.

---

## DEC-001: GEDCOM 5.5.1 als primäres Importformat

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** GEDCOM 5.5.1 und GEDCOM 7.0 wurden verglichen. Beide sind inhaltlich identisch (547 Personen, 148 Familien, 166 Paten, 3927 Referenzen).

**Entscheidung:** GEDCOM 5.5.1 ist das primäre Importformat.

**Konsequenzen:**
- Viewer-Kompatibilität (Topola, Treemich, Family Plot)
- Ein Parser statt zwei
- GEDCOM 7.0 bleibt als spätere Erweiterung offen

---

## DEC-002: Formatneutrales Datenmodell

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Das Modell soll unabhängig vom Importformat sein.

**Entscheidung:** Das interne Datenmodell ist formatneutral. GEDCOM-spezifische Strukturen werden nicht nachgebildet.

**Konsequenzen:**
- `RawData` bewahrt die Originalstruktur
- Strukturierte Felder sind Interpretationen
- Spätere Importformate (XML, GEDCOM 7.0) möglich

---

## DEC-003: `RawData` für verlustfreie Übernahme

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Unbekannte Tags und Originalwerte sollen erhalten bleiben.

**Entscheidung:** Jedes Objekt hat ein `raw`-Feld mit dem vollständigen GEDCOM-Knotenbaum.

**Konsequenzen:**
- Unbekannte Tags bleiben erhalten
- Originalwerte bleiben erhalten
- Nicht bytegenau, aber strukturell vollständig

---

## DEC-004: `PLAC` → `_LOC` über ID

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Alle 907 `PLAC`-Knoten haben eine direkte `_LOC`-Referenz.

**Entscheidung:** `PLAC` wird über die `_LOC`-ID aufgelöst, nicht über den Namen.

**Konsequenzen:**
- Eindeutige Zuordnung
- Kein Namensvergleich nötig
- Keine künstlichen Orts-IDs

---

## DEC-005: `_ASSO` als strukturierte Patenbeziehung

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 166 `_ASSO`-Knoten, alle unter `CHR`, alle mit `RELA Godparent`.

**Entscheidung:** `_ASSO` wird als `Relation(type=GODPARENT, is_structured=True)` gespeichert.

**Konsequenzen:**
- Patenbeziehungen sind im Modell verlinkt
- Patenbaum ist möglich
- `related_person_id` verweist auf die Patenperson

---

## DEC-006: `_GODP` als Freitext (nicht parsen)

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 39 `_GODP`-Freitexte, sehr unterschiedlich (lateinisch, mehrere Personen, Klammern).

**Entscheidung:** `_GODP` wird als `Relation(type=GODPARENT, is_structured=False)` mit `note` gespeichert. Keine automatische Personenzuordnung.

**Konsequenzen:**
- Freitexte bleiben erhalten
- Keine fehlerhafte Zuordnung
- `_GODP` ist für Personen, die noch nicht im Datensatz sind

---

## DEC-007: `_GODP` + `_ASSO` sind komplementär

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 4 Fälle haben sowohl `_GODP` als auch `_ASSO`.

**Entscheidung:** Beide werden als getrennte `Relation`-Objekte gespeichert.

**Konsequenzen:**
- `_ASSO` = strukturierte Kante
- `_GODP` = Freitext-Notiz
- Kein Datenverlust

---

## DEC-008: Leere `SOUR` → keine künstliche Quelle

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 237 leere `SOUR`-Knoten ohne Quellen-ID.

**Entscheidung:** Keine künstliche Quelle erzeugen. Keine `SourceCitation` erstellen. Knoten in `RawData` sichern.

**Konsequenzen:**
- Keine erfundenen Quellen
- Zählung im Importbericht
- Originalknoten bleiben erhalten

---

## DEC-009: `BURI` ohne `DEAT` → kein künstliches `DEAT`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Manche Personen haben `BURI`, aber kein `DEAT`.

**Entscheidung:** Kein künstliches `DEAT`-Ereignis erzeugen.

**Konsequenzen:**
- `BURI` bleibt eigenständig
- Keine erfundenen Daten

---

## DEC-010: `OCCU` als Event

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 27 `OCCU`-Knoten, 23 mit `SOUR`, 3 mit `PLAC`, 2 mit `DATE`, 2 mit `NOTE`, 7 mit `DATA`/`TEXT`.

**Entscheidung:** `OCCU` wird als `Event(type=OCCUPATION)` importiert. `Event.value` = Berufstext.

**Konsequenzen:**
- Quellen unter `OCCU` werden zugeordnet
- `Person.occupations` wird entfernt
- Convenience über `OFBData.get_occupations_for_person()`

---

## DEC-011: `ADDR` als `Event.address`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 195 `ADDR`-Knoten (194 unter `CHR`, 1 unter `DEAT`).

**Entscheidung:** `ADDR` wird als `Event.address` gespeichert.

**Konsequenzen:**
- Kirchenadressen bleiben erhalten
- Konsistent mit `Event.place`

---

## DEC-012: `AGE` als `Event.age`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 11 `AGE`-Knoten, alle unter `DEAT`, alle `STILLBORN`.

**Entscheidung:** `AGE` wird als `Event.age` gespeichert.

**Konsequenzen:**
- Totgeburten bleiben erhalten
- Konsistent mit `Event.causes`

---

## DEC-013: `DATA`/`TEXT` unter `SOUR`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 14 `DATA`-Knoten unter `SOUR`, alle mit `TEXT` als Kind. Zusätzlich 11 `TEXT` direkt unter `SOUR`.

**Entscheidung:** `_build_citation` findet `TEXT` sowohl direkt unter `SOUR` als auch unter `DATA`.

**Konsequenzen:**
- Transkriptionen bleiben erhalten
- Kein Datenverlust

---

## DEC-014: `_MARNM` = Ehename

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 76 `_MARNM`-Knoten unter `NAME`.

**Entscheidung:** `_MARNM` wird als `Name.married_name` gespeichert. Es ist der **Ehename**, nicht der Mädchenname.

**Konsequenzen:**
- Ehename bleibt erhalten
- Geburtsname ist der primäre `NAME`

---

## DEC-015: `_RUFNAME` = Rufname

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 1 `_RUFNAME`-Knoten unter `NAME` (wird bei späteren Importen häufiger).

**Entscheidung:** `_RUFNAME` wird als `Name.call_name` gespeichert.

**Konsequenzen:**
- Rufname bleibt erhalten
- Pro `NAME`-Eintrag ein `call_name`

---

## DEC-016: `_STAT`/`_MARR`/`_FREL` als Warnung

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 1 `_STAT NOT MARRIED`, 1 `_MARR N`, 2 `_FREL step`. Semantik unklar.

**Entscheidung:** Werden in `RawData` gesichert und als `special_family_warnings` im Importbericht gemeldet. Keine Interpretation.

**Konsequenzen:**
- Keine automatische Gleichsetzung
- Keine erfundenen Beziehungen
- Warnung für Redaktion

---

## DEC-017: `_TODO` bleibt in `RawData`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** 46 `_TODO`-Einträge, davon ~35 „Taufpate verlinken".

**Entscheidung:** `_TODO` bleibt in `RawData`. Keine Modell-Erweiterung.

**Konsequenzen:**
- Workflow bleibt erhalten
- Keine Modell-Komplexität
- Spätere Erweiterung möglich

---

## DEC-018: `StrEnum` statt `str, Enum`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** Alle Enums erbten von `str, Enum`.

**Entscheidung:** Alle Enums erben von `StrEnum` (ab Python 3.11).

**Konsequenzen:**
- `str(Sex.MALE)` gibt `"M"` (nicht `"Sex.MALE"`)
- Konsistent mit `requires-python = ">=3.11"`

---

## DEC-019: `person.occupations` entfernt

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** `OCCU` wird als Event importiert.

**Entscheidung:** `Person.occupations` wird entfernt. Convenience über `OFBData.get_occupations_for_person()`.

**Konsequenzen:**
- Keine Redundanz
- Berufe über `Event(type=OCCUPATION)`

---

## DEC-020: `ImportReport.special_family_warnings`

**Datum:** 20.11.2026
**Status:** Entschieden

**Kontext:** `_STAT`/`_MARR`/`_FREL` sollen gemeldet werden.

**Entscheidung:** Neue Liste `special_family_warnings` im `ImportReport`.

**Konsequenzen:**
- Klare Trennung von Validierungswarnungen
- Redaktion sieht besondere Familien

---

## DEC-021: Datenschutzfilter mit 4 Parametern

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Vor dem Public Export müssen Daten gefiltert werden.

**Entscheidung:** Vier Filter-Parameter:
1. `max_age_years` (Default: 120) – ohne Todesdatum → gilt als verstorben ab 120
2. `embargo_years` (Default: 30) – Sperrfrist nach Tod
3. `exclude_unknown_dates` (Default: false) – weder Geburt noch Tod → ausschließen
4. `exclude_events_with_excluded_person` (Default: false) – Ereignisse mit ausgeschlossener Person → ausschließen

**Konsequenzen:**
- Filter sind opt-in (standardmäßig aus)
- Alle im Admin aktivierbar/deaktivierbar
- Heiraten sind ein Spezialfall von Ereignissen (kein separater Filter)

---

## DEC-022: Filter opt-in

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Filter sollen nicht standardmäßig aktiv sein.

**Entscheidung:** Alle Filter sind standardmäßig deaktiviert. Der Admin aktiviert sie bei Bedarf.

**Konsequenzen:**
- Keine Überraschungen beim Export
- Admin hat volle Kontrolle
- Default-Export enthält alle Daten

---

## DEC-023: `enabled`-Flag statt `null`

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Filter können deaktiviert sein.

**Entscheidung:** Jeder Filter hat ein `enabled`-Flag. `null` wird nicht verwendet.

**Konsequenzen:**
- Explizit: `enabled: false` ist klarer als `null`
- Erweiterbar: Später `value`, `description`, etc.
- Typsicher: Kein `null` vs. `false` vs. `0`-Durcheinander

**Beispiel:**
```json
{
  "max_age_years": { "enabled": false, "value": 120 },
  "embargo_years": { "enabled": false, "value": 30 },
  "exclude_unknown_dates": { "enabled": false },
  "exclude_events_with_excluded_person": { "enabled": false }
}
```

---

## DEC-024: Ereignisse mit ausgeschlossenen Personen ausschließen

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** Wenn eine Person ausgeschlossen ist, könnten ihre Ereignisse sie indirekt offenlegen.

**Entscheidung:** Ein Ereignis wird ausgeschlossen, wenn mindestens eine beteiligte Person ausgeschlossen ist.

**Konsequenzen:**
- Konservativ: Lieber zu viel ausschließen als zu viel offenlegen
- Heiraten sind ein Spezialfall (kein separater Filter)
- Gilt für alle Ereignisse (BIRT, CHR, DEAT, BURI, MARR, OCCU)

---

## DEC-025: `_UID` als primäre ID für Permalinks

**Datum:** 2026-11-20
**Status:** Entschieden

**Kontext:** GEDCOM-IDs (`I1`, `F1`, `S1`, `L1`) sind nicht garantiert stabil. Ahnenblatt kann sie bei Merge, Löschen oder Neuimport neu vergeben. Permalinks würden brechen.

**Entscheidung:** `_UID` (UUID) wird als primäre ID für Permalinks genutzt. `I1` bleibt Anzeige-ID.

| Objekt | Primäre ID (Permalink) | Anzeige-ID |
|---|---|---|
| Person | `_UID` | `I1` |
| Familie | `_UID` | `F1` |
| Quelle | `_UID` | `S1` |
| Ort | `_UID` | `L1` |
| Event | – | `EV1` (intern) |
| Beziehung | – | `REL1` (intern) |

**Konsequenzen:**
- Importer liest `_UID` aus GEDCOM (549× vorhanden)
- Modell bekommt `uid`-Feld (oder `id` = `_UID`, `display_id` = `I1`)
- Permalinks nutzen `_UID`
- Events und Beziehungen haben keine Permalinks (Teil von Person/Familie)
- Umbau von Modell, Importer, Tests nötig
