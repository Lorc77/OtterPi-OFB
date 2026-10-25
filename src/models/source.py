"""
Quellen-Modell
"""

from dataclasses import dataclass, field
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .raw_data import RawData


@dataclass
class SourceCitation:
    """Eine konkrete Quellenangabe zu einem Fakt."""
    source_id: str                   # z.B. "S4"
    target_type: str                 # "event", "person", "family", "relation"
    target_id: str                   # ID des konkret belegten Objekts
    page: str = ""                   # z.B. "S. 259, #1 rechts"
    quality: Optional[int] = None    # QUAY: 0-3
    text: str = ""                   # Transkription (DATA/TEXT)
    note: str = ""                   # Zusätzliche Notiz


@dataclass
class Source:
    """Eine Quelle (z.B. Kirchenbuch)."""
    id: str                          # z.B. "S4"
    title: str = ""
    abbreviation: str = ""
    author: str = ""
    publication: str = ""
    raw: Optional["RawData"] = None

    # Keine citations-Liste mehr - die zentrale Liste ist in OFBData
    