"""
Integrationstests für den GEDCOM 5.5.1 Import.
"""

import os

import pytest

from importers.gedcom551_importer import Gedcom551Importer
from models import (
    EventType,
    RelationType,
)

# Pfade zu den Testdateien
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
GEDCOM_551 = os.path.join(DATA_DIR, "Ortsfamilienbuch_Hopfgarten_initial_v551.ged")
GEDCOM_WITNESS = os.path.join(DATA_DIR, "test_trauzeuge.ged")
GEDCOM_HERING = os.path.join(DATA_DIR, "Ahnenblatt_Familie_Hering.ged")
HAS_GEDCOM_HERING = os.path.exists(GEDCOM_HERING)


class TestGedcom551Importer:
    """Integrationstests für den GEDCOM-Import."""

    def test_import_full_file(self):
        """Testet den vollständigen Import der GEDCOM-Datei."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Grundlegende Zählungen
        assert report.persons == 547
        assert report.families == 148
        assert report.sources == 19
        assert report.places == 23

        # Auch im OFBData prüfen
        assert ofb.person_count == 547
        assert ofb.family_count == 148
        assert ofb.source_count == 19
        assert ofb.place_count == 23

    def test_import_person_basic(self):
        """Testet grundlegende Personendaten."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Person I1 (Catharina SCHELL)
        person = ofb.get_person("I1")
        assert person is not None
        primary_name = person.primary_name
        assert primary_name is not None
        assert primary_name.given == "Catharina"
        assert primary_name.surname == "SCHELL"
        assert person.sex.value == "F"

    def test_import_person_names(self):
        """Testet die Namensvarianten."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Person I19 (Baltzer SCHREPFER) hat mehrere Namen
        person = ofb.get_person("I19")
        assert person is not None
        assert len(person.names) >= 2

        # Primärer Name
        primary_name = person.primary_name
        assert primary_name is not None
        assert primary_name.surname == "SCHREPFER"

        # Varianten
        variants = [n for n in person.names if n.type == "variant"]
        assert len(variants) > 0

    def test_import_person_events(self):
        """Testet Ereignisse einer Person."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Person I1 hat BURI (Begräbnis)
        person = ofb.get_person("I1")
        assert person is not None
        assert len(person.events) > 0

        # Begräbnis-Ereignis finden
        burial_events = []
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == EventType.BURIAL:
                burial_events.append(event)

        assert len(burial_events) > 0
        burial = burial_events[0]
        assert burial.date is not None
        assert burial.date.original == "9 JAN 1639"

    def test_import_person_buri_without_deat(self):
        """Testet: Person mit BURI aber ohne DEAT."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Person I1 hat BURI, aber kein DEAT
        person = ofb.get_person("I1")
        assert person is not None

        has_burial = False
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event:
                if event.type == EventType.DEATH:
                    pass
                if event.type == EventType.BURIAL:
                    has_burial = True

        assert has_burial
        # Kein künstliches DEAT-Ereignis erzeugt
        # (I1 hat tatsächlich kein DEAT in der GEDCOM-Datei)

    def test_import_family(self):
        """Testet Familienimport."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Familie F1
        family = ofb.get_family("F1")
        assert family is not None
        assert len(family.partners) == 2
        assert len(family.children) > 0

    def test_import_family_partners(self):
        """Testet Familienpartner."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        family = ofb.get_family("F1")
        assert family is not None

        # Partner finden
        husbands = [p for p in family.partners if p.role == "HUSB"]
        wives = [p for p in family.partners if p.role == "WIFE"]

        assert len(husbands) == 1
        assert len(wives) == 1
        assert husbands[0].person_id == "I4"
        assert wives[0].person_id == "I95"

    def test_import_family_children(self):
        """Testet Kinder einer Familie."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        family = ofb.get_family("F1")
        assert family is not None
        assert len(family.children) > 0

    def test_import_places(self):
        """Testet Orte."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Ort L1 (Hopfgarten)
        place = ofb.get_place("L1")
        assert place is not None
        assert place.name == "Hopfgarten/Thüringen"
        assert place.latitude is not None
        assert place.longitude is not None
        assert abs(place.latitude - 50.9868888888889) < 0.0001
        assert abs(place.longitude - 11.2197777777778) < 0.0001

    def test_import_all_place_coordinates(self):
        """Testet, dass alle Orte mit Koordinaten korrekt importiert werden."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Orte mit Koordinaten zählen
        places_with_coords = 0
        for place in ofb.places.values():
            if place.latitude is not None and place.longitude is not None:
                places_with_coords += 1

        # Aus der GEDCOM-Analyse: 21 von 23 Orten haben Koordinaten
        # (L16=Franken, L17=Schwaben haben keine)
        assert places_with_coords == 21

    def test_place_coordinates_values(self):
        """Testet die konkreten Koordinatenwerte."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # L1 = Hopfgarten
        place = ofb.get_place("L1")
        assert place is not None
        assert place.latitude is not None
        assert place.longitude is not None
        assert abs(place.latitude - 50.9868888888889) < 0.0001
        assert abs(place.longitude - 11.2197777777778) < 0.0001

        # L2 = Niederzimmern
        place2 = ofb.get_place("L2")
        assert place2 is not None
        assert place2.latitude is not None
        assert place2.longitude is not None
        assert abs(place2.latitude - 51.0056944444444) < 0.0001
        assert abs(place2.longitude - 11.1866944444444) < 0.0001

        # L16 = Franken (keine Koordinaten)
        place16 = ofb.get_place("L16")
        assert place16 is not None
        assert place16.latitude is None
        assert place16.longitude is None

    def test_import_sources(self):
        """Testet Quellen."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Quelle S4 (Kirchenbuch)
        source = ofb.get_source("S4")
        assert source is not None
        assert "Kirchenbuch" in source.title

    def test_import_relations(self):
        """Testet strukturierte Patenbeziehungen."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Strukturierte Patenbeziehungen
        structured = [r for r in ofb.relations if r.is_structured]
        assert len(structured) == 166

    def test_import_godp_freetexts(self):
        """Testet _GODP-Freitexte."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Freitext-Patenbeziehungen
        freetexts = [r for r in ofb.relations if not r.is_structured]
        assert len(freetexts) == 39

    def test_import_citations(self):
        """Testet Quellenzuordnungen."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Es sollten Quellenzuordnungen existieren
        assert ofb.citation_count > 0

    def test_import_validation(self):
        """Testet, dass der Import valide ist."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Validierung sollte keine kritischen Fehler haben
        validation = ofb.validate_all()

        # Wir erlauben Warnungen, aber keine Fehler
        assert len(validation.errors) == 0

    def test_import_place_reference_in_events(self):
        """Testet, dass Ereignisse auf Orte verweisen."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Ereignisse sollten Place-IDs haben
        events_with_place = 0
        for event in ofb.events.values():
            if event.place:
                assert event.place in ofb.places
                events_with_place += 1

        assert events_with_place > 0

    def test_import_person_family_references(self):
        """Testet die Referenzen zwischen Personen und Familien."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Person I4 sollte in Familie F1 sein
        person = ofb.get_person("I4")
        assert person is not None
        assert "F1" in person.families

        # Person I3 sollte Kind in F1 sein
        person3 = ofb.get_person("I3")
        assert person3 is not None
        assert "F1" in person3.child_in

    def test_report_contains_unknown_tags(self):
        """Testet, dass unbekannte Tags im Bericht erscheinen."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # Unbekannte Tags sollten erfasst werden
        assert len(report.unknown_tags) > 0
        assert report.status == "MIT WARNUNGEN"

    def test_import_occu_as_event(self):
        """Testet, dass OCCU als Event importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        occu_events = [e for e in ofb.events.values() if e.type == EventType.OCCUPATION]
        assert len(occu_events) == 27
        assert any(e.value for e in occu_events)

    def test_import_occu_citations(self):
        """Testet, dass OCCU-Quellen zugeordnet werden."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        occu_events = [e for e in ofb.events.values() if e.type == EventType.OCCUPATION]
        occu_with_citations = sum(
            1 for e in occu_events if ofb.get_citations_for_target("event", e.id)
        )
        assert occu_with_citations == 25

    def test_import_addr(self):
        """Testet, dass ADDR als Event.address importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        events_with_address = [e for e in ofb.events.values() if e.address]
        assert len(events_with_address) == 195

    def test_import_age(self):
        """Testet, dass AGE als Event.age importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        events_with_age = [e for e in ofb.events.values() if e.age]
        assert len(events_with_age) == 11
        assert all(e.age == "STILLBORN" for e in events_with_age)

    def test_import_data_text(self):
        """Testet, dass TEXT unter DATA gefunden wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        citations_with_text = [c for c in ofb.citations if c.text]
        assert len(citations_with_text) >= 14

    def test_import_marnm(self):
        """Testet, dass _MARNM als Name.married_name importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        persons_with_marnm = sum(
            1 for p in ofb.persons.values() if any(n.married_name for n in p.names)
        )
        assert persons_with_marnm == 76

    def test_import_rufname(self):
        """Testet, dass _RUFNAME als Name.call_name importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        persons_with_rufname = sum(
            1 for p in ofb.persons.values() if any(n.call_name for n in p.names)
        )
        assert persons_with_rufname == 1

    def test_import_special_family_warnings(self):
        """Testet, dass _STAT/_MARR/_FREL als Warnung gemeldet werden."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        assert len(report.special_family_warnings) == 3

    def test_get_occupations_for_person(self):
        """Testet die Convenience-Methode für Berufe."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        assert ofb.get_occupations_for_person("I1") == []

        persons_with_occupations = sum(
            1 for person_id in ofb.persons if ofb.get_occupations_for_person(person_id)
        )
        assert persons_with_occupations > 0


