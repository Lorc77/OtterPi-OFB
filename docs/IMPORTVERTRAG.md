# Importvertrag: GEDCOM 5.5.1 → OtterPi-OFB Modelle

**Status:** Fachlich geprüft; Implementierung ausstehend
**Gilt für:** GEDCOM 5.5.1 als primäres Importformat
**Ziel:** Verlustfreie Übernahme der Ahnenblatt-Exportdaten in das interne Datenmodell

---

## 1. Importphasen

Der Import läuft in **5 klar getrennten Phasen** ab:

```
Phase 1: GEDCOM einlesen und Rohdaten sichern
Phase 2: Basisdatensätze anlegen (Orte, Quellen, Personen, Familien)
Phase 3: Ereignisse anlegen
Phase 4: Referenzen und Belege auflösen
Phase 5: Validieren und Importbericht erstellen
```

### Phase 1: GEDCOM einlesen und Rohdaten sichern

**Ziel:** Den vollständigen GEDCOM-Datensatzbaum parsen und als `RawData`-Struktur sichern.

| Aktion | Beschreibung |
|--------|-------------|
| Datei lesen | Zeile für Zeile mit `utf-8-sig` Encoding |
| Datensätze erkennen | `0 @ID@ TAG` Strukturen |
| `RawData` erstellen | Für jeden Datensatz: `source_format="GEDCOM 5.5.1"` |
| `RawNode`-Baum aufbauen | Alle Tags, Werte, Ebenen und Kinder erhalten |
| Unbekannte Tags markieren | Als Warnung in `RawData.warnings` |
| IDs sammeln | Für spätere Referenzauflösung |

**ID-Konvention:**
- `RawData.original_id` = **Originalschreibweise** mit `@`, z.B. `"@I1@"`
- Interne Modell-ID = **normalisiert** ohne `@`, z.B. `"I1"`
- Beide Werte werden gespeichert, die Zuordnung ist eindeutig

**Verlustfreie Übernahme (Definition):**
- Die **vollständige ursprüngliche GEDCOM-Struktur** wird in `RawData` bewahrt
- **Alle Tags, Werte, Reihenfolgen und Hierarchien** bleiben erhalten
- Die Rohdatenstruktur bewahrt **auch bekannte Tags** und deren Originalwerte, nicht nur unbekannte
- Unbekannte Tags werden als `RawNode`-Baum gespeichert (nicht nur als Warnung)
- Ein unbekannter Tag wird **nicht zwangsläufig als Fehler** behandelt
- Die Erhaltung hängt **nicht davon ab**, ob der Tag in der Warnungsliste erscheint
- Normalisierte Modellwerte sind **zusätzliche Interpretationen** der Originaldaten
- Ein nicht interpretierbarer Wert darf **nicht stillschweigend verworfen** oder durch einen geratenen Wert ersetzt werden

### Phase 2: Basisdatensätze anlegen

**Reihenfolge:** Orte → Quellen → Personen → Familien

#### Orte (`_LOC` → `Place`)

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @L1@ _LOC` | `Place.id` | `"L1"` (ohne `@`) |
| `1 NAME` | `Place.name` | Direkt |
| `1 MAP` | - | Unterknoten prüfen |
| `2 LATI` | `Place.latitude` | Als `float` parsen, Vorzeichen beachten! |
| `2 LONG` | `Place.longitude` | Als `float` parsen, Vorzeichen beachten! |
| `1 _GOV` | `Place.gov_id` | Direkt |
| `1 POST` | `Place.postal_code` | Direkt |
| `1 NOTE` | `Place.notes` | Direkt |
| `1 FORM` | - | In `RawData` sichern |

**Koordinaten-Vorzeichenregel (WICHTIG):**

| Richtung | Beispiel | Ergebnis |
|----------|----------|----------|
| N (Nord) | `N 50.123` | `+50.123` |
| S (Süd) | `S 50.123` | `-50.123` |
| E (Ost) | `E 10.456` | `+10.456` |
| W (West) | `W 10.456` | `-10.456` |

- `N` und `E` → positive Werte
- `S` und `W` → negative Werte
- Ohne Richtungsbuchstabe → Wert wird als positiv interpretiert

**Fehlerregeln:**
- Koordinaten nicht parsebar → `float` bleibt `None`, Original in `RawData` sichern
- Kein `NAME` → `Place.name = ""`, Warnung

#### Quellen (`SOUR` → `Source`)

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @S1@ SOUR` | `Source.id` | `"S1"` (ohne `@`) |
| `1 TITL` | `Source.title` | Direkt |
| `1 ABBR` | `Source.abbreviation` | Direkt |
| `1 AUTH` | `Source.author` | Direkt |
| `1 PUBL` | `Source.publication` | Direkt |
| `1 NOTE` | - | In `RawData` sichern |

