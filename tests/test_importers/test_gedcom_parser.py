"""
Tests für den GEDCOM-Parser (Phase 1).
"""

import os
import pytest
from importers.gedcom_parser import GedcomParser, ParsedRecord, ParsedNode, RootEntry


# Pfade zu den Testdateien
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
GEDCOM_551 = os.path.join(DATA_DIR, 'Ortsfamilienbuch_Hopfgarten_initial_v551.ged')
GEDCOM_7 = os.path.join(DATA_DIR, 'Ortsfamilienbuch_Hopfgarten_initial_v7.ged')

# Prüfen, ob die 7.0-Datei existiert
HAS_GEDCOM_7 = os.path.exists(GEDCOM_7)


class TestGedcomParserBasics:
    """Grundlegende Tests für den Parser."""

    def test_parse_v551(self):
        """Testet das Parsen der GEDCOM-5.5.1-Datei."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        assert result.source_format == "GEDCOM 5.5.1"
        assert len(result.records) > 0
        assert len(result.errors) == 0

    @pytest.mark.skipif(not HAS_GEDCOM_7, reason="GEDCOM-7.0-Datei nicht vorhanden")
    def test_parse_v7(self):
        """Testet das Parsen der GEDCOM-7.0-Datei."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_7)
        
        assert result.source_format == "GEDCOM 7.0"
        assert len(result.records) > 0
        assert len(result.errors) == 0

    def test_header_preserved(self):
        """Testet, dass der Header erhalten bleibt."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        assert result.header is not None
        assert result.header.tag == "HEAD"
        assert len(result.header.children) > 0

    def test_trailer_preserved(self):
        """Testet, dass der Trailer erhalten bleibt."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        assert result.trailer is not None
        assert result.trailer.tag == "TRLR"

    @pytest.mark.skipif(not HAS_GEDCOM_7, reason="GEDCOM-7.0-Datei nicht vorhanden")
    def test_header_v7_preserved(self):
        """Testet, dass der Header in der 7.0-Datei erhalten bleibt."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_7)
        
        assert result.header is not None
        assert result.header.tag == "HEAD"
        assert len(result.header.children) > 0

    def test_header_contains_version(self):
        """Testet, dass die GEDCOM-Version im Header enthalten ist."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        header = result.header
        assert header is not None
        
        # Suche nach GEDC/VERS im Header
        found_gedc = False
        found_vers = False
        for node in header.children:
            if node.tag == 'GEDC':
                found_gedc = True
                for child in node.children:
                    if child.tag == 'VERS':
                        found_vers = True
                        assert child.value.strip() == '5.5.1'
        
        assert found_gedc
        assert found_vers

    def test_root_order_preserved(self):
        """Testet, dass die globale Reihenfolge der Level-0-Elemente erhalten bleibt."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        assert len(result.root_order) > 0
        
        # Erstes Element sollte HEAD sein
        assert result.root_order[0].type == "header"
        
        # Letztes Element sollte TRLR sein
        assert result.root_order[-1].type == "trailer"
        
        # Records sollten in der richtigen Reihenfolge sein
        record_entries = [e for e in result.root_order if e.type == "record"]
        assert len(record_entries) == len(result.records)
        assert record_entries[0].id == "I1"


class TestGedcomParserFormatDetection:
    """Tests für die Formaterkennung."""

    def test_format_detection_v551(self):
        """Testet die Erkennung des 5.5.1-Formats."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        assert result.source_format == "GEDCOM 5.5.1"

    @pytest.mark.skipif(not HAS_GEDCOM_7, reason="GEDCOM-7.0-Datei nicht vorhanden")
    def test_format_detection_v7(self):
        """Testet die Erkennung des 7.0-Formats."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_7)
        assert result.source_format == "GEDCOM 7.0"

    def test_format_unknown_when_no_gedc(self):
        """Testet, dass fehlende GEDC-Struktur als UNKNOWN erkannt wird."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("1 SOUR AHN\n")
            f.write("2 VERS 5.01\n")  # Ahnenblatt-Version, nicht GEDCOM!
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            assert result.source_format == "UNKNOWN"
            assert len(result.warnings) > 0
        finally:
            os.unlink(temp_path)

    def test_format_unknown_version(self):
        """Testet, dass unbekannte Versionen als UNKNOWN erkannt werden."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("1 GEDC\n")
            f.write("2 VERS 99.9\n")  # Unbekannte Version
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            assert result.source_format == "UNKNOWN"
            assert any("Unbekannte GEDCOM-Version" in w for w in result.warnings)
        finally:
            os.unlink(temp_path)

    def test_missing_file_raises(self):
        """Testet, dass fehlende Dateien eine Ausnahme werfen."""
        parser = GedcomParser()
        with pytest.raises(FileNotFoundError):
            parser.parse_file("data/nicht_vorhanden.ged")


class TestGedcomParserStructure:
    """Tests für die Struktur des Rohdatenbaums."""

    def test_record_has_id_and_type(self):
        """Testet, dass jeder Record eine ID und einen Typ hat."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        for record in result.records.values():
            assert record.id  # Nicht leer
            assert record.original_id.startswith('@')
            assert record.original_id.endswith('@')
            assert record.type  # Nicht leer

    def test_original_id_is_preserved(self):
        """Testet, dass die Original-ID aus der Datei erhalten bleibt."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        # Erster Record sollte @I1@ als Original-ID haben
        first_id = result.order[0]
        record = result.records[first_id]
        assert record.original_id == f"@{first_id}@"

    def test_nodes_have_tag_and_level(self):
        """Testet, dass alle Knoten Tag und Level haben."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        for record in result.records.values():
            self._check_nodes(record.nodes)

    def _check_nodes(self, nodes):
        """Rekursiv alle Knoten prüfen."""
        for node in nodes:
            assert node.tag  # Nicht leer
            assert node.level >= 1  # Level 1 oder höher (Level 0 sind Records)
            self._check_nodes(node.children)

    def test_node_hierarchy(self):
        """Testet, dass die Hierarchie korrekt ist."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        # Alle Records mit Kindern prüfen
        checked = 0
        for record in result.records.values():
            if record.nodes:
                self._check_hierarchy(record.nodes)
                checked += 1
        
        assert checked > 0

    def _check_hierarchy(self, nodes):
        """Rekursiv prüfen, dass Kind-Level größer ist."""
        for node in nodes:
            for child in node.children:
                assert child.level > node.level
                self._check_hierarchy(child.children)

    def test_order_preserved(self):
        """Testet, dass die Reihenfolge der Records erhalten bleibt."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        # Reihenfolge sollte die ersten IDs enthalten
        assert result.order  # Nicht leer
        # Erste ID sollte I1 sein (erste Person in der Datei)
        assert result.order[0] == "I1"


