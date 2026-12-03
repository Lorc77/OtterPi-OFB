"""
GEDCOM 5.5.1 Importer - Phase 2

Überführt GEDCOM-Daten in das interne OFB-Datenmodell.
Verwendet den GedcomParser für die Rohdaten.
"""

from dataclasses import dataclass, field

from models import (
    DateType,
    DateValue,
    Event,
    EventType,
    Family,
    FamilyPartner,
    FamilyType,
    Name,
    OFBData,
    Person,
    Place,
    RawData,
    RawNode,
    Relation,
    RelationType,
    Sex,
    Source,
    SourceCitation,
)

from .gedcom_parser import GedcomParser, ParsedGedcom, ParsedNode, ParsedRecord


@dataclass
class ImportReport:
    """Bericht über den Import."""

    # Quelldatei
    source_file: str = ""
    source_format: str = ""

    # Grundzählungen
    persons: int = 0
    families: int = 0
    events: int = 0
    sources: int = 0
    places: int = 0
    relations: int = 0
    citations: int = 0
    godp_freetexts: int = 0

    # Detailzählungen
    sources_without_id: int = 0
    non_referential_sources: int = 0
    unknown_tags: list[str] = field(default_factory=list)

    # Fehler und Warnungen
    parser_errors: list[str] = field(default_factory=list)
    parser_warnings: list[str] = field(default_factory=list)
    validation_errors: list[str] = field(default_factory=list)
    validation_warnings: list[str] = field(default_factory=list)
    special_family_warnings: list[str] = field(default_factory=list)  # NEU: _STAT/_MARR/_FREL
    special_uid_warnings: list[str] = field(default_factory=list)  # NEU: mehrere/fehlende _UID

    # Zeit
    duration_seconds: float = 0.0

    @property
    def total_errors(self) -> int:
        """Gesamtzahl der Fehler."""
        return len(self.parser_errors) + len(self.validation_errors)

    @property
    def total_warnings(self) -> int:
        """Gesamtzahl der Warnungen."""
        return (
            len(self.parser_warnings)
            + len(self.validation_warnings)
            + len(self.unknown_tags)
            + len(self.special_family_warnings)
            + len(self.special_uid_warnings)
        )

    @property
    def status(self) -> str:
        """Gesamtstatus des Imports."""
        if self.total_errors > 0:
            return "FEHLER"
        elif self.total_warnings > 0:
            return "MIT WARNUNGEN"
        else:
            return "ERFOLGREICH"

    def to_text(self) -> str:
        """Erstellt einen lesbaren Bericht."""
        lines = []
        lines.append("=" * 60)
        lines.append("GEDCOM 5.5.1 IMPORT-BERICHT")
        lines.append("=" * 60)
        lines.append(f"Datei: {self.source_file}")
        lines.append(f"Format: {self.source_format}")
        lines.append(f"Dauer: {self.duration_seconds:.2f} Sekunden")
        lines.append(f"Status: {self.status}")
        lines.append("")
        lines.append("DATENSÄTZE:")
        lines.append(f"  Personen:            {self.persons}")
        lines.append(f"  Familien:            {self.families}")
        lines.append(f"  Ereignisse:          {self.events}")
        lines.append(f"  Quellen:             {self.sources}")
        lines.append(f"  Orte:                {self.places}")
        lines.append(f"  Beziehungen:         {self.relations}")
        lines.append(f"  Quellenzuordnungen:  {self.citations}")
        lines.append(f"  _GODP-Freitexte:     {self.godp_freetexts}")
        lines.append("")
        lines.append("DETAILS:")
        lines.append(f"  SOUR-Knoten ohne Quellen-ID:  {self.sources_without_id}")
        lines.append(f"  Nicht-referenzielle SOUR:     {self.non_referential_sources}")
        lines.append("")

        if self.unknown_tags:
            lines.append(f"UNBEKANNTE TAGS ({len(self.unknown_tags)}):")
            for tag in sorted(self.unknown_tags):
                lines.append(f"  {tag}")
            lines.append("")

        if self.parser_errors:
            lines.append(f"PARSER-FEHLER ({len(self.parser_errors)}):")
            for error in self.parser_errors[:20]:
                lines.append(f"  {error}")
            if len(self.parser_errors) > 20:
                lines.append(f"  ... und {len(self.parser_errors) - 20} weitere")
            lines.append("")

        if self.parser_warnings:
            lines.append(f"PARSER-WARNUNGEN ({len(self.parser_warnings)}):")
            for warning in self.parser_warnings[:20]:
                lines.append(f"  {warning}")
            if len(self.parser_warnings) > 20:
                lines.append(f"  ... und {len(self.parser_warnings) - 20} weitere")
            lines.append("")

        if self.validation_errors:
            lines.append(f"VALIDIERUNGSFEHLER ({len(self.validation_errors)}):")
            for error in self.validation_errors[:20]:
                lines.append(f"  {error}")
            if len(self.validation_errors) > 20:
                lines.append(f"  ... und {len(self.validation_errors) - 20} weitere")
            lines.append("")

        if self.validation_warnings:
            lines.append(f"VALIDIERUNGSWARNUNGEN ({len(self.validation_warnings)}):")
            for warning in self.validation_warnings[:20]:
                lines.append(f"  {warning}")
            if len(self.validation_warnings) > 20:
                lines.append(f"  ... und {len(self.validation_warnings) - 20} weitere")
            lines.append("")

        if self.special_family_warnings:
            lines.append(f"BESONDERE FAMILIEN ({len(self.special_family_warnings)}):")
            for warning in self.special_family_warnings[:20]:
                lines.append(f"  {warning}")
            if len(self.special_family_warnings) > 20:
                lines.append(f"  ... und {len(self.special_family_warnings) - 20} weitere")
            lines.append("")

        if self.special_uid_warnings:
            lines.append(f"UID-WARNUNGEN ({len(self.special_uid_warnings)}):")
            for warning in self.special_uid_warnings[:20]:
                lines.append(f"  {warning}")
            if len(self.special_uid_warnings) > 20:
                lines.append(f"  ... und {len(self.special_uid_warnings) - 20} weitere")
            lines.append("")

        lines.append("=" * 60)
        lines.append(f"GESAMT: {self.total_errors} Fehler, {self.total_warnings} Warnungen")
        lines.append("=" * 60)

        return "\n".join(lines)


