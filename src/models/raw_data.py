"""
Rohdaten-Modell
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class RawNode:
    """Ein Knoten in der Rohdaten-Struktur."""
    tag: str
    value: str = ""
    level: int = 0                   # Ursprüngliche GEDCOM-Ebene
    children: List["RawNode"] = field(default_factory=list)


@dataclass
class RawData:
    """
    Originaldaten aus dem Import.
    Dient der Nachvollziehbarkeit und Fehleranalyse.
    """
    source_format: str               # "GEDCOM 5.5.1", "GEDCOM 7.0"
    original_id: str                 # ID im Originalformat
    nodes: List[RawNode] = field(default_factory=list)   # Geordnete Baumstruktur
    warnings: List[str] = field(default_factory=list)    # Warnungen beim Import
    