> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Modellbeschreibung: OtterPi-OFB Datenmodell

**Status:** Final, 131/131 Tests bestanden (83 Models + 48 Importer)
**Python:** 3.13.15
**Tests:** pytest 9.2.0

---

## 1. Überblick

Das Datenmodell ist **formatneutral** und unabhängig von GEDCOM 5.5.1, GEDCOM 7.0 oder XML. Es bildet die genealogischen Daten aus Ahnenblatt ab, ohne die interne Struktur von Ahnenblatt nachzubilden.

## 2. Kernbereiche

| Bereich | Modell | Datei |
|---------|--------|-------|
| Personen | `Person`, `Name`, `Sex` | `person.py` |
| Familien | `Family`, `FamilyPartner`, `FamilyType` | `family.py` |
| Ereignisse | `Event`, `EventType`, `DateValue`, `DateType` | `event.py` |
| Quellen | `Source`, `SourceCitation` | `source.py` |
| Orte | `Place` | `place.py` |
| Beziehungen | `Relation`, `RelationType` | `relation.py` |
| Originaldaten | `RawData`, `RawNode` | `raw_data.py` |
| Gesamtmodell | `OFBData`, `ValidationResult` | `ofb.py` |

## 3. Klassen im Detail

### 3.1 Person (`person.py`)

```python
@dataclass
class Person:
    id: str
    names: list[Name]
    sex: Sex
    events: list[str]  # Event-IDs
    families: list[str]  # Familien als Partner
    child_in: list[str]  # Familien als Kind
    religion: str | None
    notes: list[str]
    raw: RawData | None
```

**Wichtige Entscheidungen:**
- Geburt/Tod sind Ereignisse, keine direkten Personenfelder
- `Person.events` ist maßgeblich für Person ↔ Ereignis-Zuordnung
- `Person.families` ist maßgeblich für Partner ↔ Familie
- `Person.child_in` ist maßgeblich für Kind ↔ Familie
- **`occupations` wurde entfernt.** Berufe sind jetzt `Event(type=OCCUPATION)` in `person.events`. Convenience über `OFBData.get_occupations_for_person()`.

### 3.2 Name (`person.py`)

```python
@dataclass
class Name:
    full: str  # Originaltext
    given: str
    surname: str
    type: str = "primary"  # "primary", "variant", "nickname", "aka"
    prefix: str
    suffix: str
    married_name: str = ""  # Ehename (aus _MARNM)
    call_name: str = ""  # Rufname (aus _RUFNAME)
```

**Wichtige Entscheidungen:**
- `married_name` ist der **Ehename** (nicht der Mädchenname – der Geburtsname ist der primäre `NAME`)
- `call_name` ist der **Rufname** (aus `_RUFNAME`)

**Erlaubte `type`-Werte:**
- `"primary"` - Primärer Name
- `"variant"` - Namensvariante
- `"nickname"` - Spitzname (aus NICK)
- `"aka"` - Auch bekannt als

### 3.3 Family (`family.py`)

```python
@dataclass
class Family:
    id: str
    type: FamilyType
    partners: list[FamilyPartner]  # Statt husband/wife!
    children: list[str]  # Personen-IDs
    marriage: str | None  # Event-ID (MARR)
    events: list[str]  # Weitere Event-IDs
    notes: list[str]
    raw: RawData | None
```

**Wichtige Entscheidung:**
- Statt fester `husband`/`wife`-Felder: flexible `partners`-Liste
- `FamilyPartner` hat `person_id` und optionale `role` (z.B. "HUSB", "WIFE")

### 3.4 Event (`event.py`)

```python
@dataclass
class Event:
    id: str
    type: EventType
    value: str = ""  # NEU: OCCU-Text (z.B. "Pfarrer")
    date: DateValue | None = None
    place: str | None = None  # Orts-ID
    address: str | None = None  # NEU: ADDR (z.B. "St. Vitus")
    age: str | None = None  # NEU: AGE (z.B. "STILLBORN")
    participants: list[str] = field(default_factory=list)  # Personen-IDs
    families: list[str] = field(default_factory=list)  # Familien-IDs
    causes: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    raw: RawData | None = None
```