class Gedcom551Importer:
    """
    Importiert GEDCOM 5.5.1 Daten in das OFB-Datenmodell.
    """

    # Bekannte Tags, die nicht als unbekannt gemeldet werden
    KNOWN_TAGS = {
        # Personen
        "INDI",
        "NAME",
        "GIVN",
        "SURN",
        "NPFX",
        "NSFX",
        "NICK",
        "SEX",
        "BIRT",
        "CHR",
        "DEAT",
        "BURI",
        "OCCU",
        "RELI",
        "NOTE",
        "SOUR",
        "FAMC",
        "FAMS",
        "_UID",
        "RIN",
        "CHAN",
        "DATE",
        "TIME",
        # Familien
        "FAM",
        "HUSB",
        "WIFE",
        "CHIL",
        "MARR",
        "DIV",
        # Ereignisse
        "EVEN",
        "PLAC",
        "ADDR",
        "CAUS",
        "AGE",
        "DATA",
        "TEXT",
        # Quellen
        "TITL",
        "ABBR",
        "AUTH",
        "PUBL",
        "PAGE",
        "QUAY",
        # Orte
        "_LOC",
        "_POST",
        "_GOV",
        "_STAE",
        "_CTRY",
        "MAP",
        "LATI",
        "LONG",
        # Beziehungen
        "_ASSO",
        "_GODP",
        "_WITN",
        "RELA",
        # Sonstige
        "HEAD",
        "TRLR",
        "SUBM",
        "GEDC",
        "VERS",
        "FORM",
        "CHAR",
        "CONC",
        "CONT",
        "TYPE",
        "STAT",
        "_PRTY",
        "_DESC",
        "_TODO",
        "_CREA",
        "_INET",
        "_MHRM",
        "_MHSM",
        "_RDATE",
        "_SDATE",
        "_FREL",
        "_MARNM",
        "_RUFNAME",
        "_MARR",
        "_STAT",
        # Bekannt, aber nicht normalisiert (bleiben in RawData)
        "CORP",
        "FILE",
        "_HOME",
        "_NAVI",
        "_NAVM",
    }

    def __init__(self):
        self.parser = GedcomParser()
        self.ofb = OFBData()
        self.report = ImportReport()
        self.event_counter = 0
        self.relation_counter = 0
        # Zuordnung: ParsedNode-Objekt -> event_id
        self._event_map: dict[int, str] = {}

    def import_file(self, filepath: str) -> tuple[OFBData, ImportReport]:
        """
        Importiert eine GEDCOM-Datei.

        Returns:
            (OFBData, ImportReport)
        """
        import time

        start_time = time.time()

        # Zurücksetzen für erneuten Import
        self.ofb = OFBData()
        self.report = ImportReport()
        self.event_counter = 0
        self.relation_counter = 0
        self._event_map = {}

        # Quelldatei merken
        self.report.source_file = filepath

        # GEDCOM parsen
        parsed = self.parser.parse_file(filepath)

        # Parser-Meldungen übernehmen
        self.report.source_format = parsed.source_format
        self.report.parser_errors.extend(parsed.errors)
        self.report.parser_warnings.extend(parsed.warnings)

        # Importphasen
        self._import_places(parsed)
        self._import_sources(parsed)
        self._import_persons(parsed)
        self._import_families(parsed)
        self._reconcile_family_links()
        self._import_events(parsed)
        self._import_relations(parsed)
        self._import_family_relations(parsed)
        self._import_citations(parsed)

        # Unbekannte Tags sammeln
        self._collect_unknown_tags(parsed)

        # Validierung
        validation = self.ofb.validate_all()
        self.report.validation_errors.extend(validation.errors)
        self.report.validation_warnings.extend(validation.warnings)

        # Dauer
        self.report.duration_seconds = time.time() - start_time

        return self.ofb, self.report

    def _next_event_id(self) -> str:
        """Generiert die nächste Ereignis-ID."""
        self.event_counter += 1
        return f"EV{self.event_counter}"

    def _next_relation_id(self) -> str:
        """Generiert die nächste Beziehungs-ID."""
        self.relation_counter += 1
        return f"REL{self.relation_counter}"

    def _find_child(self, node: ParsedNode, tag: str) -> ParsedNode | None:
        """Findet einen Kindknoten mit bestimmtem Tag."""
        for child in node.children:
            if child.tag == tag:
                return child
        return None

    def _find_children(self, node: ParsedNode, tag: str) -> list[ParsedNode]:
        """Findet alle Kindknoten mit bestimmtem Tag."""
        return [child for child in node.children if child.tag == tag]

    def _collect_unknown_tags(self, parsed: ParsedGedcom) -> None:
        """Sammelt unbekannte Tags aus allen Records."""
        found_tags = set()
        for record in parsed.records.values():
            self._collect_tags_recursive(record.nodes, found_tags)

        # Auch Header und Trailer durchsuchen
        if parsed.header:
            self._collect_tags_recursive(parsed.header.children, found_tags)
        if parsed.trailer:
            self._collect_tags_recursive(parsed.trailer.children, found_tags)

        for tag in sorted(found_tags):
            if tag not in self.KNOWN_TAGS:
                self.report.unknown_tags.append(tag)

    def _collect_tags_recursive(self, nodes: list[ParsedNode], found_tags: set[str]) -> None:
        """Sammelt alle Tags rekursiv."""
        for node in nodes:
            found_tags.add(node.tag)
            self._collect_tags_recursive(node.children, found_tags)

    def _build_text_from_node(self, node: ParsedNode) -> str:
        """Baut den vollständigen Text aus einem Knoten inkl. CONC/CONT rekursiv."""
        text = node.value
        for child in node.children:
            if child.tag == "CONC":
                text += self._build_text_from_node(child)
            elif child.tag == "CONT":
                text += "\n" + self._build_text_from_node(child)
        return text

    def _parse_date(self, node: ParsedNode | None) -> DateValue | None:
        """Parst einen DATE-Knoten in ein DateValue."""
        if node is None or not node.value:
            return None

        original = node.value.strip()
        date = DateValue(original=original)

        # Einfache Datumsformate
        if original.startswith("ABT "):
            date.type = DateType.APPROXIMATE
            date.year = self._parse_year(original[4:])
        elif original.startswith("BEF "):
            date.type = DateType.BEFORE
            date.year = self._parse_year(original[4:])
        elif original.startswith("AFT "):
            date.type = DateType.AFTER
            date.year = self._parse_year(original[4:])
        elif original.startswith("BET ") and " AND " in original:
            date.type = DateType.BETWEEN
            parts = original[4:].split(" AND ")
            date.date1 = parts[0].strip()
            date.date2 = parts[1].strip()
        elif original.startswith("FROM ") and " TO " in original:
            date.type = DateType.RANGE
            parts = original[5:].split(" TO ")
            date.date1 = parts[0].strip()
            date.date2 = parts[1].strip()
        elif original.startswith("TO "):
            date.type = DateType.RANGE
            date.date2 = original[3:].strip()
        else:
            # Versuche exaktes Datum: DD MON YYYY
            parts = original.split()
            if len(parts) == 3:
                day = self._parse_int(parts[0])
                month = self._parse_month(parts[1])
                year = self._parse_int(parts[2])

                # Nur EXACT, wenn Tag gültig (1-31), Monat erkannt und Jahr vorhanden
                if year and month and day and 1 <= day <= 31:
                    date.type = DateType.EXACT
                    date.year = year
                    date.month = month
                    date.day = day
                else:
                    date.type = DateType.UNKNOWN
            elif len(parts) == 2:
                # MON YYYY
                month = self._parse_month(parts[0])
                year = self._parse_int(parts[1])
                if year and month:
                    date.type = DateType.EXACT
                    date.year = year
                    date.month = month
                else:
                    date.type = DateType.UNKNOWN
            elif len(parts) == 1:
                year = self._parse_int(parts[0])
                if year:
                    date.type = DateType.EXACT
                    date.year = year
                else:
                    date.type = DateType.UNKNOWN
            else:
                date.type = DateType.UNKNOWN

        return date

    def _parse_year(self, text: str) -> int | None:
        """Extrahiert eine Jahreszahl aus einem Text."""
        import re

        match = re.search(r"\d{3,4}", text)
        if match:
            return int(match.group())
        return None

    def _parse_int(self, text: str) -> int | None:
        """Parst einen Integer."""
        try:
            return int(text)
        except ValueError:
            return None

    def _parse_month(self, text: str) -> int | None:
        """Parst einen Monatsnamen."""
        months = {
            "JAN": 1,
            "FEB": 2,
            "MAR": 3,
            "APR": 4,
            "MAY": 5,
            "JUN": 6,
            "JUL": 7,
            "AUG": 8,
            "SEP": 9,
            "OCT": 10,
            "NOV": 11,
            "DEC": 12,
        }
        return months.get(text.upper()[:3])

    def _import_places(self, parsed: ParsedGedcom) -> None:
        """Importiert Orte (_LOC)."""
        for record_id, record in parsed.records.items():
            if record.type != "_LOC":
                continue

            place = Place(id=record_id)

            # Name
            name_node = self._find_child_by_tag(record.nodes, "NAME")
            if name_node:
                place.name = self._build_text_from_node(name_node)

            # Postleitzahl
            post_node = self._find_child_by_tag(record.nodes, "_POST")
            if post_node:
                place.postal_code = self._build_text_from_node(post_node)

            # GOV-ID
            gov_node = self._find_child_by_tag(record.nodes, "_GOV")
            if gov_node:
                place.gov_id = self._build_text_from_node(gov_node)

            # Bundesland
            state_node = self._find_child_by_tag(record.nodes, "_STAE")
            if state_node:
                place.state = self._build_text_from_node(state_node)

            # Land
            country_node = self._find_child_by_tag(record.nodes, "_CTRY")
            if country_node:
                place.country = self._build_text_from_node(country_node)

            # Koordinaten
            map_node = self._find_child_by_tag(record.nodes, "MAP")
            if map_node:
                lati_node = self._find_child_by_tag(map_node.children, "LATI")
                long_node = self._find_child_by_tag(map_node.children, "LONG")
                if lati_node:
                    place.latitude = self._parse_coordinate(lati_node.value)
                if long_node:
                    place.longitude = self._parse_coordinate(long_node.value)

            # Notizen
            note_node = self._find_child_by_tag(record.nodes, "NOTE")
            if note_node:
                place.notes = self._build_text_from_node(note_node)

            # Rohdaten
            place.raw = self._build_raw_data(record)

            self.ofb.add_place(place)
            self.report.places += 1

    def _find_child_by_tag(self, nodes: list[ParsedNode], tag: str) -> ParsedNode | None:
        """Findet einen Kindknoten mit bestimmtem Tag in einer Liste."""
        for node in nodes:
            if node.tag == tag:
                return node
        return None

    def _parse_coordinate(self, text: str) -> float | None:
        """Parst eine Koordinate (z.B. N50.123 oder E11.456)."""
        text = text.strip()
        if not text:
            return None

        try:
            if text[0] in ("S", "W"):
                return -float(text[1:])
            elif text[0] in ("N", "E"):
                return float(text[1:])
            else:
                return float(text)
        except ValueError:
            return None

    def _import_sources(self, parsed: ParsedGedcom) -> None:
        """Importiert Quellen (SOUR)."""
        for record_id, record in parsed.records.items():
            if record.type != "SOUR":
                continue

            source = Source(id=record_id)

            # Titel
            title_node = self._find_child_by_tag(record.nodes, "TITL")
            if title_node:
                source.title = self._build_text_from_node(title_node)

            # Abkürzung
            abbr_node = self._find_child_by_tag(record.nodes, "ABBR")
            if abbr_node:
                source.abbreviation = self._build_text_from_node(abbr_node)

            # Autor
            auth_node = self._find_child_by_tag(record.nodes, "AUTH")
            if auth_node:
                source.author = self._build_text_from_node(auth_node)

            # Publikation
            publ_node = self._find_child_by_tag(record.nodes, "PUBL")
            if publ_node:
                source.publication = self._build_text_from_node(publ_node)

            # Rohdaten
            source.raw = self._build_raw_data(record)

            self.ofb.add_source(source)
            self.report.sources += 1

    def _import_persons(self, parsed: ParsedGedcom) -> None:
        """Importiert Personen (INDI)."""
        for record_id, record in parsed.records.items():
            if record.type != "INDI":
                continue

            person = Person(id=record_id)

            # UID (erste UID vor dem ersten NAME = primäre Identität)
            primary_uid = ""
            extra_uids = []
            seen_name = False
            for node in record.nodes:
                if node.tag == "NAME":
                    seen_name = True
                elif node.tag == "_UID":
                    uid_value = node.value.strip()
                    if not seen_name and not primary_uid:
                        primary_uid = uid_value
                    else:
                        extra_uids.append(uid_value)
            person.uid = primary_uid
            person.uid_aliases = extra_uids
            if extra_uids:
                self.report.special_uid_warnings.append(
                    f"Person {record_id}: {len(extra_uids)} zusätzliche UID(s) (Merge-Rest)"
                )
            if not primary_uid:
                self.report.special_uid_warnings.append(f"Person {record_id}: keine UID")

            # Namen
            name_nodes = [n for n in record.nodes if n.tag == "NAME"]
            for i, name_node in enumerate(name_nodes):
                name = self._parse_name(name_node, i == 0)
                if name:
                    person.names.append(name)

            # Geschlecht
            sex_node = self._find_child_by_tag(record.nodes, "SEX")
            if sex_node:
                sex_value = sex_node.value.strip().upper()
                if sex_value == "M":
                    person.sex = Sex.MALE
                elif sex_value == "F":
                    person.sex = Sex.FEMALE
                else:
                    person.sex = Sex.UNKNOWN

            # Berufe werden als Event(type=OCCUPATION) importiert (siehe _import_person_events)

            # Religion (Personenebene = aktuell, CHR = Taufreligion)
            person_reli_node = self._find_child_by_tag(record.nodes, "RELI")
            person_reli = self._build_text_from_node(person_reli_node) if person_reli_node else ""
            chr_node = self._find_child_by_tag(record.nodes, "CHR")
            chr_reli = ""
            if chr_node:
                chr_reli_node = self._find_child_by_tag(chr_node.children, "RELI")
                if chr_reli_node:
                    chr_reli = self._build_text_from_node(chr_reli_node)

            if person_reli:
                person.religion = person_reli
                if chr_reli and chr_reli != person_reli:
                    person.religion_baptism = chr_reli
            elif chr_reli:
                person.religion = chr_reli

            # Notizen (mit CONC/CONT)
            note_nodes = [n for n in record.nodes if n.tag == "NOTE"]
            for note_node in note_nodes:
                if note_node.value:
                    person.notes.append(self._build_text_from_node(note_node))

            # Freitext-Quellen (SOUR ohne @ID@)
            for sour_node in record.nodes:
                if (
                    sour_node.tag == "SOUR"
                    and sour_node.value
                    and not (sour_node.value.startswith("@") and sour_node.value.endswith("@"))
                ):
                    person.source_freetext.append(self._build_text_from_node(sour_node))

            # Familienreferenzen
            famc_nodes = [n for n in record.nodes if n.tag == "FAMC"]
            for famc_node in famc_nodes:
                if famc_node.value.startswith("@") and famc_node.value.endswith("@"):
                    person.child_in.append(famc_node.value[1:-1])

            fams_nodes = [n for n in record.nodes if n.tag == "FAMS"]
            for fams_node in fams_nodes:
                if fams_node.value.startswith("@") and fams_node.value.endswith("@"):
                    person.families.append(fams_node.value[1:-1])

            # Rohdaten
            person.raw = self._build_raw_data(record)

            self.ofb.add_person(person)
            self.report.persons += 1

    def _parse_name(self, name_node: ParsedNode, is_primary: bool) -> Name | None:
        """Parst einen NAME-Knoten in ein Name-Objekt."""
        full = self._build_text_from_node(name_node)

        given = ""
        surname = ""
        prefix = ""
        suffix = ""
        married_name = ""
        call_name = ""
        name_type = "primary" if is_primary else "variant"

        # GIVN
        givn_node = self._find_child_by_tag(name_node.children, "GIVN")
        if givn_node:
            given = self._build_text_from_node(givn_node)

        # SURN
        surn_node = self._find_child_by_tag(name_node.children, "SURN")
        if surn_node:
            surname = self._build_text_from_node(surn_node)

        # NPFX (Titel)
        npfx_node = self._find_child_by_tag(name_node.children, "NPFX")
        if npfx_node:
            prefix = self._build_text_from_node(npfx_node)

        # NSFX (Suffix)
        nsfx_node = self._find_child_by_tag(name_node.children, "NSFX")
        if nsfx_node:
            suffix = self._build_text_from_node(nsfx_node)

        # _MARNM (Ehename)
        marnm_node = self._find_child_by_tag(name_node.children, "_MARNM")
        if marnm_node:
            married_name = self._build_text_from_node(marnm_node)

        # _RUFNAME (Rufname)
        rufname_node = self._find_child_by_tag(name_node.children, "_RUFNAME")
        if rufname_node:
            call_name = self._build_text_from_node(rufname_node)

        # TYPE
        type_node = self._find_child_by_tag(name_node.children, "TYPE")
        if type_node:
            type_value = type_node.value.lower()
            if type_value in ("unified", "variant", "aka", "nickname"):
                name_type = type_value

        return Name(
            full=full,
            given=given,
            surname=surname,
            type=name_type,
            prefix=prefix,
            suffix=suffix,
            married_name=married_name,
            call_name=call_name,
        )

    def _import_families(self, parsed: ParsedGedcom) -> None:
        """Importiert Familien (FAM)."""
        for record_id, record in parsed.records.items():
            if record.type != "FAM":
                continue

            family = Family(id=record_id)

            # Partner
            husband_nodes = [n for n in record.nodes if n.tag == "HUSB"]
            for node in husband_nodes:
                if node.value.startswith("@") and node.value.endswith("@"):
                    family.partners.append(
                        FamilyPartner(
                            person_id=node.value[1:-1],
                            role="HUSB",
                        )
                    )

            wife_nodes = [n for n in record.nodes if n.tag == "WIFE"]
            for node in wife_nodes:
                if node.value.startswith("@") and node.value.endswith("@"):
                    family.partners.append(
                        FamilyPartner(
                            person_id=node.value[1:-1],
                            role="WIFE",
                        )
                    )

            # Kinder
            child_nodes = [n for n in record.nodes if n.tag == "CHIL"]
            for node in child_nodes:
                if node.value.startswith("@") and node.value.endswith("@"):
                    family.children.append(node.value[1:-1])

            # Typ: MARR vorhanden → MARRIAGE
            if any(n.tag == "MARR" for n in record.nodes):
                family.type = FamilyType.MARRIAGE

            # Notizen (mit CONC/CONT)
            note_nodes = [n for n in record.nodes if n.tag == "NOTE"]
            for note_node in note_nodes:
                if note_node.value:
                    family.notes.append(self._build_text_from_node(note_node))

            # Freitext-Quellen (SOUR ohne @ID@)
            for sour_node in record.nodes:
                if (
                    sour_node.tag == "SOUR"
                    and sour_node.value
                    and not (sour_node.value.startswith("@") and sour_node.value.endswith("@"))
                ):
                    family.source_freetext.append(self._build_text_from_node(sour_node))

            # Besondere Familien-Tags als Warnung
            stat_node = self._find_child_by_tag(record.nodes, "_STAT")
            if stat_node:
                self.report.special_family_warnings.append(
                    f"Familie {record_id}: _STAT {stat_node.value}"
                )
            marr_node = self._find_child_by_tag(record.nodes, "_MARR")
            if marr_node:
                self.report.special_family_warnings.append(
                    f"Familie {record_id}: _MARR {marr_node.value}"
                )
            for child_node in record.nodes:
                if child_node.tag == "CHIL":
                    frel_node = self._find_child_by_tag(child_node.children, "_FREL")
                    if frel_node:
                        self.report.special_family_warnings.append(
                            f"Familie {record_id}: CHIL {child_node.value} _FREL {frel_node.value}"
                        )

            # Rohdaten
            family.raw = self._build_raw_data(record)

            self.ofb.add_family(family)
            self.report.families += 1

    def _reconcile_family_links(self) -> None:
        """Stellt sicher, dass child_in und children konsistent sind."""
        for family_id, family in self.ofb.families.items():
            for child_id in family.children:
                child = self.ofb.get_person(child_id)
                if child and family_id not in child.child_in:
                    child.child_in.append(family_id)
                    self.report.validation_warnings.append(
                        f"Familie {family_id}: Kind {child_id} ohne FAMC, ergänzt"
                    )
        for person_id, person in self.ofb.persons.items():
            for family_id in person.child_in:
                family = self.ofb.get_family(family_id)
                if family and person_id not in family.children:
                    family.children.append(person_id)
                    self.report.validation_warnings.append(
                        f"Person {person_id}: FAMC {family_id} ohne CHIL, ergänzt"
                    )

    def _import_events(self, parsed: ParsedGedcom) -> None:
        """Importiert Ereignisse (BIRT, CHR, DEAT, BURI, MARR, OCCU)."""
        for _record_id, record in parsed.records.items():
            if record.type == "INDI":
                self._import_person_events(record)
            elif record.type == "FAM":
                self._import_family_events(record)

    def _import_person_events(self, record: ParsedRecord) -> None:
        """Importiert Ereignisse einer Person."""
        person_id = record.id
        person = self.ofb.get_person(person_id)
        if not person:
            return

        # Ereignis-Tags
        event_tags = {
            "BIRT": EventType.BIRTH,
            "CHR": EventType.CHRISTENING,
            "DEAT": EventType.DEATH,
            "BURI": EventType.BURIAL,
            "OCCU": EventType.OCCUPATION,
        }

        for tag, event_type in event_tags.items():
            event_nodes = [n for n in record.nodes if n.tag == tag]
            for event_node in event_nodes:
                event = self._build_event(event_node, event_type, person_id)
                if event:
                    self.ofb.add_event(event)
                    person.events.append(event.id)
                    self.report.events += 1

                    # Zuordnung speichern: id(event_node) -> event_id
                    self._event_map[id(event_node)] = event.id

    def _import_family_events(self, record: ParsedRecord) -> None:
        """Importiert Ereignisse einer Familie."""
        family_id = record.id
        family = self.ofb.get_family(family_id)
        if not family:
            return

        # Heirat
        marr_nodes = [n for n in record.nodes if n.tag == "MARR"]
        for marr_node in marr_nodes:
            event = self._build_event(marr_node, EventType.MARRIAGE, None)
            if event:
                # Teilnehmer: beide Partner
                for partner in family.partners:
                    event.participants.append(partner.person_id)

                self.ofb.add_event(event)
                family.marriage = event.id
                family.events.append(event.id)
                event.families.append(family_id)
                self.report.events += 1

                # Auch die Personen müssen auf das Ereignis verweisen!
                for partner in family.partners:
                    person = self.ofb.get_person(partner.person_id)
                    if person and event.id not in person.events:
                        person.events.append(event.id)

        # Scheidung
        div_nodes = [n for n in record.nodes if n.tag == "DIV"]
        for div_node in div_nodes:
            event = self._build_event(div_node, EventType.DIVORCE, None)
            if event:
                # Teilnehmer: beide Partner
                for partner in family.partners:
                    event.participants.append(partner.person_id)

                self.ofb.add_event(event)
                family.events.append(event.id)
                event.families.append(family_id)
                self.report.events += 1

                # Auch die Personen müssen auf das Ereignis verweisen!
                for partner in family.partners:
                    person = self.ofb.get_person(partner.person_id)
                    if person and event.id not in person.events:
                        person.events.append(event.id)

    def _build_event(
        self, node: ParsedNode, event_type: EventType, person_id: str | None
    ) -> Event | None:
        """Baut ein Event aus einem Ereignis-Knoten."""
        event = Event(
            id=self._next_event_id(),
            type=event_type,
        )

        if person_id:
            event.participants.append(person_id)

        # Wert (für OCCU: Berufstext)
        if node.value:
            event.value = self._build_text_from_node(node)

        # Datum
        date_node = self._find_child_by_tag(node.children, "DATE")
        event.date = self._parse_date(date_node)

        # Ort
        plac_node = self._find_child_by_tag(node.children, "PLAC")
        if plac_node:
            # _LOC-Referenz suchen
            loc_node = self._find_child_by_tag(plac_node.children, "_LOC")
            place_id: str | None = None
            if loc_node and loc_node.value.startswith("@") and loc_node.value.endswith("@"):
                candidate = loc_node.value[1:-1]
                if candidate in self.ofb.places:
                    place_id = candidate
            if place_id is None:
                # Fallback: PLAC-Text ohne (auflösbare) _LOC-Referenz
                place_name = self._build_text_from_node(plac_node).strip()
                if place_name:
                    place_id = f"PLAC:{place_name}"
                    if place_id not in self.ofb.places:
                        self.ofb.add_place(Place(id=place_id, name=place_name))
                        self.report.places += 1
            event.place = place_id

        # Adresse (ADDR)
        addr_node = self._find_child_by_tag(node.children, "ADDR")
        if addr_node:
            event.address = self._build_text_from_node(addr_node)

        # Alter (AGE)
        age_node = self._find_child_by_tag(node.children, "AGE")
        if age_node:
            event.age = age_node.value

        # Notizen (mit CONC/CONT)
        note_nodes = [n for n in node.children if n.tag == "NOTE"]
        for note_node in note_nodes:
            if note_node.value:
                event.notes.append(self._build_text_from_node(note_node))

        # Freitext-Quellen (SOUR ohne @ID@)
        for sour_node in node.children:
            if (
                sour_node.tag == "SOUR"
                and sour_node.value
                and not (sour_node.value.startswith("@") and sour_node.value.endswith("@"))
            ):
                event.source_freetext.append(self._build_text_from_node(sour_node))

        # Todesursache
        caus_nodes = [n for n in node.children if n.tag == "CAUS"]
        for caus_node in caus_nodes:
            if caus_node.value:
                event.causes.append(caus_node.value)

        # Rohdaten
        event.raw = RawData(
            source_format="GEDCOM 5.5.1",
            original_id=node.tag,
            nodes=[self._node_to_raw_node(node)],
        )

        return event

    def _get_event_id_for_node(self, node: ParsedNode) -> str | None:
        """Findet die Event-ID für einen spezifischen Ereignis-Knoten."""
        return self._event_map.get(id(node))

    def _import_relations(self, parsed: ParsedGedcom) -> None:
        """Importiert Beziehungen (_ASSO, _GODP)."""
        for _record_id, record in parsed.records.items():
            if record.type != "INDI":
                continue

            person_id = record.id

            # _ASSO und _GODP finden (unter CHR-Ereignissen)
            for node in record.nodes:
                if node.tag in ("CHR", "BIRT"):
                    # Event-ID für dieses Ereignis finden
                    event_id = self._get_event_id_for_node(node)

                    # _ASSO-Knoten
                    asso_nodes = [n for n in node.children if n.tag == "_ASSO"]
                    for asso_node in asso_nodes:
                        if not (asso_node.value.startswith("@") and asso_node.value.endswith("@")):
                            continue

                        related_person_id = asso_node.value[1:-1]

                        # RELA suchen
                        rela_node = self._find_child_by_tag(asso_node.children, "RELA")
                        role = rela_node.value if rela_node else ""

                        relation = Relation(
                            id=self._next_relation_id(),
                            type=RelationType.GODPARENT
                            if role.lower() == "godparent"
                            else RelationType.OTHER,
                            person_id=person_id,
                            related_person_id=related_person_id,
                            event_id=event_id,
                            role_original=role,
                            is_structured=True,
                        )

                        # Rohdaten
                        relation.raw = self._build_raw_data_for_node(asso_node)

                        self.ofb.add_relation(relation)
                        self.report.relations += 1

                    # _GODP finden
                    godp_nodes = [n for n in node.children if n.tag == "_GODP"]
                    for godp_node in godp_nodes:
                        relation = Relation(
                            id=self._next_relation_id(),
                            type=RelationType.GODPARENT,
                            person_id=person_id,
                            related_person_id=None,
                            event_id=event_id,
                            note=godp_node.value,
                            is_structured=False,
                        )

                        # Rohdaten
                        relation.raw = self._build_raw_data_for_node(godp_node)

                        self.ofb.add_relation(relation)
                        self.report.godp_freetexts += 1

    def _import_family_relations(self, parsed: ParsedGedcom) -> None:
        """Importiert Familien-Beziehungen (_ASSO, _WITN unter MARR)."""
        for _record_id, record in parsed.records.items():
            if record.type != "FAM":
                continue

            family_id = record.id
            family = self.ofb.get_family(family_id)
            if not family:
                continue

            for node in record.nodes:
                if node.tag != "MARR":
                    continue

                event_id = family.marriage

                # _ASSO-Knoten (strukturierter Trauzeuge)
                asso_nodes = [n for n in node.children if n.tag == "_ASSO"]
                for asso_node in asso_nodes:
                    if not (asso_node.value.startswith("@") and asso_node.value.endswith("@")):
                        continue
                    related_person_id = asso_node.value[1:-1]
                    rela_node = self._find_child_by_tag(asso_node.children, "RELA")
                    role = rela_node.value if rela_node else ""
                    relation = Relation(
                        id=self._next_relation_id(),
                        type=RelationType.WITNESS
                        if "witness" in role.lower()
                        else RelationType.OTHER,
                        family_id=family_id,
                        related_person_id=related_person_id,
                        event_id=event_id,
                        role_original=role,
                        is_structured=True,
                    )
                    relation.raw = self._build_raw_data_for_node(asso_node)
                    self.ofb.add_relation(relation)
                    self.report.relations += 1

                # _WITN-Knoten (Freitext-Trauzeuge)
                witn_nodes = [n for n in node.children if n.tag == "_WITN"]
                for witn_node in witn_nodes:
                    relation = Relation(
                        id=self._next_relation_id(),
                        type=RelationType.WITNESS,
                        family_id=family_id,
                        related_person_id=None,
                        event_id=event_id,
                        note=witn_node.value,
                        is_structured=False,
                    )
                    relation.raw = self._build_raw_data_for_node(witn_node)
                    self.ofb.add_relation(relation)
                    self.report.relations += 1

    def _import_citations(self, parsed: ParsedGedcom) -> None:
        """Importiert Quellenzuordnungen (SOUR)."""
        for _record_id, record in parsed.records.items():
            if record.type == "INDI":
                self._import_person_citations(record)
            elif record.type == "FAM":
                self._import_family_citations(record)

    def _import_person_citations(self, record: ParsedRecord) -> None:
        """Importiert Quellenzuordnungen einer Person."""
        person_id = record.id

        # SOUR auf Personenebene
        for node in record.nodes:
            if node.tag == "SOUR":
                if node.value.startswith("@") and node.value.endswith("@"):
                    citation = self._build_citation(node, "person", person_id)
                    if citation:
                        self.ofb.add_citation(citation)
                        self.report.citations += 1
                elif node.value:
                    # Nicht-referenzieller SOUR-Text
                    self.report.non_referential_sources += 1
                else:
                    # SOUR-Knoten ohne Quellen-ID
                    self.report.sources_without_id += 1

            # SOUR auf Ereignisebene
            if node.tag in ("BIRT", "CHR", "DEAT", "BURI", "OCCU"):
                event_id = self._get_event_id_for_node(node)
                if event_id:
                    for child in node.children:
                        if child.tag == "SOUR":
                            if child.value.startswith("@") and child.value.endswith("@"):
                                citation = self._build_citation(child, "event", event_id)
                                if citation:
                                    self.ofb.add_citation(citation)
                                    self.report.citations += 1
                            elif child.value:
                                self.report.non_referential_sources += 1
                            else:
                                self.report.sources_without_id += 1

    def _import_family_citations(self, record: ParsedRecord) -> None:
        """Importiert Quellenzuordnungen einer Familie."""
        family_id = record.id

        # SOUR auf Familienebene
        for node in record.nodes:
            if node.tag == "SOUR":
                if node.value.startswith("@") and node.value.endswith("@"):
                    citation = self._build_citation(node, "family", family_id)
                    if citation:
                        self.ofb.add_citation(citation)
                        self.report.citations += 1
                elif node.value:
                    self.report.non_referential_sources += 1
                else:
                    self.report.sources_without_id += 1

            # SOUR auf Ereignisebene (MARR, DIV)
            if node.tag in ("MARR", "DIV"):
                family = self.ofb.get_family(family_id)
                if family:
                    event_id = family.marriage if node.tag == "MARR" else None
                    if node.tag == "DIV":
                        for eid in family.events:
                            ev = self.ofb.get_event(eid)
                            if ev and ev.type == EventType.DIVORCE:
                                event_id = eid
                                break
                    if event_id:
                        for child in node.children:
                            if child.tag == "SOUR":
                                if child.value.startswith("@") and child.value.endswith("@"):
                                    citation = self._build_citation(child, "event", event_id)
                                    if citation:
                                        self.ofb.add_citation(citation)
                                        self.report.citations += 1
                                elif child.value:
                                    self.report.non_referential_sources += 1
                                else:
                                    self.report.sources_without_id += 1

    def _build_citation(
        self, node: ParsedNode, target_type: str, target_id: str
    ) -> SourceCitation | None:
        """Baut eine SourceCitation aus einem SOUR-Knoten."""
        if not (node.value.startswith("@") and node.value.endswith("@")):
            return None

        source_id = node.value[1:-1]

        citation = SourceCitation(
            source_id=source_id,
            target_type=target_type,
            target_id=target_id,
        )

        # PAGE
        page_node = self._find_child_by_tag(node.children, "PAGE")
        if page_node:
            citation.page = page_node.value

        # QUAY
        quay_node = self._find_child_by_tag(node.children, "QUAY")
        if quay_node:
            quality = self._parse_int(quay_node.value)
            if quality is not None:
                citation.quality = quality

        # TEXT (mit CONC/CONT) - direkt unter SOUR
        text_node = self._find_child_by_tag(node.children, "TEXT")
        if text_node:
            citation.text = self._build_text_from_node(text_node)

        # TEXT unter DATA (mit CONC/CONT)
        data_node = self._find_child_by_tag(node.children, "DATA")
        if data_node:
            data_text_node = self._find_child_by_tag(data_node.children, "TEXT")
            if data_text_node:
                citation.text = self._build_text_from_node(data_text_node)

        return citation

    def _build_raw_data(self, record: ParsedRecord) -> RawData:
        """Baut RawData aus einem ParsedRecord."""
        return RawData(
            source_format="GEDCOM 5.5.1",
            original_id=record.original_id,
            nodes=[self._node_to_raw_node(n) for n in record.nodes],
        )

    def _build_raw_data_for_node(self, node: ParsedNode) -> RawData:
        """Baut RawData für einen einzelnen Knoten."""
        return RawData(
            source_format="GEDCOM 5.5.1",
            original_id=node.tag,
            nodes=[self._node_to_raw_node(node)],
        )

    def _node_to_raw_node(self, node: ParsedNode) -> RawNode:
        """Konvertiert einen ParsedNode in einen RawNode."""
        return RawNode(
            tag=node.tag,
            value=node.value,
            level=node.level,
            children=[self._node_to_raw_node(c) for c in node.children],
        )
