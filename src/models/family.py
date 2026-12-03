"""
Familien-Modell
"""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .raw_data import RawData


class FamilyType(StrEnum):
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

    id: str  # z.B. "F1"
    type: FamilyType = FamilyType.UNKNOWN
    partners: list[FamilyPartner] = field(default_factory=list)
    children: list[str] = field(default_factory=list)  # Personen-IDs
    marriage: str | None = None  # Ereignis-ID (MARR)
    events: list[str] = field(default_factory=list)  # Weitere Ereignis-IDs
    notes: list[str] = field(default_factory=list)
    source_freetext: list[str] = field(default_factory=list)  # Freitext-Quellen (SOUR ohne @ID@)
    raw: Optional["RawData"] = None