**Wichtige Entscheidungen:**
- `Event.participants` ist der Rückverweis zu `Person.events`
- `Event.families` ist der Rückverweis zu `Family.events`/`Family.marriage`
- **`value`** ist der Text des Events (für `OCCU` der Beruf, z.B. „Pfarrer")
- **`address`** ist die Adresse des Events (z.B. Kirche „St. Vitus")
- **`age`** ist das Alter (z.B. „STILLBORN")

### 3.5 DateValue (`event.py`)

```python
@dataclass
class DateValue:
    original: str                    # Immer der Originaltext!
    type: DateType
    date1: str | None
    date2: str | None
    year: int | None
    month: int | None
    day: int | None
    calendar: str | None
    phrase: str

    @property
    def is_approximate(self) -> bool:  # Nur APPROXIMATE
    @property
    def is_bounded(self) -> bool:      # BEFORE/AFTER
```

**Wichtige Entscheidung:**
- `original` wird IMMER mit dem Originaltext gefüllt
- `is_approximate` gilt nur für `APPROXIMATE`
- `is_bounded` gilt für `BEFORE`/`AFTER`

### 3.6 Source (`source.py`)

```python
@dataclass
class SourceCitation:
    source_id: str
    target_type: str  # "person", "event", "family", "relation"
    target_id: str
    page: str
    quality: int | None
    text: str  # Transkription (direkt unter SOUR oder unter DATA)
    note: str


@dataclass
class Source:
    id: str
    title: str
    abbreviation: str
    author: str
    publication: str
    raw: RawData | None
```

**Wichtige Entscheidungen:**
- `SourceCitation` verweist auf konkrete Ziele (`target_type`, `target_id`)
- Die zentrale Liste liegt in `OFBData.citations`
- `Source.citations` existiert NICHT (wurde entfernt)
- `text` wird aus `TEXT` direkt unter `SOUR` **oder** unter `DATA` gefüllt (beide Varianten kommen in der Datei vor)

### 3.7 Place (`place.py`)

```python
@dataclass
class Place:
    id: str
    name: str
    latitude: float | None  # Als Zahl!
    longitude: float | None  # Als Zahl!
    postal_code: str
    state: str
    country: str
    gov_id: str
    notes: str
    raw: RawData | None
```

**Wichtige Entscheidung:**
- `latitude`/`longitude` sind `float`, nicht String
- Original-Koordinaten-String bleibt im `RawData`

### 3.8 Relation (`relation.py`)

```python
@dataclass
class Relation:
    id: str
    type: RelationType
    person_id: str  # Person, auf die sich die Beziehung bezieht
    related_person_id: str | None  # Person in der Beziehungsrolle (None bei Freitext)
    event_id: str | None
    role_original: str
    note: str
    is_structured: bool  # True für _ASSO, False für _GODP-Freitext
    raw: RawData | None
```

**Richtung der Beziehungstypen:**

| Typ | `person_id` | `related_person_id` |
|-----|-------------|---------------------|
| `GODPARENT` | Das Kind | Der Pate/die Patin |
| `PARENT` | Das Kind | Der Elternteil |
| `CHILD` | Der Elternteil | Das Kind |
| `SPOUSE` | Person A | Person B (symmetrisch) |
| `OTHER` | Kontextabhängig | Kontextabhängig |

**Freitext-Beziehungen:**
- `related_person_id = None`
- `is_structured = False`
- `note` enthält den Freitext

### 3.9 RawData (`raw_data.py`)

```python
@dataclass
class RawNode:
    tag: str
    value: str
    level: int  # Ursprüngliche GEDCOM-Ebene
    children: list[RawNode]


@dataclass
class RawData:
    source_format: str  # "GEDCOM 5.5.1"
    original_id: str  # Originalschreibweise mit @ (z.B. "@I1@")
    nodes: list[RawNode]
    warnings: list[str]
```

**Wichtige Entscheidung:**
- `original_id` enthält die Originalschreibweise MIT `@`
- Interne Modell-ID ist normalisiert OHNE `@`
- Unbekannte Tags werden als `RawNode` mit Hierarchie und Reihenfolge erhalten

### 3.10 OFBData (`ofb.py`)

```python
@dataclass
class OFBData:
    persons: dict[str, Person]
    families: dict[str, Family]
    events: dict[str, Event]
    sources: dict[str, Source]
    places: dict[str, Place]
    relations: list[Relation]
    citations: list[SourceCitation]  # Zentrale Zitationsliste

    def get_occupations_for_person(self, person_id: str) -> list[Event]:
        """Liefert alle OCCUPATION-Events einer Person."""


@dataclass
class ValidationResult:
    errors: list[str]
    warnings: list[str]
```

**Wichtige Entscheidungen:**
- Alle `add_*`-Methoden prüfen auf doppelte IDs
- `validate_all()` gibt `ValidationResult` mit `errors` und `warnings` zurück
- `validate_all()` prüft bidirektionale Konsistenz aller Referenzen
- **`get_occupations_for_person()`** ist die Convenience-Methode für Berufe (ersetzt `Person.occupations`)

### 3.11 Enums (`StrEnum`)

Alle Enums im Modell erben von `StrEnum` (nicht von `str, Enum`):

| Enum | Datei | Werte |
|---|---|---|
| `Sex` | `person.py` | `MALE`, `FEMALE`, `UNKNOWN` |
| `EventType` | `event.py` | `BIRTH`, `CHRISTENING`, `DEATH`, `BURIAL`, `MARRIAGE`, `OCCUPATION`, `RESIDENCE`, `OTHER` |
| `DateType` | `event.py` | `EXACT`, `APPROXIMATE`, `BEFORE`, `AFTER`, `BETWEEN`, `RANGE`, `UNKNOWN` |
| `RelationType` | `relation.py` | `GODPARENT`, `PARENT`, `CHILD`, `SPOUSE`, `OTHER` |
| `FamilyType` | `family.py` | `MARRIAGE`, `UNKNOWN` |

**Wichtige Entscheidung:**
- `StrEnum` (ab Python 3.11) statt `str, Enum`
- `str(Sex.MALE)` gibt `"M"` (nicht `"Sex.MALE"`)
- `Sex.MALE == "M"` ist `True`
- `Sex.MALE.value` ist `"M"`
- Konsistent mit `requires-python = ">=3.11"`

---

## 4. Validierung

### 4.1 Einzelvalidierung

```python
ofb.validate_citation(citation) -> list[str]
```

Prüft eine einzelne Quellenzuordnung.

### 4.2 Gesamtvalidierung

```python
result = ofb.validate_all()
result.is_valid  # True wenn keine Fehler
result.errors  # Liste der Fehler
result.warnings  # Liste der Warnungen
```

**Geprüfte Referenzen:**
- Personen ↔ Ereignisse (bidirektional)
- Personen ↔ Familien (bidirektional)
- Familien ↔ Ereignisse (bidirektional)
- Ereignisse ↔ Orte
- Beziehungen (Personen und Ereignisse)
- Quellenzuordnungen

**Warnungen bei:**
- Doppelten Einträgen in Listen
- Identischen Quellenzuordnungen
- Heiratsereignis mit falschem Typ

---

## 5. Importreihenfolge

1. **Objekte anlegen:** Personen, Familien, Ereignisse, Orte und Quellen
2. **Beziehungen aufbauen:** `Relation`-Objekte über `add_relation()`
3. **Quellenzuordnungen hinzufügen:** `SourceCitation`-Objekte über `add_citation()`
4. **Gesamtvalidierung:** `validate_all()` ausführen

**Wichtig:** `add_citation()` setzt voraus, dass Quelle und Ziel bereits existieren.
