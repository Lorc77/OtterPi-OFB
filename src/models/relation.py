"""
Beziehungs-Modell
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .raw_data import RawData


class RelationType(StrEnum):
    """
    Beziehungstypen mit festgelegter Richtung.

    WICHTIG: Die Richtung ist bei jedem Typ eindeutig definiert:

    - GODPARENT: person_id = das Kind, related_person_id = der Pate/die Patin
    - PARENT:    person_id = das Kind, related_person_id = der Elternteil
    - CHILD:     person_id = der Elternteil, related_person_id = das Kind
    - SPOUSE:    person_id = Person A, related_person_id = Person B (symmetrisch)
    - OTHER:     Richtung muss aus dem Kontext bestimmt werden
    """

    GODPARENT = "godparent"  # Pate/Patin: Kind -> Pate
    PARENT = "parent"  # Elternteil: Kind -> Elternteil
    CHILD = "child"  # Kind: Elternteil -> Kind
    SPOUSE = "spouse"  # Ehepartner: Person A -> Person B (symmetrisch)
    WITNESS = "witness"  # Trauzeuge: Familie -> Person
    OTHER = "other"  # Andere Beziehung: Richtung kontextabhängig


@dataclass
class Relation:
    """
    Eine Beziehung zwischen zwei Personen.

    WICHTIGE KONVENTION:
    person_id ist IMMER die Person, auf die sich die Beziehung bezieht.
    related_person_id ist IMMER die Person, die in der Beziehung die Rolle spielt.

    Die genaue Bedeutung hängt vom RelationType ab (siehe dort).

    Beispiele:
    - GODPARENT: person_id = das Kind, related_person_id = der Pate/die Patin
    - PARENT:    person_id = das Kind, related_person_id = der Elternteil
    - CHILD:     person_id = der Elternteil, related_person_id = das Kind
    - SPOUSE:    person_id = Person A, related_person_id = Person B

    Für unstrukturierte Freitext-Beziehungen (_GODP ohne _ASSO):
    related_person_id = None, is_structured = False

    Diese Konvention muss der Importer einheitlich anwenden.
    """

    id: str  # Eindeutige ID (z.B. "REL1")
    type: RelationType
    person_id: str | None = (
        None  # Die Person, auf die sich die Beziehung bezieht (None bei Familie-Person)
    )
    related_person_id: str | None = None  # Die Person in der Beziehungsrolle (None bei Freitext)
    family_id: str | None = None  # Die Familie, auf die sich die Beziehung bezieht (z.B. Trauzeuge)
    event_id: str | None = None  # Ereignis-ID (z.B. Taufe)
    role_original: str = ""  # Originale Rollenangabe aus GEDCOM
    note: str = ""  # Zusätzliche Notiz (z.B. _GODP-Freitext)
    is_structured: bool = True  # True für _ASSO, False für Freitext
    raw: Optional["RawData"] = None  # Originaldaten aus GEDCOM