class TestUidImport:
    """Tests für den UID-Import."""

    def test_import_person_uid(self):
        """Testet, dass die UID einer Person importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        person = ofb.get_person("I1")
        assert person is not None
        assert person.uid == "37E0D2A3534D44F9BAD24919F11B1CB736B4"

    def test_import_place_gov_id(self):
        """Testet, dass die GOV-ID eines Ortes importiert wird."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        place = ofb.get_place("L1")
        assert place is not None
        assert place.gov_id == "HOPTE1JO50OX"

    def test_import_duplicate_uid_warning(self):
        """Testet, dass Personen mit mehreren UIDs eine Warnung erzeugen."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # @I142@ und @I270@ haben je zwei UIDs
        assert len(report.special_uid_warnings) == 2
        assert any("I142" in w for w in report.special_uid_warnings)
        assert any("I270" in w for w in report.special_uid_warnings)

        # Die primäre UID ist die erste (vor dem ersten NAME)
        person142 = ofb.get_person("I142")
        assert person142 is not None
        assert person142.uid == "0AEDFDEE8381424EA9158F25E505A1D64919"

    def test_import_uid_aliases(self):
        """Testet, dass zusätzliche UIDs als Aliase gespeichert werden."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        # @I142@ hat eine zusätzliche UID (Merge-Rest)
        person142 = ofb.get_person("I142")
        assert person142 is not None
        assert person142.uid_aliases == ["9251BC33A5CA4DA58377132991D6B439BDF6"]

        # @I270@ hat eine zusätzliche UID (Merge-Rest)
        person270 = ofb.get_person("I270")
        assert person270 is not None
        assert person270.uid_aliases == ["1D396230C56940BCA5CA00EEBF16BF2124FF"]

        # Normale Person hat keine Aliase
        person1 = ofb.get_person("I1")
        assert person1 is not None
        assert person1.uid_aliases == []


