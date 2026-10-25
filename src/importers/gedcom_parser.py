"""
GEDCOM 5.5.1 / 7.0 Parser - Phase 1

Liest eine GEDCOM-Datei und erstellt einen vollständigen Rohdatenbaum.
Noch keine genealogischen Beziehungen interpretieren - nur Struktur erhalten.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


@dataclass
class ParsedGedcom:
    """Ergebnis des Parsens einer GEDCOM-Datei."""
    source_format: str                 # "GEDCOM 5.5.1", "GEDCOM 7.0" oder "UNKNOWN"
    header: Optional["ParsedNode"] = None  # HEAD-Knoten (falls vorhanden)
    trailer: Optional["ParsedNode"] = None # TRLR-Knoten (falls vorhanden)
    records: Dict[str, "ParsedRecord"] = field(default_factory=dict)  # ID -> Record
    order: List[str] = field(default_factory=list)    # Reihenfolge der Records
    duplicate_ids: List[str] = field(default_factory=list)  # Doppelte IDs
    top_level_nodes: List["ParsedNode"] = field(default_factory=list)  # Andere Level-0-Knoten
    root_order: List["RootEntry"] = field(default_factory=list)  # Vollständige Reihenfolge
    warnings: List[str] = field(default_factory=list) # Warnungen beim Parsen
    errors: List[str] = field(default_factory=list)   # Fehler beim Parsen


@dataclass
class RootEntry:
    """
    Ein Eintrag in der globalen Reihenfolge der Level-0-Elemente.
    
    type: "header", "trailer", "record", "duplicate_record", "error_record", "other"
    id:   Bei "record", "duplicate_record" und "error_record" die Record-ID
    node: Der zugehörige ParsedNode (für header, trailer, other)
    record: Bei "duplicate_record" und "error_record" der vollständige fehlerhafte Datensatz
    """
    type: str
    id: Optional[str] = None
    node: Optional["ParsedNode"] = None
    record: Optional["ParsedRecord"] = None


@dataclass
class ParsedRecord:
    """Ein GEDCOM-Datensatz (z.B. @I1@ INDI)."""
    id: str                          # "I1" (normalisiert, ohne @)
    original_id: str                 # "@I1@" (Originalschreibweise aus Datei)
    type: str                        # "INDI", "FAM", "_LOC", "SOUR", "DUPLICATE", "ERROR"
    line: int = 0                    # Zeilennummer des Datensatzes
    nodes: List["ParsedNode"] = field(default_factory=list)  # Kindknoten


@dataclass
class ParsedNode:
    """Ein GEDCOM-Knoten."""
    tag: str                         # z.B. "NAME", "BIRT", "DATE"
    value: str = ""                  # z.B. "Catharina /SCHELL/"
    level: int = 0                   # GEDCOM-Ebene (0, 1, 2, ...)
    line: int = 0                    # Zeilennummer in der Quelldatei
    children: List["ParsedNode"] = field(default_factory=list)  # Unterknoten
    is_continuation: bool = False    # True für CONC/CONT-Knoten


class GedcomParser:
    """
    Parser für GEDCOM 5.5.1 und GEDCOM 7.0.
    
    Erstellt einen vollständigen Rohdatenbaum aus einer GEDCOM-Datei.
    Erhält Tag, Wert, Hierarchie, Reihenfolge und Ebenen aller Knoten.
    """

    # Tags, die eine Textfortsetzung kennzeichnen
    CONTINUATION_TAGS = {"CONC", "CONT"}

    # Unterstützte GEDCOM-Versionen
    SUPPORTED_VERSIONS = {"5.5.1", "7.0"}

    def __init__(self):
        self.format = "UNKNOWN"
        self.header: Optional[ParsedNode] = None
        self.trailer: Optional[ParsedNode] = None
        self.records: Dict[str, ParsedRecord] = {}
        self.order: List[str] = []
        self.duplicate_ids: List[str] = []
        self.duplicate_lines: Set[int] = set()  # Zeilen mit doppelten IDs
        self.top_level_nodes: List[ParsedNode] = []  # Andere Level-0-Knoten
        self.root_order: List[RootEntry] = []  # Vollständige Reihenfolge
        self.warnings: List[str] = []
        self.errors: List[str] = []
        self._error_lines: Set[int] = set()  # Zeilen, für die bereits Fehler gemeldet wurden
        self._header_count: int = 0  # Anzahl HEAD-Knoten
        self._trailer_count: int = 0  # Anzahl TRLR-Knoten

    def parse_file(self, filepath: str) -> ParsedGedcom:
        """
        Parst eine GEDCOM-Datei und gibt das Ergebnis zurück.
        
        Args:
            filepath: Pfad zur GEDCOM-Datei
            
        Returns:
            ParsedGedcom mit allen Records und Knoten
            
        Raises:
            FileNotFoundError: Wenn die Datei nicht existiert
            UnicodeDecodeError: Wenn die Datei nicht als UTF-8 gelesen werden kann
        """
        # Zurücksetzen
        self.header = None
        self.trailer = None
        self.records = {}
        self.order = []
        self.duplicate_ids = []
        self.duplicate_lines = set()
        self.top_level_nodes = []
        self.root_order = []
        self.warnings = []
        self.errors = []
        self._error_lines = set()
        self._header_count = 0
        self._trailer_count = 0
        self.format = "UNKNOWN"

        # Datei lesen und parsen
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            lines = f.readlines()

        # Format erkennen
        self._detect_format(lines)

        # Ersten Durchlauf: Records identifizieren und Zeilen validieren
        self._parse_records(lines)

        # Zweiten Durchlauf: Knoten aufbauen
        self._build_tree(lines)

        return ParsedGedcom(
            source_format=self.format,
            header=self.header,
            trailer=self.trailer,
            records=self.records,
            order=self.order,
            duplicate_ids=self.duplicate_ids,
            top_level_nodes=self.top_level_nodes,
            root_order=self.root_order,
            warnings=self.warnings,
            errors=self.errors,
        )

    def _detect_format(self, lines: List[str]) -> None:
        """
        Erkennt das GEDCOM-Format anhand der GEDC-Version im Header.
        
        Sucht nach der Struktur:
            0 HEAD
            1 GEDC
            2 VERS 7.0
        
        Ignoriert dabei:
            1 SOUR AHN
            2 VERS 5.01  (Ahnenblatt-Version, nicht GEDCOM-Version!)
        """
        in_gedc = False
        seen_head = False
        
        for line in lines:
            line = line.rstrip('\r\n')
            parts = line.split(maxsplit=2)
            if len(parts) < 2:
                continue
            
            try:
                level = int(parts[0])
            except ValueError:
                continue
            
            tag = parts[1]
            
            if level == 0:
                if tag == 'HEAD':
                    seen_head = True
                    continue
                elif seen_head:
                    # Ende des Headers erreicht (nächstes Level-0-Element nach HEAD)
                    break
                else:
                    # Noch kein HEAD gesehen - weitersuchen
                    continue
            
            if not seen_head:
                # Noch nicht im Header
                continue
            
            if level == 1:
                # Neuer Level-1-Knoten: GEDC beginnt, alles andere beendet GEDC
                if tag == 'GEDC':
                    in_gedc = True
                else:
                    in_gedc = False
                continue
            
            if in_gedc and level == 2 and tag == 'VERS':
                version = parts[2].strip() if len(parts) > 2 else ''
                if version in self.SUPPORTED_VERSIONS:
                    if version == "7.0":
                        self.format = "GEDCOM 7.0"
                    else:
                        self.format = "GEDCOM 5.5.1"
                else:
                    self.format = "UNKNOWN"
                    self.warnings.append(
                        f"Unbekannte GEDCOM-Version: '{version}'"
                    )
                return
        
        # Keine GEDC/VERS-Struktur gefunden
        if self.format == "UNKNOWN":
            self.warnings.append(
                "Keine GEDC/VERS-Struktur im Header gefunden; Format bleibt UNKNOWN"
            )

    def _parse_records(self, lines: List[str]) -> None:
        """
        Erster Durchlauf: Identifiziert alle Datensätze auf Level 0.
        """
        for line_num, line in enumerate(lines, start=1):
            line = line.rstrip('\r\n')
            if not line.strip():
                continue

            parts = self._split_line(line, line_num)
            if parts is None:
                continue

            level, tag, value = parts

            if level == 0:
                # Neuer Datensatz oder Header/Trailer
                if tag.startswith('@') and tag.endswith('@'):
                    # Datensatz mit ID: 0 @I1@ INDI
                    record_id = tag[1:-1]  # "I1" (ohne @)
                    record_type = value.strip()
                    original_token = tag  # "@I1@" (Original aus Datei)
                    
                    # Fehlender Record-Typ erkennen
                    if not record_type:
                        self.errors.append(
                            f"Zeile {line_num}: Record '{record_id}' hat keinen Typ"
                        )
                        continue
                    
                    # Doppelte IDs erkennen
                    if record_id in self.records:
                        self.errors.append(
                            f"Zeile {line_num}: Doppelte Record-ID '{record_id}' "
                            f"(zuerst in Zeile {self.records[record_id].line})"
                        )
                        self.duplicate_ids.append(record_id)
                        self.duplicate_lines.add(line_num)
                        continue
                    
                    self.records[record_id] = ParsedRecord(
                        id=record_id,
                        original_id=original_token,  # Original-Token aus Datei!
                        type=record_type,
                        line=line_num,
                    )
                    self.order.append(record_id)
                elif tag == 'HEAD':
                    self._header_count += 1
                    if self._header_count > 1:
                        self.warnings.append(
                            f"Zeile {line_num}: Mehrfacher HEAD-Knoten"
                        )
                elif tag == 'TRLR':
                    self._trailer_count += 1
                    if self._trailer_count > 1:
                        self.warnings.append(
                            f"Zeile {line_num}: Mehrfacher TRLR-Knoten"
                        )

    def _build_tree(self, lines: List[str]) -> None:
        """
        Zweiter Durchlauf: Baut den Knotenbaum für jeden Datensatz auf.
        """
        current_record_id = None
        node_stack: List[Tuple[ParsedNode, int]] = []  # (node, level)
        current_header: Optional[ParsedNode] = None
        header_stack: List[Tuple[ParsedNode, int]] = []
        in_header = False
        current_top_level: Optional[ParsedNode] = None
        top_level_stack: List[Tuple[ParsedNode, int]] = []
        last_level: Optional[int] = None  # Letzte gelesene Ebene für Level-Sprung-Erkennung
        current_duplicate_record: Optional[ParsedRecord] = None
        duplicate_node_stack: List[Tuple[ParsedNode, int]] = []
        current_error_record: Optional[ParsedRecord] = None
        error_node_stack: List[Tuple[ParsedNode, int]] = []
        self.root_order = []  # Zurücksetzen

        for line_num, line in enumerate(lines, start=1):
            line = line.rstrip('\r\n')
            if not line.strip():
                continue

            parts = self._split_line(line, line_num)
            if parts is None:
                continue

            level, tag, value = parts

            if level == 0:
                # Neuer Datensatz oder Header/Trailer
                if tag.startswith('@') and tag.endswith('@'):
                    current_record_id = tag[1:-1]
                    in_header = False
                    current_top_level = None
                    top_level_stack = []
                    current_duplicate_record = None
                    duplicate_node_stack = []
                    current_error_record = None
                    error_node_stack = []
                    
                    # Doppelte ID: Als fehlerhaften Datensatz in root_order aufnehmen
                    if line_num in self.duplicate_lines:
                        error_record = ParsedRecord(
                            id=current_record_id,
                            original_id=tag,
                            type="DUPLICATE",
                            line=line_num,
                        )
                        self.root_order.append(RootEntry(
                            type="duplicate_record",
                            id=current_record_id,
                            record=error_record,
                        ))
                        current_duplicate_record = error_record
                        current_record_id = None
                        node_stack = []
                        continue
                    
                    # Fehlender Record-Typ
                    if current_record_id not in self.records:
                        error_record = ParsedRecord(
                            id=current_record_id,
                            original_id=tag,
                            type="ERROR",
                            line=line_num,
                        )
                        self.root_order.append(RootEntry(
                            type="error_record",
                            id=current_record_id,
                            record=error_record,
                        ))
                        current_error_record = error_record
                        current_record_id = None
                        node_stack = []
                        continue
                    
                    # Root-Order-Eintrag für Record
                    self.root_order.append(RootEntry(
                        type="record",
                        id=current_record_id,
                    ))
                elif tag == 'HEAD':
                    current_record_id = None
                    in_header = True
                    current_header = ParsedNode(
                        tag='HEAD',
                        value='',
                        level=0,
                        line=line_num,
                    )
                    header_stack = []
                    current_top_level = None
                    top_level_stack = []
                    current_duplicate_record = None
                    duplicate_node_stack = []
                    current_error_record = None
                    error_node_stack = []
                    
                    # Root-Order-Eintrag für Header
                    self.root_order.append(RootEntry(
                        type="header",
                        node=current_header,
                    ))
                elif tag == 'TRLR':
                    current_record_id = None
                    in_header = False
                    self.trailer = ParsedNode(
                        tag='TRLR',
                        value='',
                        level=0,
                        line=line_num,
                    )
                    current_top_level = None
                    top_level_stack = []
                    current_duplicate_record = None
                    duplicate_node_stack = []
                    current_error_record = None
                    error_node_stack = []
                    
                    # Root-Order-Eintrag für Trailer
                    self.root_order.append(RootEntry(
                        type="trailer",
                        node=self.trailer,
                    ))
                else:
                    # Anderer Level-0-Knoten ohne ID
                    current_record_id = None
                    in_header = False
                    current_top_level = ParsedNode(
                        tag=tag,
                        value=value,
                        level=0,
                        line=line_num,
                    )
                    top_level_stack = []
                    self.top_level_nodes.append(current_top_level)
                    current_duplicate_record = None
                    duplicate_node_stack = []
                    current_error_record = None
                    error_node_stack = []
                    
                    # Root-Order-Eintrag für anderen Level-0-Knoten
                    self.root_order.append(RootEntry(
                        type="other",
                        node=current_top_level,
                    ))
                node_stack = []
                last_level = 0
                continue

            # Level-Sprung erkennen (unabhängig vom Stack)
            if last_level is not None and level > last_level + 1:
                self.warnings.append(
                    f"Zeile {line_num}: Level-Sprung von {last_level} auf {level}"
                )
            last_level = level

            if in_header and current_header is not None:
                # Header-Knoten aufbauen
                node = ParsedNode(
                    tag=tag,
                    value=value,
                    level=level,
                    line=line_num,
                )
                if tag in self.CONTINUATION_TAGS:
                    node.is_continuation = True

                if not header_stack:
                    current_header.children.append(node)
                    header_stack.append((node, level))
                else:
                    while header_stack and header_stack[-1][1] >= level:
                        header_stack.pop()
                    if header_stack:
                        header_stack[-1][0].children.append(node)
                    else:
                        current_header.children.append(node)
                    header_stack.append((node, level))
                continue

            if current_duplicate_record is not None:
                # Knoten für doppelten Datensatz aufbauen
                node = ParsedNode(
                    tag=tag,
                    value=value,
                    level=level,
                    line=line_num,
                )
                if tag in self.CONTINUATION_TAGS:
                    node.is_continuation = True

                if not duplicate_node_stack:
                    current_duplicate_record.nodes.append(node)
                    duplicate_node_stack.append((node, level))
                else:
                    while duplicate_node_stack and duplicate_node_stack[-1][1] >= level:
                        duplicate_node_stack.pop()
                    if duplicate_node_stack:
                        duplicate_node_stack[-1][0].children.append(node)
                    else:
                        current_duplicate_record.nodes.append(node)
                    duplicate_node_stack.append((node, level))
                continue

            if current_error_record is not None:
                # Knoten für fehlerhaften Datensatz aufbauen
                node = ParsedNode(
                    tag=tag,
                    value=value,
                    level=level,
                    line=line_num,
                )
                if tag in self.CONTINUATION_TAGS:
                    node.is_continuation = True

                if not error_node_stack:
                    current_error_record.nodes.append(node)
                    error_node_stack.append((node, level))
                else:
                    while error_node_stack and error_node_stack[-1][1] >= level:
                        error_node_stack.pop()
                    if error_node_stack:
                        error_node_stack[-1][0].children.append(node)
                    else:
                        current_error_record.nodes.append(node)
                    error_node_stack.append((node, level))
                continue

            if current_top_level is not None:
                # Top-Level-Knoten ohne ID aufbauen
                node = ParsedNode(
                    tag=tag,
                    value=value,
                    level=level,
                    line=line_num,
                )
                if tag in self.CONTINUATION_TAGS:
                    node.is_continuation = True

                if not top_level_stack:
                    current_top_level.children.append(node)
                    top_level_stack.append((node, level))
                else:
                    while top_level_stack and top_level_stack[-1][1] >= level:
                        top_level_stack.pop()
                    if top_level_stack:
                        top_level_stack[-1][0].children.append(node)
                    else:
                        current_top_level.children.append(node)
                    top_level_stack.append((node, level))
                continue

            if current_record_id is None:
                # Knoten außerhalb eines Records (z.B. im Header)
                continue

            # Absicherung: Record muss existieren
            if current_record_id not in self.records:
                continue

            # Knoten erstellen
            node = ParsedNode(
                tag=tag,
                value=value,
                level=level,
                line=line_num,
            )

            # Textfortsetzung markieren
            if tag in self.CONTINUATION_TAGS:
                node.is_continuation = True

            # Knoten in den Baum einhängen
            if not node_stack:
                # Erster Knoten des Records
                self.records[current_record_id].nodes.append(node)
                node_stack.append((node, level))
            else:
                # Finde den richtigen Elternknoten
                while node_stack and node_stack[-1][1] >= level:
                    node_stack.pop()

                if node_stack:
                    # Hänge als Kind an
                    node_stack[-1][0].children.append(node)
                else:
                    # Hänge als Top-Level-Knoten an
                    self.records[current_record_id].nodes.append(node)

                node_stack.append((node, level))

        # Header speichern
        self.header = current_header

    def _split_line(self, line: str, line_num: int) -> Optional[Tuple[int, str, str]]:
        """
        Zerlegt eine GEDCOM-Zeile in Level, Tag und Wert.
        
        Returns:
            (level, tag, value) oder None bei ungültiger Zeile
        """
        parts = line.split(maxsplit=2)
        if not parts:
            return None

        try:
            level = int(parts[0])
        except ValueError:
            # Fehler nur einmal pro Zeile melden
            if line_num not in self._error_lines:
                self.errors.append(f"Zeile {line_num}: Ungültiges Level '{parts[0]}'")
                self._error_lines.add(line_num)
            return None

        if len(parts) < 2:
            tag = ''
            # Fehler nur einmal pro Zeile melden
            if line_num not in self._error_lines:
                self.errors.append(f"Zeile {line_num}: Fehlender Tag")
                self._error_lines.add(line_num)
            return None
        else:
            tag = parts[1]

        value = parts[2] if len(parts) > 2 else ''

        return (level, tag, value)

    def get_record_count(self, record_type: str) -> int:
        """
        Zählt Datensätze eines bestimmten Typs.
        """
        return sum(1 for rec in self.records.values() if rec.type == record_type)

    def get_statistics(self) -> Dict[str, int]:
        """
        Liefert Statistiken über die geparsten Datensätze.
        
        Hinweis: Liest den aktuellen Parser-Zustand (self.records).
        """
        stats = {}
        for rec in self.records.values():
            if rec.type not in stats:
                stats[rec.type] = 0
            stats[rec.type] += 1
        return stats
    