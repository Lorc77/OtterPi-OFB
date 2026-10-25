"""
OtterPi-OFB – Internes Datenmodell
Formatneutrales Modell für genealogische Daten.
Unabhängig von GEDCOM 5.5.1, GEDCOM 7.0 oder XML.
"""

from .person import Person, Name, Sex
from .family import Family, FamilyPartner, FamilyType
from .event import Event, EventType, DateValue, DateType
from .source import Source, SourceCitation
from .place import Place
from .relation import Relation, RelationType
from .raw_data import RawData, RawNode
from .ofb import OFBData, ValidationResult

__all__ = [
    "Person",
    "Name",
    "Sex",
    "Family",
    "FamilyPartner",
    "FamilyType",
    "Event",
    "EventType",
    "DateValue",
    "DateType",
    "Source",
    "SourceCitation",
    "Place",
    "Relation",
    "RelationType",
    "RawData",
    "RawNode",
    "OFBData",
    "ValidationResult",
]