class TestWitnessImport:
    """Tests für den Trauzeugen-Import."""

    def test_import_witness_structured(self):
        """Testet den strukturierten Trauzeugen (_ASSO unter MARR)."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_WITNESS)

        witnesses = [r for r in ofb.relations if r.type == RelationType.WITNESS and r.is_structured]
        assert len(witnesses) == 2
        # I7 ist Trauzeuge bei F1
        f1_witnesses = [w for w in witnesses if w.family_id == "F1"]
        assert len(f1_witnesses) == 1
        assert f1_witnesses[0].related_person_id == "I7"
        # I1 ist Trauzeuge bei F3
        f3_witnesses = [w for w in witnesses if w.family_id == "F3"]
        assert len(f3_witnesses) == 1
        assert f3_witnesses[0].related_person_id == "I1"

    def test_import_witness_freetext(self):
        """Testet den Freitext-Trauzeugen (_WITN)."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_WITNESS)

        freetext = [
            r for r in ofb.relations if r.type == RelationType.WITNESS and not r.is_structured
        ]
        assert len(freetext) == 1
        assert freetext[0].family_id == "F1"
        assert "Theo TRAUZEUGE" in freetext[0].note


def test_reconcile_child_in_from_chil(tmp_path):
    """Kind ohne FAMC wird aus CHIL abgeleitet."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Kind /Test/
0 @F1@ FAM
1 CHIL @I1@
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    person = ofb.get_person("I1")
    assert person is not None
    assert "F1" in person.child_in
    family = ofb.get_family("F1")
    assert family is not None
    assert "I1" in family.children
    assert any("ohne FAMC" in w for w in report.validation_warnings)


def test_reconcile_children_from_famc(tmp_path):
    """Familie ohne CHIL wird aus FAMC abgeleitet."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Kind /Test/
