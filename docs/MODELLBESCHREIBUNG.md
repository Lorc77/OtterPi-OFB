# Modellbeschreibung: OtterPi-OFB Datenmodell

**Status:** Final, 83/83 Tests bestanden
**Python:** 3.13.15
**Tests:** pytest 9.1.1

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
    names: List[Name]
    sex: Sex
    events: List[str]          # Event-IDs
    families: List[str]        # Familien als Partner
    child_in: List[str]        # Familien als Kind
    occupations: List[str]
    religion: Optional[str]
    notes: List[str]
    raw: Optional[RawData]
```

**Wichtige Entscheidungen:**
- Geburt/Tod sind Ereignisse, keine direkten Personenfelder
- `Person.events` ist maßgeblich für Person ↔ Ereignis-Zuordnung
- `Person.families` ist maßgeblich für Partner ↔ Familie
- `Person.child_in` ist maßgeblich für Kind ↔ Familie

### 3.2 Name (`person.py`)

```python
@dataclass
class Name:
    full: str                    # Originaltext
    given: str
    surname: str
    type: str = "primary"        # "primary", "variant", "nickname", "aka"
    prefix: str
    suffix: str
```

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
    partners: List[FamilyPartner]   # Statt husband/wife!
    children: List[str]             # Personen-IDs
    marriage: Optional[str]         # Event-ID (MARR)
    events: List[str]               # Weitere Event-IDs
    notes: List[str]
    raw: Optional[RawData]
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
    date: Optional[DateValue]
    place: Optional[str]           # Orts-ID
    participants: List[str]        # Personen-IDs
    families: List[str]            # Familien-IDs
    causes: List[str]
    notes: List[str]
    raw: Optional[RawData]
```

**Wichtige Entscheidung:**
- `Event.participants` ist der Rückverweis zu `Person.events`
- `Event.families` ist der Rückverweis zu `Family.events`/`Family.marriage`

### 3.5 DateValue (`event.py`)

```python
@dataclass
class DateValue:
    original: str                    # Immer der Originaltext!
    type: DateType
    date1: Optional[str]
    date2: Optional[str]
    year: Optional[int]
    month: Optional[int]
    day: Optional[int]
    calendar: Optional[str]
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
    target_type: str               # "person", "event", "family", "relation"
    target_id: str
    page: str
    quality: Optional[int]
    text: str
    note: str

@dataclass
class Source:
    id: str
    title: str
    abbreviation: str
    author: str
    publication: str
    raw: Optional[RawData]
```

**Wichtige Entscheidung:**
- `SourceCitation` verweist auf konkrete Ziele (`target_type`, `target_id`)
- Die zentrale Liste liegt in `OFBData.citations`
- `Source.citations` existiert NICHT (wurde entfernt)

### 3.7 Place (`place.py`)

```python
@dataclass
class Place:
    id: str
    name: str
    latitude: Optional[float]      # Als Zahl!
    longitude: Optional[float]     # Als Zahl!
    postal_code: str
    state: str
    country: str
    gov_id: str
    notes: str
    raw: Optional[RawData]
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
    person_id: str                   # Person, auf die sich die Beziehung bezieht
    related_person_id: Optional[str]  # Person in der Beziehungsrolle (None bei Freitext)
    event_id: Optional[str]
    role_original: str
    note: str
    is_structured: bool              # True für _ASSO, False für _GODP-Freitext
    raw: Optional[RawData]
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
    level: int                     # Ursprüngliche GEDCOM-Ebene
    children: List[RawNode]

@dataclass
class RawData:
    source_format: str             # "GEDCOM 5.5.1"
    original_id: str               # Originalschreibweise mit @ (z.B. "@I1@")
    nodes: List[RawNode]
    warnings: List[str]
```

**Wichtige Entscheidung:**
- `original_id` enthält die Originalschreibweise MIT `@`
- Interne Modell-ID ist normalisiert OHNE `@`
- Unbekannte Tags werden als `RawNode` mit Hierarchie und Reihenfolge erhalten

### 3.10 OFBData (`ofb.py`)

```python
@dataclass
class OFBData:
    persons: Dict[str, Person]
    families: Dict[str, Family]
    events: Dict[str, Event]
    sources: Dict[str, Source]
    places: Dict[str, Place]
    relations: List[Relation]
    citations: List[SourceCitation]   # Zentrale Zitationsliste

@dataclass
class ValidationResult:
    errors: List[str]
    warnings: List[str]
```

**Wichtige Entscheidungen:**
- Alle `add_*`-Methoden prüfen auf doppelte IDs
- `validate_all()` gibt `ValidationResult` mit `errors` und `warnings` zurück
- `validate_all()` prüft bidirektionale Konsistenz aller Referenzen

---

## 4. Validierung

### 4.1 Einzelvalidierung

```python
ofb.validate_citation(citation) -> List[str]
```

Prüft eine einzelne Quellenzuordnung.

### 4.2 Gesamtvalidierung

```python
result = ofb.validate_all()
result.is_valid    # True wenn keine Fehler
result.errors      # Liste der Fehler
result.warnings    # Liste der Warnungen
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
