"""
Personen-Modell
"""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .raw_data import RawData


class Sex(StrEnum):
    MALE = "M"
    FEMALE = "F"
    UNKNOWN = "U"


@dataclass
class Name:
    """Ein Name mit Varianten."""

    full: str  # z.B. "Catharina /SCHELL/"
    given: str = ""  # z.B. "Catharina"
    surname: str = ""  # z.B. "SCHELL"
    type: str = "primary"  # "primary", "unified", "variant", "aka"
    prefix: str = ""  # z.B. "Mag." (Titel)
    suffix: str = ""  # z.B. "jun." oder "sen."
    married_name: str = ""  # NEU: Ehename (aus _MARNM)
    call_name: str = ""  # NEU: Rufname (aus _RUFNAME)


@dataclass
class Person:
    """Eine Person im OFB."""

    id: str  # z.B. "I1"
    uid: str = ""  # Stabile Permalink-ID (aus _UID)
    uid_aliases: list[str] = field(default_factory=list)  # Merge-Reste (alte UIDs)
    names: list[Name] = field(default_factory=list)
    sex: Sex = Sex.UNKNOWN
    events: list[str] = field(default_factory=list)  # Event-IDs
    families: list[str] = field(default_factory=list)  # Familien als Partner
    child_in: list[str] = field(default_factory=list)  # Familien als Kind
    religion: str | None = None
    religion_baptism: str | None = None  # Taufreligion (nur wenn abweichend)
    notes: list[str] = field(default_factory=list)  # Notizen
    source_freetext: list[str] = field(default_factory=list)  # Freitext-Quellen (SOUR ohne @ID@)
    raw: Optional["RawData"] = None  # Originaldaten aus GEDCOM

    @property
    def primary_name(self) -> Name | None:
        """Liefert den primären Namen, falls vorhanden."""
        for name in self.names:
            if name.type == "primary":
                return name
        return self.names[0] if self.names else None
