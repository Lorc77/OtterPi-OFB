"""
Orts-Modell
"""

from dataclasses import dataclass, field
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .raw_data import RawData


@dataclass
class Place:
    """Ein Ort mit Koordinaten und GOV-ID."""
    id: str                          # z.B. "L1"
    name: str = ""
    latitude: Optional[float] = None   # Als Zahl (z.B. 50.9869)
    longitude: Optional[float] = None  # Als Zahl (z.B. 11.2198)
    # Original-Koordinaten-String bleibt im RawData erhalten
    postal_code: str = ""
    state: str = ""                  # Bundesland
    country: str = ""
    gov_id: str = ""                 # z.B. "HOPTE1JO50OX"
    notes: str = ""
    raw: Optional["RawData"] = None
    