**Fehlerregeln:**
- Kein `TITL` → `Source.title = ""`, keine Warnung (Titel können fehlen)

#### Personen (`INDI` → `Person`)

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @I1@ INDI` | `Person.id` | `"I1"` (ohne `@`) |
| `1 NAME` | `Name` | Erster NAME = primärer Name |
| `2 GIVN` | `Name.given` | Direkt |
| `2 SURN` | `Name.surname` | Direkt |
| `1 NAME` (weitere) | `Name(type="variant")` | Weitere Namen als Varianten |
| `1 SEX` | `Person.sex` | `M`→`MALE`, `F`→`FEMALE`, sonst `UNKNOWN` |
| `1 OCCU` | `Person.occupations` | Liste, mehrere Einträge möglich |
| `1 RELI` | `Person.religion` | Direkt |
| `1 NOTE` | `Person.notes` | Liste |
| `1 RIN` | - | **NICHT** als `original_id`! In `RawData` sichern |
| `1 _UID` | - | In `RawData` sichern |
| `1 FAMC` | `Person.child_in` | Familie als Kind (in Phase 4 auflösen) |
| `1 FAMS` | `Person.families` | Familie als Partner (in Phase 4 auflösen) |
| `1 SOUR` | - | In Phase 4 als `SourceCitation` |

**Namensregeln:**
- Erster `NAME`-Eintrag → `Name(type="primary")`
- Weitere `NAME`-Einträge → `Name(type="variant")`
- `Name.full` = Originaltext des NAME-Feldes
- `Name.given` = Wert aus `GIVN` (falls vorhanden)
- `Name.surname` = Wert aus `SURN` (falls vorhanden)
- `Name.prefix`/`Name.suffix` = Werte aus `NPFX`/`NSFX` (falls vorhanden)

**Spitznamen (`NICK`):**
- `NICK` wird als eigener `Name`-Eintrag mit `type="nickname"` gespeichert
- `Name.given` = Spitzname
- `Name.full` = Originaltext des NICK-Feldes
- **NICHT** mit dem regulären Vornamen vermischen!

**Geschlechtsregeln:**
- `M` → `Sex.MALE`
- `F` → `Sex.FEMALE`
- Alles andere (auch leer) → `Sex.UNKNOWN`
- Originalwert in `RawData` sichern

#### Familien (`FAM` → `Family`)

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @F1@ FAM` | `Family.id` | `"F1"` (ohne `@`) |
| `1 HUSB` | `FamilyPartner(person_id, role="HUSB")` | In Phase 4 auflösen |
| `1 WIFE` | `FamilyPartner(person_id, role="WIFE")` | In Phase 4 auflösen |
| `1 CHIL` | `Family.children` | In Phase 4 auflösen |
| `1 MARR` | `Event(type=MARRIAGE)` | In Phase 3 anlegen |
| `1 NOTE` | `Family.notes` | Direkt |
| `1 SOUR` | - | In Phase 4 als `SourceCitation` |

### Phase 3: Ereignisse anlegen

**Unterstützte Ereignistypen:**

| GEDCOM-Tag | `EventType` |
|-----------|-------------|
| `BIRT` | `BIRTH` |
| `CHR` | `CHRISTENING` |
| `DEAT` | `DEATH` |
| `BURI` | `BURIAL` |
| `MARR` | `MARRIAGE` |
| `OCCU` | `OCCUPATION` |
| `RESI` | `RESIDENCE` |
| (andere) | `OTHER` |

