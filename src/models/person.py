"""
Personen-Modell
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .raw_data import RawData


class Sex(str, Enum):
    MALE = "M"
    FEMALE = "F"
    UNKNOWN = "U"


@dataclass
class Name:
    """Ein Name mit Varianten."""
    full: str                       # z.B. "Catharina /SCHELL/"
    given: str = ""                 # z.B. "Catharina"
    surname: str = ""               # z.B. "SCHELL"
    type: str = "primary"           # "primary", "unified", "variant", "aka"
    prefix: str = ""                # z.B. "Mag." (Titel)
    suffix: str = ""                # z.B. "jun." oder "sen."


@dataclass
class Person:
    """Eine Person im OFB."""
    id: str                          # z.B. "I1"
    names: List[Name] = field(default_factory=list)
    sex: Sex = Sex.UNKNOWN
    events: List[str] = field(default_factory=list)       # Event-IDs
    families: List[str] = field(default_factory=list)     # Familien als Partner
    child_in: List[str] = field(default_factory=list)     # Familien als Kind
    occupations: List[str] = field(default_factory=list)  # Berufe
    religion: Optional[str] = None
    notes: List[str] = field(default_factory=list)        # Notizen
    raw: Optional["RawData"] = None  # Originaldaten aus GEDCOM

    @property
    def primary_name(self) -> Optional[Name]:
        """Liefert den primären Namen, falls vorhanden."""
        for name in self.names:
            if name.type == "primary":
                return name
        return self.names[0] if self.names else None
    