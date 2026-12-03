"""
Ereignis-Modell
"""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .raw_data import RawData


class EventType(StrEnum):
    BIRTH = "BIRT"
    CHRISTENING = "CHR"
    DEATH = "DEAT"
    BURIAL = "BURI"
    MARRIAGE = "MARR"
    DIVORCE = "DIV"
    OCCUPATION = "OCCU"
    RESIDENCE = "RESI"
    OTHER = "OTHER"


class DateType(StrEnum):
    EXACT = "exact"  # 12.04.1842
    APPROXIMATE = "approx"  # ABT 1635
    BEFORE = "before"  # BEF 1700
    AFTER = "after"  # AFT 1700
    BETWEEN = "between"  # BET 1620 AND 1630
    RANGE = "range"  # FROM ... TO ...
    UNKNOWN = "unknown"


@dataclass
class DateValue:
    """Ein Datum mit Originaltext und strukturierter Interpretation."""

    original: str  # Immer der Originaltext!
    type: DateType = DateType.UNKNOWN
    # Strukturierte Datumswerte (optional, je nach Typ)
    date1: str | None = None  # Erster Datumswert (z.B. "12 APR 1842")
    date2: str | None = None  # Zweiter Datumswert (für BETWEEN/RANGE)
    # Abgeleitete Werte für Sortierung/Suche
    year: int | None = None
    month: int | None = None
    day: int | None = None
    # Kalenderinformationen (falls vorhanden)
    calendar: str | None = None  # z.B. "julian", "gregorian", "hebrew"
    # Zusätzliche Beschreibung
    phrase: str = ""

    @property
    def is_approximate(self) -> bool:
        """Leitet ab, ob das Datum ungefähr ist.

        Nur APPROXIMATE gilt als ungefähr.
        BEFORE und AFTER sind zeitliche Begrenzungen, keine ungefähren Angaben.
        """
        return self.type == DateType.APPROXIMATE

    @property
    def is_bounded(self) -> bool:
        """True, wenn das Datum eine zeitliche Begrenzung hat (BEFORE/AFTER)."""
        return self.type in (DateType.BEFORE, DateType.AFTER)


@dataclass
class Event:
    """Ein Ereignis im Leben einer Person oder Familie."""

    id: str  # z.B. "EV1"
    type: EventType = EventType.OTHER
    value: str = ""  # NEU: OCCU-Text (z.B. "Pfarrer")
    date: DateValue | None = None
    place: str | None = None  # Orts-ID
    address: str | None = None  # NEU: ADDR (z.B. "St. Vitus")
    age: str | None = None  # NEU: AGE (z.B. "STILLBORN")
    participants: list[str] = field(default_factory=list)  # Personen-IDs
    families: list[str] = field(default_factory=list)  # Familien-IDs
    causes: list[str] = field(default_factory=list)  # Z.B. Todesursache
    notes: list[str] = field(default_factory=list)
    source_freetext: list[str] = field(default_factory=list)  # Freitext-Quellen (SOUR ohne @ID@)
    raw: Optional["RawData"] = None
