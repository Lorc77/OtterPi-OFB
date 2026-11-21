> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Importvertrag: GEDCOM 5.5.1 → OtterPi-OFB Modelle

**Status:** Fachlich freigegeben; Importer implementiert (131/131 Tests bestanden)
**Gilt für:** GEDCOM 5.5.1 als primäres Importformat
**Ziel:** Verlustfreie Übernahme der Ahnenblatt-Exportdaten in das interne Datenmodell

**Freigabebedingungen (gemäß ChatGPT-Review):**

Der Importvertrag ist als fachliche Grundlage für die Implementierung freigegeben, unter folgenden Bedingungen:

1. `TO 1639` bleibt im Originalwert erhalten. Die Normalisierung als `RANGE` darf nur erfolgen, wenn sie mit dem Datenmodell und der dokumentierten Interpretationsregel konsistent ist. Bei Unsicherheit wird `UNKNOWN` verwendet und eine Warnung ausgegeben.
2. Die vollständige Kompatibilität des Importvertrags muss durch die Implementierung und Integrationstests nachgewiesen werden.
3. Alle Originalknoten müssen einschließlich bekannter und unbekannter Tags, Werte, Ebenen, Reihenfolge und Hierarchie in `RawData` erhalten bleiben. Textfortsetzungen durch `CONC` und `CONT` sind korrekt zu interpretieren.
4. Die dokumentierten Kennzahlen dienen als Regressionserwartungen für die konkrete GEDCOM-Datei. Abweichungen müssen im Test nachvollziehbar erklärt werden.
5. Die Implementierung erfolgt in fünf Phasen mit Tests für Referenzauflösung, Quellenzuordnung, Datumsvarianten, `_ASSO`, `_GODP`, leere `SOUR`-Knoten, `PLAC` → `_LOC` und Rohdaten-Erhaltung.

**Abnahmekriterien für die Implementierung:**

1. Originalwerte und Rohdatenstruktur bleiben erhalten; unbekannte Tags sowie `CONC` und `CONT` werden berücksichtigt.
2. Datumsnormalisierung erfolgt nur, wenn sie mit dem Modell und der fachlichen Semantik konsistent ist. Unsichere Interpretationen bleiben als Originalwert erhalten und werden nachvollziehbar protokolliert.
3. Integrationstests prüfen die Verknüpfungen zwischen Personen, Familien, Ereignissen, Orten, Quellen und Beziehungen.
4. Die bekannten Kennzahlen der Referenzdatei dienen als Regressionserwartungen. Abweichungen sind zu erklären und dürfen nicht stillschweigend ignoriert werden.
5. Die Implementierung folgt den fünf dokumentierten Phasen in Abhängigkeitsreihenfolge: Rohdaten parsen, Grundobjekte anlegen, Ereignisse anlegen, Referenzen und Quellenzuordnungen auflösen, anschließend validieren und den Importbericht erzeugen.

Der Import gilt erst dann als technisch abgenommen, wenn die Tests tatsächlich ausgeführt wurden, ihre Ergebnisse dokumentiert sind und offene Abweichungen nachvollziehbar bewertet wurden.

## Implementierungsstatus

### Phase 1: GEDCOM-Parser (✅ Abgeschlossen)

Der Parser liest GEDCOM 5.5.1 und 7.0, erhält die vollständige Rohdatenstruktur und erkennt:
- Header, Trailer, Records, Top-Level-Knoten
- Doppelte IDs (als `duplicate_record` in `root_order`)
- Datensätze ohne Typ (als `error_record` in `root_order`)
- Level-Sprünge, fehlende Tags, ungültige Level
- `CONC`/`CONT` als Textfortsetzungen
- Unbekannte Tags in Header, Trailer und allen Records

### Phase 2: GEDCOM-Importer (✅ Abgeschlossen)

Der Importer überführt GEDCOM-Daten in das OFB-Datenmodell:
- Orte (`_LOC` → `Place`)
- Quellen (`SOUR` → `Source`)
- Personen (`INDI` → `Person`)
- Familien (`FAM` → `Family`)
- Ereignisse (`BIRT`, `CHR`, `DEAT`, `BURI`, `MARR`)
- Beziehungen (`_ASSO` → `Relation`, `_GODP` → `Relation` mit `is_structured=False`)
- Quellenzuordnungen (`SOUR` → `SourceCitation`)

### Importbericht