**Ereignis-IDs deterministisch vergeben:**
- Format: `EV1`, `EV2`, `EV3`, ...
- **Reihenfolge im Quelldatensatz** bestimmt die ID-Vergabe
- Gleiche Quelldatei → gleiche IDs (reproduzierbar)
- Alle Verweise auf ein Ereignis verwenden dieselbe ID

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `DATE` | `Event.date` | Als `DateValue` parsen |
| `PLAC` | `Event.place` | Orts-ID aus Lookup (in Phase 4) |
| `SOUR` | - | In Phase 4 als `SourceCitation` |
| `NOTE` | `Event.notes` | Direkt |
| `CAUS` | `Event.causes` | Direkt |
| `AGE` | - | In `RawData` sichern |

**Datums-Parsing (`DATE` → `DateValue`):**

| GEDCOM-Format | `DateType` | `date1` | `date2` | `year`/`month`/`day` |
|--------------|------------|---------|---------|----------------------|
| `12 APR 1842` | `EXACT` | - | - | `year=1842`, `month=4`, `day=12` |
| `ABT 1635` | `APPROXIMATE` | - | - | `year=1635` (wenn parsebar) |
| `BEF 1700` | `BEFORE` | - | - | `year=1700` (wenn parsebar) |
| `AFT 1700` | `AFTER` | - | - | `year=1700` (wenn parsebar) |
| `BET 1620 AND 1630` | `BETWEEN` | `"1620"` | `"1630"` | - |
| `FROM 1620 TO 1630` | `RANGE` | `"1620"` | `"1630"` | - |
| (unbekannt) | `UNKNOWN` | - | - | - |

**Hinweis zu `date1`/`date2`:**
- Die genauen Typen dieser Felder richten sich nach der tatsächlichen Definition in `src/models/event.py`
- Falls sie als `str` definiert sind, werden die Rohwerte (`"1620"`, `"1630"`) gespeichert
- Falls sie als `DateValue`-Objekte definiert sind, werden die Werte entsprechend geparst
- Die tatsächliche Typisierung wird vor der Implementierung geprüft

**Hinweis zu `year`/`month`/`day`:**
- Diese strukturierten Werte werden NUR gesetzt, wenn die Interpretation eindeutig ist
- Bei unsicherer Interpretation: keine erfundenen Teilwerte setzen
- `original` bleibt in jedem Fall unverändert

**Ereignis-Zuordnung:**
- `BIRT`, `CHR`, `DEAT`, `BURI` → `Event.participants` = Person
- `MARR` → `Event.participants` = beide Partner
- Person erhält `events`-Liste mit Ereignis-ID

### Phase 4: Referenzen und Belege auflösen

**Reihenfolge:**
1. Personen ↔ Familien (FAMC, FAMS, HUSB, WIFE, CHIL)
2. Personen ↔ Ereignisse (Event.participants, Person.events)
3. Familien ↔ Ereignisse (Family.marriage, Family.events, Event.families)
4. Ereignisse ↔ Orte (Event.place)
5. Beziehungen (_ASSO, _GODP)
6. Quellenbelege (SourceCitation)

#### Ereignisse ↔ Orte (Event.place)

**⚠️ OFFEN:** Die Zuordnung von `PLAC` zu `_LOC` muss anhand der echten GEDCOM-Datei geklärt werden.

**Regeln:**
- Es wird NICHT angenommen, dass Ortsnamen eindeutig sind
- Mehrere Orte können denselben Namen haben
- Eine Zuordnung erfolgt nur, wenn sie eindeutig nachvollziehbar ist
- Mehrdeutige Zuordnungen werden als Warnung protokolliert, nicht stillschweigend entschieden
- Die konkrete Zuordnungsstrategie wird nach Analyse der echten Datei festgelegt

#### Beziehungen (`_ASSO` → `Relation`)

**Richtung nach Modellkonvention:**

```
person_id         = Die Person, auf die sich die Beziehung bezieht
related_person_id = Die verknüpfte Person (in der Beziehungsrolle)
event_id          = Das zugehörige Ereignis (z.B. Taufe)
```

**Für Patenschaften:**
- `person_id` = das Kind (die getaufte Person)
- `related_person_id` = die Patenperson
- `event_id` = das Taufereignis