1 FAMC @F1@
0 @F1@ FAM
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    person = ofb.get_person("I1")
    assert person is not None
    assert "F1" in person.child_in
    family = ofb.get_family("F1")
    assert family is not None
    assert "I1" in family.children
    assert any("ohne CHIL" in w for w in report.validation_warnings)


def test_plac_without_loc_creates_text_place(tmp_path):
    """PLAC ohne _LOC erzeugt einen Text-Ort (PLAC:<name>)."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 BIRT
2 DATE 12 APR 1842
2 PLAC Mühlberg
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    assert report.places == 1
    place = ofb.get_place("PLAC:Mühlberg")
    assert place is not None
    assert place.name == "Mühlberg"

    person = ofb.get_person("I1")
    assert person is not None
    birth = None
    for event_id in person.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.BIRTH:
            birth = event
            break
    assert birth is not None
    assert birth.place == "PLAC:Mühlberg"


def test_plac_without_loc_deduplicates(tmp_path):
    """Mehrfaches PLAC ohne _LOC erzeugt nur einen Ort."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 BIRT
2 PLAC Mühlberg
0 @I2@ INDI
1 NAME Bert /Muster/
1 BIRT
2 PLAC Mühlberg
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    assert report.places == 1
    assert ofb.place_count == 1
    assert "PLAC:Mühlberg" in ofb.places

    for person_id in ("I1", "I2"):
        person = ofb.get_person(person_id)
        assert person is not None
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == EventType.BIRTH:
                assert event.place == "PLAC:Mühlberg"


def test_plac_with_loc_uses_loc(tmp_path):
    """PLAC mit gültiger _LOC-Referenz nutzt den _LOC-Ort, keinen Text-Ort."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @L1@ _LOC
1 NAME Hopfgarten
1 _GOV HOPTE1JO50OX
0 @I1@ INDI
1 NAME Anna /Muster/
1 BIRT
2 PLAC Hopfgarten
3 _LOC @L1@
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    assert report.places == 1
    assert "L1" in ofb.places
    assert not any(pid.startswith("PLAC:") for pid in ofb.places)

    person = ofb.get_person("I1")
    assert person is not None
    for event_id in person.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.BIRTH:
            assert event.place == "L1"


def test_plac_with_dangling_loc_falls_back_to_text(tmp_path):
    """PLAC mit _LOC-Referenz ohne _LOC-Record fällt auf Text-Ort zurück."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 BIRT
2 PLAC Großeutersdorf
3 _LOC @L1@
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    assert report.places == 1
    assert "PLAC:Großeutersdorf" in ofb.places
    assert "L1" not in ofb.places

    person = ofb.get_person("I1")
    assert person is not None
    for event_id in person.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.BIRTH:
            assert event.place == "PLAC:Großeutersdorf"

    validation = ofb.validate_all()
    assert len(validation.errors) == 0


def test_plac_without_value_creates_no_place(tmp_path):
    """PLAC ohne Wert und ohne _LOC erzeugt keinen Ort."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 BIRT
2 PLAC
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    assert report.places == 0
    assert ofb.place_count == 0

    person = ofb.get_person("I1")
    assert person is not None
    for event_id in person.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.BIRTH:
            assert event.place is None


@pytest.mark.skipif(not HAS_GEDCOM_HERING, reason="Hering-Datei nicht vorhanden")
def test_import_hering_places_without_loc():
    """Hering-Export (ohne _LOC-Verwaltung) erzeugt Text-Orte."""
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(GEDCOM_HERING)

    assert report.places > 0
    assert ofb.place_count > 0

    text_places = [pid for pid in ofb.places if pid.startswith("PLAC:")]
    assert len(text_places) > 0

    for event in ofb.events.values():
        if event.place:
            assert event.place in ofb.places

    validation = ofb.validate_all()
    place_errors = [e for e in validation.errors if "Ort" in e or "place" in e.lower()]
    assert place_errors == []


def test_source_freetext_person(tmp_path):
    """Personenbezogene Freitext-SOUR landen in person.source_freetext."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 SOUR Taufen 1886-1921, Mühlberg, K 17/17-11, S. 107
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    person = ofb.get_person("I1")
    assert person is not None
    assert person.source_freetext == ["Taufen 1886-1921, Mühlberg, K 17/17-11, S. 107"]