Das Skript `tools/import_gedcom_report.py` erstellt einen detaillierten Importbericht mit:
- Grundzählungen (Personen, Familien, Ereignisse, Quellen, Orte)
- Detailzählungen (Beziehungen, Quellenzuordnungen, _GODP-Freitexte)
- SOUR-Knoten ohne Quellen-ID
- Unbekannte Tags
- Parser-Fehler und -Warnungen
- Validierungsfehler und -Warnungen
- Gesamtstatus

### Bekannte Einschränkungen

1. **Unbekannte Tags:** 8 Tags werden nicht normalisiert, bleiben aber in `RawData` erhalten
2. **Weitere Ereignistypen:** BIRT, CHR, DEAT, BURI, MARR, OCCU werden als strukturierte Events importiert
3. **Datumsvalidierung:** Ungültige Kalendertage werden nicht vollständig abgefangen
4. **Ortskoordinaten:** 21 von 23 Orten haben Koordinaten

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

Der Begriff "verlustfrei" bedeutet für OtterPi-OFB:

1. **Strukturelle Erhaltung:** Der vollständige GEDCOM-Knotenbaum wird in `RawData` bewahrt - alle Tags, Werte, Hierarchien, Ebenen und Reihenfolgen.
2. **Normalisierung:** Zusätzlich werden die erkannten Informationen in die fachlichen Modellfelder überführt.
3. **Nicht bytegenau:** Es wird **nicht** behauptet, dass die Originaldatei bytegenau reproduzierbar ist. `RawData` bewahrt die strukturierte Darstellung, nicht das exakte Textformat.

**Textfortsetzungen:**
- `CONC` (Concatenation) bedeutet: Der Text wird direkt fortgesetzt (ohne Leerzeichen)
- `CONT` (Continued) bedeutet: Der Text wird in der nächsten Zeile fortgesetzt (mit Zeilenumbruch)
- Beide müssen beim Interpretieren von Texten korrekt behandelt werden
- Die Originalknoten bleiben in `RawData` erhalten

### Phase 2: Basisdatensätze anlegen

**Reihenfolge:** Orte → Quellen → Personen → Familien

#### Orte (`_LOC` → `Place`)

**Bestätigte Struktur aus der echten GEDCOM-Datei:**

```
0 @L1@ _LOC
1 NAME Hopfgarten/Thüringen
1 _POST 99428
1 _GOV HOPTE1JO50OX
1 MAP
2 LATI N50.9868888888889
2 LONG E11.2197777777778
1 _STAE Thüringen
1 _CTRY Deutschland
```

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @L1@ _LOC` | `Place.id` | `"L1"` (ohne `@`) |
| `1 NAME` | `Place.name` | Direkt |
| `1 _POST` | `Place.postal_code` | Direkt (NICHT `POST`) |
| `1 _GOV` | `Place.gov_id` | Direkt |
| `1 _STAE` | `Place.state` | Direkt (NICHT `STATE`) |
| `1 _CTRY` | `Place.country` | Direkt (NICHT `COUNTRY`) |
| `1 MAP` | - | Unterknoten prüfen |
| `2 LATI` | `Place.latitude` | Als `float` parsen, Vorzeichen beachten! |
| `2 LONG` | `Place.longitude` | Als `float` parsen, Vorzeichen beachten! |
| `1 NOTE` | `Place.notes` | Direkt |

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

**Gemessene Werte für die Testdatei:**
- 23 `_LOC`-Datensätze
- 23 haben `NAME`
- 23 haben `_CTRY`
- 21 haben `_POST`, `_GOV`, `_STAE`
- 21 haben `MAP` mit Koordinaten
- 2 haben keine Koordinaten (`@L16@` Franken, `@L17@` Schwaben)

#### Quellen (`SOUR` → `Source`)

**Bestätigte Struktur aus der echten GEDCOM-Datei:**

```
0 @S4@ SOUR
1 TITL Kirchenbuch Hopfgarten/Thüringen 1639–1782, K 15/61-1
1 ABBR Kirchenbuch Hopfgarten/Thüringen 1639–1782, K 15/61-1
```

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @S1@ SOUR` | `Source.id` | `"S1"` (ohne `@`) |
| `1 TITL` | `Source.title` | Direkt |
| `1 ABBR` | `Source.abbreviation` | Direkt |
| `1 AUTH` | `Source.author` | Direkt |
| `1 PUBL` | `Source.publication` | Direkt |
| `1 NOTE` | - | In `RawData` sichern |