**⚠️ OFFEN:** Die tatsächliche `_ASSO`-Struktur in der echten GEDCOM-Datei muss vor der Implementierung geprüft werden. Insbesondere:
- Auf welcher Ebene stehen `_ASSO`, `RELA` und mögliche `SOUR`-Unterknoten?
- Wie ist die Verschachtelung in der Exportdatei?
- Wie werden Quellen unter `_ASSO` korrekt zugeordnet?

Die Umsetzung der Quellenbelege unter `_ASSO` erfolgt erst nach Klärung der tatsächlichen Struktur.

| GEDCOM-Struktur | Modell-Feld | Mapping |
|----------------|-------------|---------|
| `2 _ASSO @I17@` (unter CHR) | `Relation.person_id` | Die Person des übergeordneten Ereignisses |
| `2 _ASSO @I17@` (Wert) | `Relation.related_person_id` | `"I17"` |
| `3 RELA Godparent` | `Relation.type` | `GODPARENT` |
| `3 RELA (anderer)` | `Relation.type` | `OTHER` |
| `3 RELA (anderer)` | `Relation.role_original` | Original-Wert |
| - | `Relation.event_id` | ID des übergeordneten Ereignisses |
| - | `Relation.is_structured` | `True` |

**WICHTIG:** Nicht jede `_ASSO` ist automatisch eine Patenschaft!
- `RELA Godparent` → `RelationType.GODPARENT`
- Andere `RELA`-Werte → `RelationType.OTHER` + `role_original`
- Keine `RELA` → `RelationType.OTHER`, Warnung

#### Freitext-Paten (`_GODP` ohne `_ASSO`)

| GEDCOM-Struktur | Modell-Feld | Mapping |
|----------------|-------------|---------|
| `2 _GODP (Text)` | `Relation.note` | Originaltext |
| - | `Relation.is_structured` | `False` |
| - | `Relation.related_person_id` | `None` (keine verknüpfte Person) |
| - | `Relation.type` | `GODPARENT` |

**WICHTIG:**
- `related_person_id = None` (nicht `""`!)
- `validate_all()` muss `None` als "keine verknüpfte Person" behandeln
- Keine automatische Personenzuordnung!

#### Quellenbelege (`SOUR` → `SourceCitation`)

| Ebene | `target_type` | `target_id` |
|-------|---------------|-------------|
| `1 SOUR` unter `INDI` | `"person"` | Personen-ID |
| `1 SOUR` unter `FAM` | `"family"` | Familien-ID |
| `2 SOUR` unter Ereignis (z.B. `BIRT`) | `"event"` | Ereignis-ID |
| `2 SOUR` unter `_ASSO` | `"relation"` | Beziehungs-ID |

| GEDCOM-Tag | Modell-Feld |
|-----------|-------------|
| `PAGE` | `SourceCitation.page` |
| `QUAY` | `SourceCitation.quality` |
| `TEXT` | `SourceCitation.text` |
| `NOTE` | `SourceCitation.note` |

**WICHTIG:** Quellenbelege bleiben auf ihrer ursprünglichen Ebene! Ein `SOUR` unter `BIRT` wird dem Geburtsereignis zugeordnet, NICHT der Person.

### Phase 5: Validieren und Importbericht erstellen

**Nach Abschluss aller Phasen:**
1. `ofb.validate_all()` ausführen
2. Fehler und Warnungen ausgeben

**Importbericht enthält:**

| Kennzahl | Beschreibung |
|----------|-------------|
| Personen | Anzahl importierter Personen |
| Familien | Anzahl importierter Familien |
| Ereignisse | Anzahl importierter Ereignisse |
| Quellen | Anzahl importierter Quellen |
| Orte | Anzahl importierter Orte |
| Quellenbelege | Anzahl der `SourceCitation`-Einträge |
| Strukturierte Beziehungen | Anzahl der `Relation`-Objekte mit `is_structured=True` |
| _GODP-Texteinträge | Anzahl der tatsächlichen `_GODP`-Felder |
| _GODP ohne strukturierte Verknüpfung | Anzahl der `Relation` mit `is_structured=False` |
| Ungültige Referenzen | Fehler aus `validate_all()` |
| Unbekannte Tags | Liste der nicht erkannten GEDCOM-Tags |
| Parse-Warnungen | Nicht interpretierte Datumsangaben, etc. |
| Nicht normalisierte Datensätze | Anzahl der Datensätze, die wegen Fehlern übersprungen wurden |

