"""
Orts-Modell
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from .raw_data import RawData


@dataclass
class Place:
    """Ein Ort mit Koordinaten und GOV-ID."""

    id: str  # z.B. "L1"
    name: str = ""
    latitude: float | None = None  # Als Zahl (z.B. 50.9869)
    longitude: float | None = None  # Als Zahl (z.B. 11.2198)
    # Original-Koordinaten-String bleibt im RawData erhalten
    postal_code: str = ""
    state: str = ""  # Bundesland
    country: str = ""
    gov_id: str = ""  # GOV-ID, dient als stabile Permalink-ID (z.B. "HOPTE1JO50OX")
    notes: str = ""
    raw: Optional["RawData"] = None