**Fehlerregeln:**
- Kein `TITL` → `Source.title = ""`, keine Warnung

**Gemessene Werte für die Testdatei:**
- 19 `SOUR`-Datensätze

#### Personen (`INDI` → `Person`)

**Bestätigte Struktur aus der echten GEDCOM-Datei:**

```
0 @I1@ INDI
1 RIN AB:I1
1 _UID 37E0D2A3534D44F9BAD24919F11B1CB736B4
1 NAME Catharina /SCHELL/
2 GIVN Catharina
2 SURN SCHELL
1 SEX F
1 NAME /SCHELLE/
2 SURN SCHELLE
2 TYPE unified
...
```

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @I1@ INDI` | `Person.id` | `"I1"` (ohne `@`) |
| `1 NAME` (erster) | `Name(type="primary")` | Primärer Name |
| `1 NAME` (weitere) | `Name(type="variant")` | Namensvarianten |
| `2 GIVN` | `Name.given` | Direkt |
| `2 SURN` | `Name.surname` | Direkt |
| `2 NICK` | `Name(type="nickname")` | Spitzname |
| `2 _MARNM` | `Name.married_name` | Ehename (nicht Mädchenname) |
| `2 _RUFNAME` | `Name.call_name` | Rufname |
| `2 NPFX` | `Name.prefix` | Titel (z.B. "Mag.") |
| `2 NSFX` | `Name.suffix` | Suffix |
| `1 SEX` | `Person.sex` | `M`→`MALE`, `F`→`FEMALE`, sonst `UNKNOWN` |
| `1 OCCU` | `Event(type=OCCUPATION)` | In Phase 3 anlegen (mit `Event.value`) |
| `1 RELI` | `Person.religion` | Direkt |
| `1 NOTE` | `Person.notes` | Liste |
| `1 RIN` | - | In `RawData` sichern (NICHT als `original_id`!) |
| `1 _UID` | - | In `RawData` sichern |
| `1 FAMC` | `Person.child_in` | In Phase 4 auflösen |
| `1 FAMS` | `Person.families` | In Phase 4 auflösen |
| `1 SOUR` | - | In Phase 4 als `SourceCitation` |
| `1 CHAN` | - | In `RawData` sichern (Änderungsdatum) |
| `1 _CREA` | - | In `RawData` sichern (Erstellungsdatum) |
| `1 _INET` | - | In `RawData` sichern (Internet-Info) |

**Namensregeln:**
- Erster `NAME`-Eintrag → `Name(type="primary")`
- Weitere `NAME`-Einträge → `Name(type="variant")`
- `Name.full` = Originaltext des NAME-Feldes
- `Name.given` = Wert aus `GIVN` (falls vorhanden)
- `Name.surname` = Wert aus `SURN` (falls vorhanden)
- `Name.married_name` = Wert aus `_MARNM` (Ehename)
- `Name.call_name` = Wert aus `_RUFNAME` (Rufname)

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

**Gemessene Werte für die Testdatei:**
- 547 `INDI`-Datensätze
- 76 `_MARNM` (Ehename)
- 1 `_RUFNAME` (Rufname)
- 46 `_TODO` (Workflow, bleibt in `RawData`)

#### Familien (`FAM` → `Family`)

**Bestätigte Struktur aus der echten GEDCOM-Datei:**

```
0 @F1@ FAM
1 HUSB @I4@
1 WIFE @I95@
1 CHIL @I485@
1 CHIL @I3@
...
1 MARR
2 DATE ABT 1635
2 NOTE geschätzt
2 SOUR
3 QUAY 0
```

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `0 @F1@ FAM` | `Family.id` | `"F1"` (ohne `@`) |
| `1 HUSB` | `FamilyPartner(person_id, role="HUSB")` | In Phase 4 auflösen |
| `1 WIFE` | `FamilyPartner(person_id, role="WIFE")` | In Phase 4 auflösen |
| `1 CHIL` | `Family.children` | In Phase 4 auflösen |
| `2 _FREL` | - | In `RawData` sichern (z.B. "step") |
| `1 MARR` | `Event(type=MARRIAGE)` | In Phase 3 anlegen |
| `1 NOTE` | `Family.notes` | Direkt |
| `1 SOUR` | - | In Phase 4 als `SourceCitation` |
| `1 _STAT NOT MARRIED` | - | In `RawData` sichern, Warnung |
| `1 _MARR N` | - | In `RawData` sichern, Warnung |

**Besondere Familienkonstellationen:**

```
1 CHIL @I128@
2 _FREL step
```
→ Möglicher Hinweis auf Stiefkind, aber als **Interpretation** zu kennzeichnen.

```
1 _STAT NOT MARRIED
1 _MARR N
```
→ Möglicher Hinweis auf "nicht verheiratet", aber die genaue Ahnenblatt-Semantik ist **nicht ausreichend geklärt**.

**Regel:**
- Alle diese Tags werden **vollständig in `RawData`** gesichert
- Sie werden im **Importbericht gezählt**
- Fachliche Interpretationen werden als **solche gekennzeichnet**
- **Keine automatische Gleichsetzung** von `_STAT NOT MARRIED` mit `_MARR N`
- `_FREL step` wird als Hinweis dokumentiert, aber **keine automatische Ableitung** einer Stiefkind-Beziehung ins Modell

**Gemessene Werte für die Testdatei:**
- 148 `FAM`-Datensätze
- 1 `_STAT NOT MARRIED`
- 1 `_MARR N`
- 2 `_FREL step`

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

| GEDCOM-Tag | Modell-Feld | Mapping |
|-----------|-------------|---------|
| `DATE` | `Event.date` | Als `DateValue` parsen |
| `PLAC` | `Event.place` | Direkt über `_LOC`-Referenz (siehe unten) |
| `SOUR` | - | In Phase 4 als `SourceCitation` |
| `NOTE` | `Event.notes` | Direkt |
| `CAUS` | `Event.causes` | Direkt |
| `AGE` | `Event.age` | z.B. "STILLBORN" |
| `ADDR` | `Event.address` | Kirchenadresse (z.B. "St. Vitus") |
| `RELI` | - | In `RawData` sichern (Religion) |

**Datums-Parsing (`DATE` → `DateValue`):**

| GEDCOM-Format | `DateType` | `date1` | `date2` | `year`/`month`/`day` |
|--------------|------------|---------|---------|----------------------|
| `12 APR 1842` | `EXACT` | - | - | `year=1842`, `month=4`, `day=12` |
| `ABT 1635` | `APPROXIMATE` | - | - | `year=1635` (wenn parsebar) |
| `BEF 1700` | `BEFORE` | - | - | `year=1700` (wenn parsebar) |
| `AFT 1700` | `AFTER` | - | - | `year=1700` (wenn parsebar) |
| `BET 1620 AND 1630` | `BETWEEN` | `"1620"` | `"1630"` | - |
| `FROM 1620 TO 1630` | `RANGE` | `"1620"` | `"1630"` | - |
| `MAY 1639` | `EXACT` | - | - | `year=1639`, `month=5` |
| `DEC 1631` | `EXACT` | - | - | `year=1631`, `month=12` |
| `TO 1639` | `RANGE` (nur bei Konsistenz) | - | `"1639"` | - |
| (unbekannt) | `UNKNOWN` | - | - | - |

**WICHTIG zu `TO 1639`:**

**Implementierungsregel für `TO 1639`:**
- `DateValue.original` wird IMMER mit `"TO 1639"` gefüllt
- Eine Normalisierung ist nur zulässig, wenn sowohl die **fachliche Semantik** als auch das **Zieldatenmodell** klar dazu passen
- Andernfalls wird der Wert als `UNKNOWN` mit Originaltext und Warnung erhalten
- Die Warnung sollte aussagen, dass die **Normalisierung unsicher** ist – nicht, dass der Originalwert verloren ging
- Auch bei `UNKNOWN` geht der ursprüngliche GEDCOM-Knoten **nicht verloren** (bleibt in `RawData`)

**Hinweis zu `date1`/`date2`:**
- Die Typen richten sich nach `src/models/event.py`
- Falls `str`: Rohwerte speichern
- Falls `DateValue`: entsprechend parsen

**Hinweis zu `year`/`month`/`day`:**
- Nur setzen, wenn die Interpretation eindeutig ist
- `original` bleibt in jedem Fall unverändert

**Ereignis-Zuordnung:**
- `BIRT`, `CHR`, `DEAT`, `BURI`, `OCCU` → `Event.participants` = Person
- `MARR` → `Event.participants` = beide Partner
- Person erhält `events`-Liste mit Ereignis-ID
- `OCCU` → `Event.value` = Berufstext (z.B. "Pfarrer")

**Gemessene Werte für die Testdatei:**
- `OCCU`: 27 (23 mit `SOUR`)
- `ADDR`: 195 (194 CHR, 1 DEAT)
- `AGE`: 11 (7 redundant mit `CAUS Totgeburt`)

### Phase 4: Referenzen und Belege auflösen

**Reihenfolge:**
1. Personen ↔ Familien (FAMC, FAMS, HUSB, WIFE, CHIL)
2. Personen ↔ Ereignisse (Event.participants, Person.events)
3. Familien ↔ Ereignisse (Family.marriage, Family.events, Event.families)
4. Ereignisse ↔ Orte (Event.place)
5. Beziehungen (_ASSO, _GODP)
6. Quellenbelege (SourceCitation)

#### Ereignisse ↔ Orte (Event.place) - GELÖST!

**WICHTIGE ERKENNTNIS:** `PLAC` hat einen **direkten `_LOC`-Unterknoten** auf Ebene 3:

```
2 PLAC Hopfgarten/Thüringen
3 _LOC @L1@
3 MAP
4 LATI N50.9868888888889
4 LONG E11.2197777777778
```

**Regel:** Der Wert des `_LOC`-Unterknotens (`@L1@`) wird direkt als `Event.place` verwendet (normalisiert zu `"L1"`).

**Kein Namensvergleich nötig!** Die Zuordnung ist eindeutig über die `_LOC`-ID.

**Fehlerfall:** Wenn `PLAC` keinen `_LOC`-Unterknoten hat, wird eine Warnung ausgegeben und der Ortsname in `RawData` gesichert. Es wird KEINE künstliche Orts-ID erzeugt.

**Gemessene Werte für die Testdatei:**
- 907 `PLAC`-Knoten mit direkter `_LOC`-Referenz
- 904 mit `MAP`-Unterknoten
- 3 ohne `MAP` (aber mit gültiger `_LOC`-Referenz)

#### Beziehungen (`_ASSO` → `Relation`)

**Bestätigte Struktur aus der echten GEDCOM-Datei (alle 166 Fälle):**

```
1 CHR (Ebene 1)
├── 2 DATE (Ebene 2)
├── 2 PLAC (Ebene 2)
│   └── 3 _LOC @L1@ (Ebene 3)
├── 2 SOUR @S4@ (Ebene 2)
│   ├── 3 PAGE (Ebene 3)
│   └── 3 QUAY (Ebene 3)
├── 2 _ASSO @I17@ (Ebene 2)
│   └── 3 RELA Godparent (Ebene 3)
├── 2 ADDR St. Vitus (Ebene 2) ← Geschwister von _ASSO!
├── 2 NOTE [Ludimoderator] (Ebene 2) ← Geschwister von _ASSO!
└── 2 RELI evangelisch (Ebene 2) ← Geschwister von _ASSO!
```

**WICHTIGE ERKENNTNIS:**
- `_ASSO` steht **immer** unter `CHR`
- `RELA` ist **immer** `Godparent` (alle 166 Fälle)
- `ADDR`, `NOTE`, `RELI` sind **Geschwister** von `_ASSO`, keine Kinder!
- Sie gehören zum `CHR`-Ereignis, nicht zur Relation

**Richtung nach Modellkonvention:**

```
person_id         = Das Kind (die Person des übergeordneten CHR-Ereignisses)
related_person_id = Die Patenperson (Wert des _ASSO)
event_id          = Das übergeordnete CHR-Ereignis
```

| GEDCOM-Struktur | Modell-Feld | Mapping |
|----------------|-------------|---------|
| `2 _ASSO @I17@` (unter CHR) | `Relation.person_id` | Person des übergeordneten Ereignisses |
| `2 _ASSO @I17@` (Wert) | `Relation.related_person_id` | `"I17"` |
| `3 RELA Godparent` | `Relation.type` | `GODPARENT` |
| - | `Relation.event_id` | ID des übergeordneten Ereignisses |
| - | `Relation.is_structured` | `True` |

**Regel:** `ADDR`, `NOTE`, `RELI` werden NICHT der Relation zugeordnet! Sie bleiben Teil des `RawData` des übergeordneten Ereignisses.

**Gemessene Werte für die Testdatei:**
- 166 `_ASSO`-Knoten
- Alle unter `CHR`
- Alle mit `RELA Godparent`
- 203 `CHR` gesamt
- 163 `CHR` mit `_ASSO`
- 39 `CHR` mit `_GODP`
- 4 `CHR` mit beiden
- 5 `CHR` ohne beides

#### Freitext-Paten (`_GODP` ohne `_ASSO`)

**Bestätigte Struktur aus der echten GEDCOM-Datei:**

```
1 CHR
├── 2 DATE
├── 2 _GODP (Freitext)
├── 2 SOUR
└── 2 RELI
```

| GEDCOM-Struktur | Modell-Feld | Mapping |
|----------------|-------------|---------|
| `2 _GODP (Text)` | `Relation.note` | Originaltext |
| - | `Relation.is_structured` | `False` |
| - | `Relation.related_person_id` | `None` (keine verknüpfte Person) |
| - | `Relation.type` | `GODPARENT` |

**WICHTIG:**
- `related_person_id = None` (nicht `""`!)
- `validate_all()` behandelt `None` korrekt
- Keine automatische Personenzuordnung!
- `_GODP` ist für Personen, die **noch nicht** im Datensatz sind (oder Information)
- Wenn die Person später angelegt wird, wird `_GODP` durch `_ASSO` ersetzt
- Die 4 Fälle mit `_GODP` + `_ASSO` sind **komplementär**, nicht redundant

**Gemessene Werte für die Testdatei:**
- 39 `_GODP`-Felder
- 35 ohne `_ASSO` (nur Freitext)
- 4 mit `_ASSO` (komplementär)
- Keine automatische Verknüpfung

#### Quellenbelege (`SOUR` → `SourceCitation`)

**WICHTIG:** In der Testdatei `Ortsfamilienbuch_Hopfgarten_initial_v551.ged` kommt `SOUR` als **Geschwisterknoten** von `_ASSO` unter dem Ereignis vor, nicht als Kind von `_ASSO`.

```
1 CHR
├── 2 SOUR @S4@      ← Quelle für das Ereignis
├── 2 _ASSO @I17@    ← Patenrelation
│   └── 3 RELA Godparent
```

**Regel:** Eine `SourceCitation` wird immer dem tatsächlichen fachlichen Ziel des ursprünglichen `SOUR`-Knotens zugeordnet:

| Ebene | `target_type` | `target_id` |
|-------|---------------|-------------|
| `1 SOUR` unter `INDI` | `"person"` | Personen-ID |
| `1 SOUR` unter `FAM` | `"family"` | Familien-ID |
| `2 SOUR` unter Ereignis (z.B. `BIRT`, `OCCU`) | `"event"` | Ereignis-ID |

| GEDCOM-Tag | Modell-Feld |
|-----------|-------------|
| `PAGE` | `SourceCitation.page` |
| `QUAY` | `SourceCitation.quality` |
| `TEXT` (direkt unter `SOUR`) | `SourceCitation.text` |
| `TEXT` (unter `DATA`) | `SourceCitation.text` |

**Gemessene Werte für die Testdatei:**
- 11 `TEXT` direkt unter `SOUR`
- 14 `TEXT` unter `DATA` (7 OCCU, 2 CHR, 1 BURI, 1 MARR)
| `NOTE` | `SourceCitation.note` |

**Hinweis:** `target_type="relation"` bleibt als allgemeine Modellfunktion bestehen, ist aber in der Testdatei nicht durch `SOUR`-unter-`_ASSO`-Strukturen belegt.

**WICHTIG:** Quellenbelege bleiben auf ihrer ursprünglichen Ebene! Ein `SOUR` unter `BIRT` oder `OCCU` wird dem jeweiligen Ereignis zugeordnet, NICHT der Person.

**Gemessene Werte für die Testdatei:**
- 23 von 27 `OCCU` haben `SOUR`

#### Leere SOUR-Referenzen (WICHTIGER SONDERFALL!)

**GEFUNDEN:** In der echten GEDCOM-Datei gibt es **237 leere `SOUR`-Knoten** ohne Quellen-ID:

```
2 SOUR
3 QUAY 0
```

**Verteilung:**
- 192 unter `BIRT`
- 41 unter `MARR`
- 4 unter `DEAT`

**Regel:** Diese Knoten sind **KEINE gültigen Quellenverweise**!
- Es wird **KEINE künstliche Quelle** wie `@VOID@` erzeugt
- Es wird **KEINE `SourceCitation`** mit erfundener ID erstellt
- Die vollständigen Originalknoten (inkl. `QUAY`) bleiben in `RawData`
- Sie werden im Importbericht gezählt
- Sie werden als Warnung/Hinweis vermerkt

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
| Strukturierte Beziehungen | Anzahl mit `is_structured=True` |
| _GODP-Texteinträge | Anzahl der tatsächlichen `_GODP`-Felder |
| Leere SOUR-Referenzen | Anzahl der leeren `SOUR`-Knoten |
| Ungültige Referenzen | Fehler aus `validate_all()` |
| Unbekannte Tags | Liste der nicht erkannten GEDCOM-Tags |
| Parse-Warnungen | Nicht interpretierte Datumsangaben, etc. |
| Besondere Familien | Anzahl `_STAT NOT MARRIED`, `_FREL step`, etc. (als `special_family_warnings`) |

---

## 2. Test-Erwartungen für `Ortsfamilienbuch_Hopfgarten_initial_v551.ged`

**Diese Werte wurden von ChatGPT und DeepSeek unabhängig gemessen!**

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
| Leere SOUR-Referenzen | 237 (192 BIRT, 41 MARR, 4 DEAT) |
| Ungültige Referenzen | 0 |
| `CHR` gesamt | 203 |
| `CHR` mit `_ASSO` | 163 |
| `CHR` mit `_GODP` | 39 |
| `CHR` mit beiden | 4 |
| `CHR` ohne beides | 5 |
| `ADDR` gesamt | 195 (194 CHR, 1 DEAT) |
| `OCCU` gesamt | 27 (23 mit `SOUR`) |
| `DATA` gesamt | 14 (7 OCCU, 2 CHR, 1 BURI, 1 MARR) |
| `AGE` gesamt | 11 (7 redundant mit `CAUS Totgeburt`) |
| `_MARNM` | 76 |
| `_RUFNAME` | 1 |
| `_STAT` | 1 |
| `_MARR` | 1 |
| `_FREL` | 2 |
| `_TODO` | 46 |

**Wichtig:** Diese Werte sind **Regressionserwartungen** für diese spezifische Exportdatei, keine allgemeinen Regeln.

---

## 3. Fehler- und Warnungsregeln

| Situation | Typ | Aktion |
|-----------|-----|--------|
| Unbekannter Tag | Warnung | In `RawData` sichern, Import fortsetzen |
| Nicht parsebares Datum | Warnung | `original` erhalten, `type=UNKNOWN` |
| Unbekanntes Geschlecht | Warnung | `Sex.UNKNOWN`, Original in `RawData` |
| Nicht auflösbare Ortsreferenz | Fehler | In `validate_all()` melden |
| `PLAC` ohne `_LOC`-Unterknoten | Warnung | Ortsname in `RawData`, keine künstliche ID |
| Leere `SOUR`-Referenz | Warnung | In `RawData` sichern, keine `SourceCitation` |
| `_GODP` ohne `_ASSO` | Kein Fehler | Als `Relation(is_structured=False)` speichern |
| Fehlendes `DEAT` bei vorhandenem `BURI` | Kein Fehler | Normaler Fall |
| Mehrere `NAME`-Einträge | Kein Fehler | Als `Name(type="variant")` speichern |
| `_STAT NOT MARRIED` | Warnung | In `RawData` sichern, als `special_family_warnings` melden |
| `_MARR N` | Warnung | In `RawData` sichern, als `special_family_warnings` melden |
| `_FREL step` | Warnung | In `RawData` sichern, als `special_family_warnings` melden |
| `related_person_id=None` bei Freitext | Kein Fehler | `validate_all()` behandelt `None` korrekt |

---

## 4. Architekturregeln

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
| `_MARNM` | Ehename (nicht Mädchenname – der Geburtsname ist der primäre `NAME`) |
| `_RUFNAME` | Rufname |
| Leere SOUR | Keine künstliche Quelle erzeugen |
| `_ASSO`-Struktur | `ADDR`/`NOTE`/`RELI` sind Geschwister, nicht Kinder |
| `_STAT`/`_MARR` | Nicht automatisch gleichsetzen; Interpretation kennzeichnen |
| `CONC`/`CONT` | Als Textfortsetzung behandeln, Originalknoten erhalten |