**Hinweis:** Die Zahlen für `_GODP`-Texteinträge und strukturierte Patenverknüpfungen werden **getrennt** gezählt und im Bericht separat ausgewiesen.

---

## 2. Test-Erwartungen für `Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

| Kennzahl | Erwartung |
|----------|-----------|
| Personen | 547 |
| Familien | 148 |
| Quellen | 19 |
| Orte | 23 |
| Strukturierte Patenverknüpfungen | 166 |
| _GODP-Texteinträge | 39 |
| _GODP ohne strukturierte Verknüpfung | 35 |

**Wichtig:** Diese Werte sind **Test-Erwartungen** für diese spezifische Exportdatei, keine fest einprogrammierten Regeln. Sie dienen als Regressionstests. Die tatsächlichen Zahlen müssen anhand der echten GEDCOM-Datei verifiziert werden.

---

## 3. Fehler- und Warnungsregeln

| Situation | Typ | Aktion |
|-----------|-----|--------|
| Unbekannter Tag | Warnung | In `RawData` sichern (als `RawNode`), Import fortsetzen |
| Nicht parsebares Datum | Warnung | `original` erhalten, `type=UNKNOWN`, Import fortsetzen |
| Unbekanntes Geschlecht | Warnung | `Sex.UNKNOWN`, Original in `RawData` |
| Nicht auflösbare Ortsreferenz | Fehler | In `validate_all()` melden |
| Nicht auflösbare Personen-/Familienreferenz | Fehler | In `validate_all()` melden |
| `_GODP` ohne `_ASSO` | Kein Fehler | Als `Relation(is_structured=False)` speichern |
| Fehlendes `DEAT` bei vorhandenem `BURI` | Kein Fehler | Normaler Fall |
| Mehrere `NAME`-Einträge | Kein Fehler | Als `Name(type="variant")` speichern |
| `related_person_id=None` bei Freitext | Kein Fehler | `validate_all()` behandelt `None` korrekt |

---

## 4. Architekturregeln

| Regel | Beschreibung |
|-------|-------------|
| Ahnenblatt ist Master | Ahnenblatt bleibt die führende genealogische Datenquelle |
| Read-only-Publikation | Die Webanwendung ist ausschließlich Präsentationsschicht |
| Formatneutralität | Das interne Modell ist unabhängig von GEDCOM 5.5.1, 7.0 oder XML |
| Verlustfreie Übernahme | Die vollständige GEDCOM-Struktur wird in `RawData` bewahrt; normalisierte Werte sind zusätzliche Interpretationen |
| Quellenzuordnung | Jede Quellenzuordnung bleibt ihrem konkreten Ziel (Person, Ereignis, Familie, Beziehung) zugeordnet |
| BURI ohne DEAT | Ein Begräbnis ohne Todesdatum ist kein Datenfehler; kein künstliches DEAT-Ereignis erzeugen |
| _GODP-Freitext | Freitext wird als `Relation(is_structured=False)` gespeichert, ohne automatische Personenzuordnung |
| _ASSO-Klassifikation | Nur `RELA Godparent` → `RelationType.GODPARENT`; andere Rollen bleiben `OTHER` |
| Koordinaten | `S` und `W` ergeben negative Werte; `N` und `E` ergeben positive Werte |

---

## 5. Offene Punkte (vor Importer-Implementierung zu klären)

| Punkt | Status |
|-------|--------|
| `_ASSO`-Zuordnung am echten GEDCOM-Export prüfen | ⏳ Muss mit echter Datei getestet werden |
| `PLAC` → `_LOC`-Zuordnung prüfen | ⏳ Muss mit echter GEDCOM-Struktur geklärt werden |
| `Name.type="nickname"` dokumentieren | ✅ Erlaubt (freier String) |
| `related_person_id=None` | ✅ Funktioniert, getestet |
| `EventType.MARRIAGE`-Vergleich | ✅ Korrigiert |
| `date1`/`date2` Typen | ⏳ Vor Implementierung prüfen |
