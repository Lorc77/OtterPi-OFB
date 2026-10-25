"""
Ereignis-Modell
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .raw_data import RawData


class EventType(str, Enum):
    BIRTH = "BIRT"
    CHRISTENING = "CHR"
    DEATH = "DEAT"
    BURIAL = "BURI"
    MARRIAGE = "MARR"
    OCCUPATION = "OCCU"
    RESIDENCE = "RESI"
    OTHER = "OTHER"


class DateType(str, Enum):
    EXACT = "exact"              # 12.04.1842
    APPROXIMATE = "approx"       # ABT 1635
    BEFORE = "before"            # BEF 1700
    AFTER = "after"              # AFT 1700
    BETWEEN = "between"          # BET 1620 AND 1630
    RANGE = "range"              # FROM ... TO ...
    UNKNOWN = "unknown"


@dataclass
class DateValue:
    """Ein Datum mit Originaltext und strukturierter Interpretation."""
    original: str                    # Immer der Originaltext!
    type: DateType = DateType.UNKNOWN
    # Strukturierte Datumswerte (optional, je nach Typ)
    date1: Optional[str] = None      # Erster Datumswert (z.B. "12 APR 1842")
    date2: Optional[str] = None      # Zweiter Datumswert (für BETWEEN/RANGE)
    # Abgeleitete Werte für Sortierung/Suche
    year: Optional[int] = None
    month: Optional[int] = None
    day: Optional[int] = None
    # Kalenderinformationen (falls vorhanden)
    calendar: Optional[str] = None   # z.B. "julian", "gregorian", "hebrew"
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
    id: str                          # z.B. "EV1"
    type: EventType = EventType.OTHER
    date: Optional[DateValue] = None
    place: Optional[str] = None      # Orts-ID
    participants: List[str] = field(default_factory=list)   # Personen-IDs
    families: List[str] = field(default_factory=list)       # Familien-IDs
    causes: List[str] = field(default_factory=list)         # Z.B. Todesursache
    notes: List[str] = field(default_factory=list)
    raw: Optional["RawData"] = None
    