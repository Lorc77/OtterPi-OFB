"""
Familien-Modell
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .raw_data import RawData


class FamilyType(str, Enum):
    MARRIAGE = "marriage"
    UNKNOWN = "unknown"


@dataclass
class FamilyPartner:
    """Ein Partner in einer Familie."""
    person_id: str
    role: str = ""  # Originale GEDCOM-Rolle (z.B. "HUSB", "WIFE")


@dataclass
class Family:
    """Eine Familie mit Partnern und Kindern."""
    id: str                          # z.B. "F1"
    type: FamilyType = FamilyType.UNKNOWN
    partners: List[FamilyPartner] = field(default_factory=list)
    children: List[str] = field(default_factory=list)       # Personen-IDs
    marriage: Optional[str] = None   # Ereignis-ID (MARR)
    events: List[str] = field(default_factory=list)         # Weitere Ereignis-IDs
    notes: List[str] = field(default_factory=list)
    raw: Optional["RawData"] = None
    