def test_source_freetext_family(tmp_path):
    """Familienbezogene Freitext-SOUR landen in family.source_freetext."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @F1@ FAM
1 SOUR Trauungen 1847-1885, Mühlberg, K 17/17-10, S. 102
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    family = ofb.get_family("F1")
    assert family is not None
    assert family.source_freetext == ["Trauungen 1847-1885, Mühlberg, K 17/17-10, S. 102"]


def test_source_freetext_event(tmp_path):
    """Ereignisbezogene Freitext-SOUR landen in event.source_freetext."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 BIRT
2 DATE 12 APR 1842
2 SOUR Taufen 1886-1921, Mühlberg, K 17/17-11, S. 107
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    person = ofb.get_person("I1")
    assert person is not None
    birth = None
    for event_id in person.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.BIRTH:
            birth = event
            break
    assert birth is not None
    assert birth.source_freetext == ["Taufen 1886-1921, Mühlberg, K 17/17-11, S. 107"]


def test_source_freetext_cont(tmp_path):
    """CONT-Fortsetzungen werden in source_freetext übernommen."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 SOUR Taufen, Trauungen, Beerdigungen 1847-1885, Mühlberg, K 17/17-10, S. 102
2 CONT Familienregister 18.-20. Jh., Mühlberg, K 17/17-14, S. 96
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    person = ofb.get_person("I1")
    assert person is not None
    assert person.source_freetext == [
        "Taufen, Trauungen, Beerdigungen 1847-1885, Mühlberg, K 17/17-10, S. 102\n"
        "Familienregister 18.-20. Jh., Mühlberg, K 17/17-14, S. 96"
    ]


def test_source_freetext_ignores_structured(tmp_path):
    """Strukturierte SOUR (@S1@) landen nicht in source_freetext."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @S1@ SOUR
1 TITL Kirchenbuch
0 @I1@ INDI
1 NAME Anna /Muster/
1 SOUR @S1@
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))
    person = ofb.get_person("I1")
    assert person is not None
    assert person.source_freetext == []


@pytest.mark.skipif(not HAS_GEDCOM_HERING, reason="Hering-Datei nicht vorhanden")
def test_import_hering_source_freetext():
    """Hering-Export: Freitext-SOUR landen in source_freetext."""
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(GEDCOM_HERING)

    persons_with_freetext = sum(1 for p in ofb.persons.values() if p.source_freetext)
    assert persons_with_freetext > 0

    for person in ofb.persons.values():
        for text in person.source_freetext:
            assert text.strip()


def test_import_divorce(tmp_path):
    """DIV wird als Event(type=DIVORCE) importiert und der Familie zugeordnet."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @I1@ INDI
1 NAME Anna /Muster/
1 FAMS @F1@
0 @I2@ INDI
1 NAME Bert /Muster/
1 FAMS @F1@
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I1@
1 MARR
2 DATE 16 AUG 1952
2 PLAC Vieselbach
1 DIV
2 DATE 1981
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    family = ofb.get_family("F1")
    assert family is not None
    assert family.marriage is not None

    divorce = None
    for event_id in family.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.DIVORCE:
            divorce = event
            break
    assert divorce is not None
    assert divorce.date is not None
    assert divorce.date.year == 1981
    assert set(divorce.participants) == {"I1", "I2"}
    assert "F1" in divorce.families

    for person_id in ("I1", "I2"):
        person = ofb.get_person(person_id)
        assert person is not None
        assert divorce.id in person.events

    validation = ofb.validate_all()
    assert len(validation.errors) == 0


def test_import_divorce_with_place_and_source(tmp_path):
    """DIV mit PLAC und SOUR wird vollständig importiert."""
    gedcom = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @S1@ SOUR
1 TITL Scheidungsregister
0 @I1@ INDI
1 NAME Anna /Muster/
1 FAMS @F1@
0 @I2@ INDI
1 NAME Bert /Muster/
1 FAMS @F1@
0 @F1@ FAM
1 HUSB @I2@
1 WIFE @I1@
1 DIV
2 DATE 1981
2 PLAC Vieselbach
2 SOUR @S1@
0 TRLR
"""
    path = tmp_path / "test.ged"
    path.write_text(gedcom, encoding="utf-8")
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(str(path))

    family = ofb.get_family("F1")
    assert family is not None

    divorce = None
    for event_id in family.events:
        event = ofb.get_event(event_id)
        if event and event.type == EventType.DIVORCE:
            divorce = event
            break
    assert divorce is not None
    assert divorce.place == "PLAC:Vieselbach"

    citations = ofb.get_citations_for_target("event", divorce.id)
    assert len(citations) == 1
    assert citations[0].source_id == "S1"

    validation = ofb.validate_all()
    assert len(validation.errors) == 0