class TestGedcomParserEdgeCases:
    """Tests für Randfälle."""

    def test_empty_values_not_skipped(self):
        """Testet, dass leere Werte nicht übersprungen werden."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        # Es sollte Knoten mit leerem Wert geben (z.B. SOUR ohne ID)
        empty_values = 0
        for record in result.records.values():
            empty_values += self._count_empty_values(record.nodes)
        
        # Es sollte mindestens einen leeren Wert geben (leere SOUR-Referenzen)
        assert empty_values > 0

    def _count_empty_values(self, nodes):
        """Rekursiv Knoten mit leerem Wert zählen."""
        count = 0
        for node in nodes:
            if node.value == '':
                count += 1
            count += self._count_empty_values(node.children)
        return count

    def test_invalid_line_reported_once(self):
        """Testet, dass ungültige Zeilen nur einmal gemeldet werden."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("1 SOUR AHN\n")
            f.write("INVALID LINE\n")  # Ungültige Zeile
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            # Fehler sollte genau einmal gemeldet werden
            assert len(result.errors) == 1
            assert "Zeile 3" in result.errors[0]
        finally:
            os.unlink(temp_path)

    def test_duplicate_ids_detected(self):
        """Testet, dass doppelte Record-IDs erkannt werden."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Erste /Person/\n")
            f.write("0 @I1@ INDI\n")  # Doppelte ID!
            f.write("1 NAME Zweite /Person/\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            # Fehler sollte gemeldet werden
            assert len(result.errors) > 0
            assert any("doppelt" in error.lower() for error in result.errors)
            
            # Der erste Datensatz sollte erhalten bleiben
            assert "I1" in result.records
            assert len(result.records["I1"].nodes) == 1
            assert result.records["I1"].nodes[0].value == "Erste /Person/"
            
            # Der zweite NAME darf NICHT im ersten Record landen!
            assert "Zweite /Person/" not in [n.value for n in result.records["I1"].nodes]
        finally:
            os.unlink(temp_path)

    def test_missing_tag_reported(self):
        """Testet, dass fehlende Tags als Fehler gemeldet werden."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("1\n")  # Fehlender Tag
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            # Fehler sollte gemeldet werden
            assert len(result.errors) > 0
            assert any("Tag" in error for error in result.errors)
        finally:
            os.unlink(temp_path)

    def test_level_jump_detected(self):
        """Testet, dass Level-Sprünge erkannt werden."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("3 DATE 1650\n")  # Level-Sprung von 1 auf 3!
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            # Warnung sollte gemeldet werden
            assert len(result.warnings) > 0
            assert any("Level-Sprung" in warning for warning in result.warnings)
        finally:
            os.unlink(temp_path)

    def test_level_sequence_1_3_1_2(self):
        """Testet, dass die Sequenz 1 → 3 → 1 → 2 korrekt verarbeitet wird."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("3 DATE 1650\n")  # Sprung 1→3
            f.write("1 SEX M\n")      # Zurück auf 1
            f.write("2 DATE 1600\n")  # Normal auf 2
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            # Warnung sollte gemeldet werden (für den Sprung 1→3)
            assert any("Level-Sprung" in warning for warning in result.warnings)
            
            # Der Record sollte korrekt aufgebaut sein
            assert "I1" in result.records
            record = result.records["I1"]
            assert len(record.nodes) == 2  # NAME und SEX
            
            # NAME-Knoten finden
            name_node = None
            sex_node = None
            for node in record.nodes:
                if node.tag == 'NAME':
                    name_node = node
                elif node.tag == 'SEX':
                    sex_node = node
            
            assert name_node is not None
            assert name_node.value == "Test /Person/"
            
            # DATE (Level 3) wird als Kind von NAME eingehängt (bestmögliche Struktur)
            assert len(name_node.children) == 1
            assert name_node.children[0].tag == "DATE"
            assert name_node.children[0].value == "1650"
            
            # SEX (Level 1) ist ein Top-Level-Knoten
            assert sex_node is not None
            assert sex_node.value == "M"
            
            # SEX hat ein Kind DATE (Level 2)
            assert len(sex_node.children) == 1
            assert sex_node.children[0].tag == "DATE"
            assert sex_node.children[0].value == "1600"
        finally:
            os.unlink(temp_path)

    def test_top_level_node_without_id(self):
        """Testet, dass Level-0-Knoten ohne ID erhalten bleiben."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("1 SOUR AHN\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("0 UNKNOWN_TAG\n")  # Level-0 ohne ID
            f.write("1 VALUE 123\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            # Top-Level-Knoten sollte erhalten bleiben
            assert len(result.top_level_nodes) == 1
            assert result.top_level_nodes[0].tag == "UNKNOWN_TAG"
            assert len(result.top_level_nodes[0].children) == 1
            assert result.top_level_nodes[0].children[0].value == "123"
            
            # Root-Order sollte die Reihenfolge enthalten
            assert len(result.root_order) == 4  # HEAD, I1, UNKNOWN_TAG, TRLR
            assert result.root_order[0].type == "header"
            assert result.root_order[1].type == "record"
            assert result.root_order[1].id == "I1"
            assert result.root_order[2].type == "other"
            
            # node kann bei "other" nicht None sein
            other_node = result.root_order[2].node
            assert other_node is not None
            assert other_node.tag == "UNKNOWN_TAG"
            
            assert result.root_order[3].type == "trailer"
        finally:
            os.unlink(temp_path)

    def test_sibling_order_preserved(self):
        """Testet, dass die Reihenfolge von Geschwisterknoten erhalten bleibt."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Erster /Name/\n")
            f.write("1 SEX M\n")
            f.write("1 BIRT\n")
            f.write("2 DATE 1600\n")
            f.write("1 NOTE Eine Notiz\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            record = result.records["I1"]
            
            # Reihenfolge der Top-Level-Knoten prüfen
            assert len(record.nodes) == 4
            assert record.nodes[0].tag == "NAME"
            assert record.nodes[0].value == "Erster /Name/"
            assert record.nodes[1].tag == "SEX"
            assert record.nodes[1].value == "M"
            assert record.nodes[2].tag == "BIRT"
            assert len(record.nodes[2].children) == 1
            assert record.nodes[2].children[0].tag == "DATE"
            assert record.nodes[2].children[0].value == "1600"
            assert record.nodes[3].tag == "NOTE"
            assert record.nodes[3].value == "Eine Notiz"
        finally:
            os.unlink(temp_path)

    def test_synthetic_unknown_tags(self):
        """Testet, dass unbekannte Tags mit Werten und Hierarchie erhalten bleiben."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("1 _CUSTOM_TAG Custom Value\n")
            f.write("2 _SUBTAG Sub Value\n")
            f.write("1 _ASSO @I2@\n")
            f.write("2 RELA Godparent\n")
            f.write("1 _GODP Freitext-Pate\n")
            f.write("0 @I2@ INDI\n")
            f.write("1 NAME Zweite /Person/\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            record = result.records["I1"]
            
            # Alle Top-Level-Knoten finden
            custom_tag = None
            asso_node = None
            godp_node = None
            
            for node in record.nodes:
                if node.tag == '_CUSTOM_TAG':
                    custom_tag = node
                elif node.tag == '_ASSO':
                    asso_node = node
                elif node.tag == '_GODP':
                    godp_node = node
            
            # _CUSTOM_TAG prüfen
            assert custom_tag is not None
            assert custom_tag.value == "Custom Value"
            assert len(custom_tag.children) == 1
            assert custom_tag.children[0].tag == "_SUBTAG"
            assert custom_tag.children[0].value == "Sub Value"
            
            # _ASSO prüfen
            assert asso_node is not None
            assert asso_node.value == "@I2@"
            assert len(asso_node.children) == 1
            assert asso_node.children[0].tag == "RELA"
            assert asso_node.children[0].value == "Godparent"
            
            # _GODP prüfen
            assert godp_node is not None
            assert godp_node.value == "Freitext-Pate"
            assert len(godp_node.children) == 0
        finally:
            os.unlink(temp_path)

    def test_conc_cont_preserved(self):
        """Testet, dass CONC/CONT-Knoten mit Werten und Reihenfolge erhalten bleiben."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ged', delete=False) as f:
            f.write("0 HEAD\n")
            f.write("0 @I1@ INDI\n")
            f.write("1 NAME Test /Person/\n")
            f.write("1 NOTE Erster Teil\n")
            f.write("2 CONC zweiter Teil\n")
            f.write("2 CONT dritte Zeile\n")
            f.write("0 TRLR\n")
            temp_path = f.name
        
        try:
            parser = GedcomParser()
            result = parser.parse_file(temp_path)
            
            record = result.records["I1"]
            
            # NOTE-Knoten finden
            note_node = None
            for node in record.nodes:
                if node.tag == 'NOTE':
                    note_node = node
                    break
            
            assert note_node is not None
            assert note_node.value == "Erster Teil"
            assert len(note_node.children) == 2
            
            # CONC-Knoten
            assert note_node.children[0].tag == "CONC"
            assert note_node.children[0].value == "zweiter Teil"
            assert note_node.children[0].is_continuation is True
            
            # CONT-Knoten
            assert note_node.children[1].tag == "CONT"
            assert note_node.children[1].value == "dritte Zeile"
            assert note_node.children[1].is_continuation is True
        finally:
            os.unlink(temp_path)


class TestGedcomParserStatistics:
    """Tests für die Statistik-Funktionen."""

    def test_get_statistics(self):
        """Testet die Statistik-Funktion."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        stats = parser.get_statistics()
        
        # Grundlegende Typen sollten vorhanden sein
        assert 'INDI' in stats
        assert 'FAM' in stats
        assert '_LOC' in stats
        assert 'SOUR' in stats
        
        # Anzahl sollte > 0 sein
        assert stats['INDI'] > 0
        assert stats['FAM'] > 0
        assert stats['_LOC'] > 0
        assert stats['SOUR'] > 0

    def test_get_record_count(self):
        """Testet die Zählung nach Record-Typ."""
        parser = GedcomParser()
        result = parser.parse_file(GEDCOM_551)
        
        assert parser.get_record_count('INDI') > 0
        assert parser.get_record_count('FAM') > 0
        assert parser.get_record_count('_LOC') > 0
        assert parser.get_record_count('SOUR') > 0
        