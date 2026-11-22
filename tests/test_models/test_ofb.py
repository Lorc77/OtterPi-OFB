"""Tests für das Gesamtmodell OFBData."""

import pytest

from models import (
    DateType,
    DateValue,
    Event,
    EventType,
    Family,
    FamilyPartner,
    Name,
    OFBData,
    Person,
    Place,
    Relation,
    RelationType,
    Sex,
    Source,
    SourceCitation,
)


@pytest.fixture
def ofb_with_data():
    """Erstellt ein OFBData-Objekt mit vollständigen, konsistenten Testdaten."""
    ofb = OFBData()

    # --- Personen ---
    person1 = Person(
        id="I1",
        names=[Name(full="Anna /MÜLLER/", given="Anna", surname="MÜLLER")],
        sex=Sex.FEMALE,
    )
    person2 = Person(
        id="I2",
        names=[Name(full="Hans /MÜLLER/", given="Hans", surname="MÜLLER")],
        sex=Sex.MALE,
    )
    person3 = Person(
        id="I3",
        names=[Name(full="Karl /MÜLLER/", given="Karl", surname="MÜLLER")],
        sex=Sex.MALE,
    )

    ofb.add_person(person1)
    ofb.add_person(person2)
    ofb.add_person(person3)

    # --- Ereignisse ---
    birth_anna = Event(id="EV1", type=EventType.BIRTH, participants=["I1"])
    birth_hans = Event(id="EV2", type=EventType.BIRTH, participants=["I2"])
    marriage = Event(id="EV3", type=EventType.MARRIAGE, participants=["I1", "I2"])

    ofb.add_event(birth_anna)
    ofb.add_event(birth_hans)
    ofb.add_event(marriage)

    # --- Personen <-> Ereignisse (bidirektional) ---
    person1.events = ["EV1", "EV3"]
    person2.events = ["EV2", "EV3"]
    # Event.participants sind bereits korrekt gesetzt

    # --- Familie ---
    family = Family(
        id="F1",
        partners=[
            FamilyPartner(person_id="I1", role="WIFE"),
            FamilyPartner(person_id="I2", role="HUSB"),
        ],
        children=["I3"],
        marriage="EV3",
    )
    ofb.add_family(family)

    # --- Familie <-> Ereignis (bidirektional) ---
    # Familie verweist auf EV3 als marriage
    # Ereignis muss auf Familie verweisen
    marriage.families = ["F1"]

    # --- Personen <-> Familien (bidirektional) ---
    person1.families = ["F1"]
    person2.families = ["F1"]
    person3.child_in = ["F1"]
    # Family.partners und Family.children sind bereits korrekt gesetzt

    # --- Orte ---
    place = Place(id="L1", name="Hopfgarten")
    ofb.add_place(place)

    # --- Quellen ---
    source = Source(id="S1", title="Kirchenbuch Hopfgarten")
    ofb.add_source(source)

    return ofb


class TestOFBCounts:
    """Tests für die Zählung der Datensätze."""

    def test_counts(self, ofb_with_data):
        """Testet die Zählung aller Datensatztypen."""
        ofb = ofb_with_data
        assert ofb.person_count == 3
        assert ofb.family_count == 1
        assert ofb.event_count == 3
        assert ofb.source_count == 1
        assert ofb.place_count == 1
        assert ofb.relation_count == 0
        assert ofb.citation_count == 0


class TestOFBGetMethods:
    """Tests für die Zugriffsmethoden."""

    def test_get_person(self, ofb_with_data):
        """Testet den Zugriff auf eine Person."""
        ofb = ofb_with_data
        person = ofb.get_person("I1")
        assert person is not None
        primary_name = person.primary_name
        assert primary_name is not None
        assert primary_name.given == "Anna"

    def test_get_person_not_found(self, ofb_with_data):
        """Testet den Zugriff auf eine nicht existierende Person."""
        ofb = ofb_with_data
        assert ofb.get_person("I999") is None

    def test_get_family(self, ofb_with_data):
        """Testet den Zugriff auf eine Familie."""
        ofb = ofb_with_data
        family = ofb.get_family("F1")
        assert family is not None
        assert len(family.partners) == 2

    def test_get_event(self, ofb_with_data):
        """Testet den Zugriff auf ein Ereignis."""
        ofb = ofb_with_data
        event = ofb.get_event("EV1")
        assert event is not None
        assert event.type == EventType.BIRTH

    def test_get_source(self, ofb_with_data):
        """Testet den Zugriff auf eine Quelle."""
        ofb = ofb_with_data
        source = ofb.get_source("S1")
        assert source is not None
        assert source.title == "Kirchenbuch Hopfgarten"

    def test_get_place(self, ofb_with_data):
        """Testet den Zugriff auf einen Ort."""
        ofb = ofb_with_data
        place = ofb.get_place("L1")
        assert place is not None
        assert place.name == "Hopfgarten"


class TestOFBQueries:
    """Tests für die Komfort-Abfragen."""

    def test_get_events_for_person(self, ofb_with_data):
        """Testet die Ereignisabfrage für eine Person."""
        ofb = ofb_with_data
        events = ofb.get_events_for_person("I1")
        assert len(events) == 2
        assert all(e.id in ["EV1", "EV3"] for e in events)

    def test_get_events_for_unknown_person(self, ofb_with_data):
        """Testet die Ereignisabfrage für eine unbekannte Person."""
        ofb = ofb_with_data
        events = ofb.get_events_for_person("I999")
        assert events == []

    def test_get_families_for_person(self, ofb_with_data):
        """Testet die Familienabfrage für eine Person als Partner."""
        ofb = ofb_with_data
        families = ofb.get_families_for_person("I1")
        assert len(families) == 1
        assert families[0].id == "F1"

    def test_get_families_as_child(self, ofb_with_data):
        """Testet die Familienabfrage für eine Person als Kind."""
        ofb = ofb_with_data
        families = ofb.get_families_as_child("I3")
        assert len(families) == 1
        assert families[0].id == "F1"


class TestOFBDuplicateIDs:
    """Tests für die Duplikatprüfung bei add_*-Methoden."""

    def test_duplicate_person_id(self, ofb_with_data):
        """Testet, dass doppelte Personen-IDs abgewiesen werden."""
        ofb = ofb_with_data
        duplicate = Person(id="I1", names=[Name(full="Nochmal /MÜLLER/")])
        with pytest.raises(ValueError, match="existiert bereits"):
            ofb.add_person(duplicate)

    def test_duplicate_family_id(self, ofb_with_data):
        """Testet, dass doppelte Familien-IDs abgewiesen werden."""
        ofb = ofb_with_data
        duplicate = Family(id="F1")
        with pytest.raises(ValueError, match="existiert bereits"):
            ofb.add_family(duplicate)

    def test_duplicate_event_id(self, ofb_with_data):
        """Testet, dass doppelte Ereignis-IDs abgewiesen werden."""
        ofb = ofb_with_data
        duplicate = Event(id="EV1")
        with pytest.raises(ValueError, match="existiert bereits"):
            ofb.add_event(duplicate)

    def test_duplicate_source_id(self, ofb_with_data):
        """Testet, dass doppelte Quellen-IDs abgewiesen werden."""
        ofb = ofb_with_data
        duplicate = Source(id="S1")
        with pytest.raises(ValueError, match="existiert bereits"):
            ofb.add_source(duplicate)

    def test_duplicate_place_id(self, ofb_with_data):
        """Testet, dass doppelte Orts-IDs abgewiesen werden."""
        ofb = ofb_with_data
        duplicate = Place(id="L1")
        with pytest.raises(ValueError, match="existiert bereits"):
            ofb.add_place(duplicate)

    def test_duplicate_relation_id(self):
        """Testet, dass doppelte Beziehungs-IDs abgewiesen werden."""
        ofb = OFBData()
        relation1 = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id="I2",
        )
        relation2 = Relation(
            id="REL1",  # Gleiche ID
            type=RelationType.PARENT,
            person_id="I3",
            related_person_id="I1",
        )
        ofb.add_relation(relation1)
        with pytest.raises(ValueError, match="existiert bereits"):
            ofb.add_relation(relation2)


class TestOFBCitations:
    """Tests für Quellenzuordnungen."""

    def test_add_valid_citation(self, ofb_with_data):
        """Testet das Hinzufügen einer gültigen Quellenzuordnung."""
        ofb = ofb_with_data
        citation = SourceCitation(
            source_id="S1",
            target_type="event",
            target_id="EV1",
            page="S. 123",
        )
        ofb.add_citation(citation)
        assert ofb.citation_count == 1

    def test_get_citations_for_target(self, ofb_with_data):
        """Testet die Abfrage von Quellenzuordnungen nach Ziel."""
        ofb = ofb_with_data
        ofb.add_citation(SourceCitation(source_id="S1", target_type="event", target_id="EV1"))
        ofb.add_citation(SourceCitation(source_id="S1", target_type="event", target_id="EV2"))

        citations = ofb.get_citations_for_target("event", "EV1")
        assert len(citations) == 1
        assert citations[0].target_id == "EV1"

    def test_get_citations_target_type_specific(self, ofb_with_data):
        """Testet, dass der Zieltyp bei der Abfrage berücksichtigt wird."""
        ofb = ofb_with_data
        ofb.add_citation(SourceCitation(source_id="S1", target_type="event", target_id="EV1"))
        ofb.add_citation(SourceCitation(source_id="S1", target_type="person", target_id="I1"))

        # Nur Ereignis-Zuordnungen
        event_citations = ofb.get_citations_for_target("event", "EV1")
        assert len(event_citations) == 1

        # Nur Personen-Zuordnungen
        person_citations = ofb.get_citations_for_target("person", "I1")
        assert len(person_citations) == 1

    def test_add_citation_invalid_source(self, ofb_with_data):
        """Testet, dass eine ungültige Quelle abgewiesen wird."""
        ofb = ofb_with_data
        citation = SourceCitation(
            source_id="S999",  # Existiert nicht
            target_type="event",
            target_id="EV1",
        )
        with pytest.raises(ValueError, match="existiert nicht"):
            ofb.add_citation(citation)

    def test_add_citation_invalid_target(self, ofb_with_data):
        """Testet, dass ein ungültiges Ziel abgewiesen wird."""
        ofb = ofb_with_data
        citation = SourceCitation(
            source_id="S1",
            target_type="event",
            target_id="EV999",  # Existiert nicht
        )
        with pytest.raises(ValueError, match="existiert nicht"):
            ofb.add_citation(citation)

    def test_add_citation_invalid_target_type(self, ofb_with_data):
        """Testet, dass ein ungültiger Zieltyp abgewiesen wird."""
        ofb = ofb_with_data
        citation = SourceCitation(
            source_id="S1",
            target_type="invalid_type",  # Ungültig
            target_id="EV1",
        )
        with pytest.raises(ValueError, match="Ungültiger Zieltyp"):
            ofb.add_citation(citation)

    def test_multiple_sources_same_event(self, ofb_with_data):
        """Testet: Mehrere Quellen für dasselbe Ereignis sind erlaubt."""
        ofb = ofb_with_data
        ofb.add_source(Source(id="S2", title="Ortsfamilienbuch"))

        ofb.add_citation(
            SourceCitation(source_id="S1", target_type="event", target_id="EV1", page="S. 1")
        )
        ofb.add_citation(
            SourceCitation(source_id="S2", target_type="event", target_id="EV1", page="S. 100")
        )

        citations = ofb.get_citations_for_target("event", "EV1")
        assert len(citations) == 2

    def test_same_source_multiple_events(self, ofb_with_data):
        """Testet: Dieselbe Quelle für mehrere Ereignisse ist erlaubt."""
        ofb = ofb_with_data

        ofb.add_citation(SourceCitation(source_id="S1", target_type="event", target_id="EV1"))
        ofb.add_citation(SourceCitation(source_id="S1", target_type="event", target_id="EV2"))

        assert len(ofb.get_citations_for_target("event", "EV1")) == 1
        assert len(ofb.get_citations_for_target("event", "EV2")) == 1

    def test_source_citation_separation_event_vs_person(self, ofb_with_data):
        """Kritischer Test: Quellen für Ereignis und Person bleiben getrennt."""
        ofb = ofb_with_data

        # Quelle für ein Ereignis
        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV1",
                page="S. 123",
            )
        )

        # Quelle für eine Person
        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="person",
                target_id="I1",
                page="S. 200",
            )
        )

        # Ereignis-Quellen
        event_citations = ofb.get_citations_for_target("event", "EV1")
        assert len(event_citations) == 1
        assert event_citations[0].page == "S. 123"

        # Personen-Quellen
        person_citations = ofb.get_citations_for_target("person", "I1")
        assert len(person_citations) == 1
        assert person_citations[0].page == "S. 200"

        # Keine Vermischung!
        assert len(ofb.get_citations_for_target("event", "EV1")) == 1
        assert len(ofb.get_citations_for_target("person", "I1")) == 1


class TestOFBValidation:
    """Tests für die Validierung."""

    def test_validate_all_valid(self, ofb_with_data):
        """Testet die Gesamtvalidierung mit gültigen Daten."""
        ofb = ofb_with_data
        result = ofb.validate_all()
        assert result.is_valid
        assert len(result.errors) == 0

    def test_validate_all_invalid_person_event_ref(self):
        """Testet: Person verweist auf nicht existierendes Ereignis."""
        ofb = OFBData()
        person = Person(id="I1")
        person.events = ["EV999"]
        ofb.add_person(person)

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("EV999" in error for error in result.errors)

    def test_validate_all_invalid_event_person_ref(self):
        """Testet: Ereignis verweist auf nicht existierende Person."""
        ofb = OFBData()
        event = Event(id="EV1", type=EventType.BIRTH, participants=["I999"])
        ofb.add_event(event)

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("I999" in error for error in result.errors)

    def test_validate_all_inconsistent_person_event(self):
        """Testet: Person.events und Event.participants sind inkonsistent."""
        ofb = OFBData()

        person = Person(id="I1")
        ofb.add_person(person)

        event = Event(id="EV1", type=EventType.BIRTH, participants=["I1"])
        ofb.add_event(event)

        # Person verweist NICHT auf das Ereignis
        # Aber Ereignis verweist auf die Person -> Fehler

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("EV1" in error and "I1" in error for error in result.errors)

    def test_validate_all_inconsistent_family_partner(self):
        """Testet: Person.families und Family.partners sind inkonsistent."""
        ofb = OFBData()

        person = Person(id="I1")
        ofb.add_person(person)

        family = Family(
            id="F1",
            partners=[FamilyPartner(person_id="I1", role="HUSB")],
        )
        ofb.add_family(family)

        # Person verweist NICHT auf die Familie
        # Aber Familie verweist auf die Person -> Fehler

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("F1" in error and "I1" in error for error in result.errors)

    def test_validate_all_inconsistent_family_child(self):
        """Testet: Person.child_in und Family.children sind inkonsistent."""
        ofb = OFBData()

        person = Person(id="I1")
        ofb.add_person(person)

        family = Family(id="F1", children=["I1"])
        ofb.add_family(family)

        # Person verweist NICHT auf die Familie als Kind
        # Aber Familie verweist auf die Person als Kind -> Fehler

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("F1" in error and "I1" in error for error in result.errors)

    def test_validate_all_invalid_event_place(self):
        """Testet: Ereignis verweist auf nicht existierenden Ort."""
        ofb = OFBData()

        event = Event(id="EV1", type=EventType.BIRTH, place="L999")
        ofb.add_event(event)

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("L999" in error for error in result.errors)

    def test_validate_all_duplicate_person_events_warning(self):
        """Testet: Doppelte Ereignis-IDs in Person.events erzeugen Warnung."""
        ofb = OFBData()

        person = Person(id="I1")
        person.events = ["EV1", "EV1"]  # Doppelt
        ofb.add_person(person)

        event = Event(id="EV1", type=EventType.BIRTH, participants=["I1"])
        ofb.add_event(event)

        result = ofb.validate_all()
        assert result.is_valid  # Keine Fehler
        assert len(result.warnings) > 0
        assert any("doppelte" in warning for warning in result.warnings)

    def test_validate_all_duplicate_citation_warning(self, ofb_with_data):
        """Testet: Identische Quellenzuordnungen erzeugen Warnung."""
        ofb = ofb_with_data

        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV1",
                page="S. 123",
            )
        )
        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV1",
                page="S. 123",  # Identisch
            )
        )

        result = ofb.validate_all()
        assert result.is_valid  # Keine Fehler
        assert len(result.warnings) > 0
        assert any("Doppelte Quellenzuordnung" in warning for warning in result.warnings)

    def test_validate_all_different_pages_no_duplicate_warning(self, ofb_with_data):
        """Testet: Gleiche Quelle/Ziel, aber unterschiedliche Seiten -> keine Warnung."""
        ofb = ofb_with_data

        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV1",
                page="S. 123",
            )
        )
        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV1",
                page="S. 456",  # Andere Seite
            )
        )

        result = ofb.validate_all()
        assert result.is_valid
        # Keine Warnung wegen "Doppelte Quellenzuordnung"
        assert not any("Doppelte Quellenzuordnung" in warning for warning in result.warnings)

    def test_validate_all_invalid_relation(self):
        """Testet: Beziehung verweist auf nicht existierende Person."""
        ofb = OFBData()

        person = Person(id="I1")
        ofb.add_person(person)

        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id="I999",  # Existiert nicht
        )
        ofb.add_relation(relation)

        result = ofb.validate_all()
        assert not result.is_valid
        assert any("I999" in error for error in result.errors)


class TestBuriWithoutDeat:
    """Test: Person mit BURI, aber ohne DEAT."""

    def test_buri_without_deat_valid(self):
        """Testet: BURI ohne DEAT ist kein Fehler."""
        ofb = OFBData()

        # Person
        person = Person(id="I1")
        ofb.add_person(person)

        # Nur Begräbnis-Ereignis, kein Todesereignis
        burial = Event(
            id="EV_BURI",
            type=EventType.BURIAL,
            date=DateValue(original="12 APR 1842", type=DateType.EXACT, year=1842),
            participants=["I1"],
        )
        ofb.add_event(burial)

        # Person verweist auf Begräbnis
        person.events = ["EV_BURI"]

        # Quelle für das Begräbnis
        source = Source(id="S1", title="Kirchenbuch Sterbefälle")
        ofb.add_source(source)

        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV_BURI",
                page="S. 45",
            )
        )

        # Validierung: Keine Fehler erwartet
        result = ofb.validate_all()
        assert result.is_valid
        assert len(result.errors) == 0

        # Begräbnis bleibt erhalten
        burial_event = ofb.get_event("EV_BURI")
        assert burial_event is not None
        assert burial_event.type == EventType.BURIAL

        # Kein künstliches DEATH-Ereignis erzeugt
        death_events = [e for e in ofb.events.values() if e.type == EventType.DEATH]
        assert len(death_events) == 0

        # Quelle bleibt dem Begräbnis zugeordnet, nicht der Person
        event_citations = ofb.get_citations_for_target("event", "EV_BURI")
        assert len(event_citations) == 1
        assert event_citations[0].source_id == "S1"

        person_citations = ofb.get_citations_for_target("person", "I1")
        assert len(person_citations) == 0

    def test_deat_with_buri_separate(self):
        """Testet: DEAT und BURI bleiben getrennte Ereignisse."""
        ofb = OFBData()

        # Person
        person = Person(id="I1")
        ofb.add_person(person)

        # Todesereignis mit Datum
        death = Event(
            id="EV_DEAT",
            type=EventType.DEATH,
            date=DateValue(original="10 APR 1842", type=DateType.EXACT, year=1842),
            participants=["I1"],
        )
        ofb.add_event(death)

        # Begräbnisereignis mit Datum
        burial = Event(
            id="EV_BURI",
            type=EventType.BURIAL,
            date=DateValue(original="12 APR 1842", type=DateType.EXACT, year=1842),
            participants=["I1"],
        )
        ofb.add_event(burial)

        # Person verweist auf beide Ereignisse
        person.events = ["EV_DEAT", "EV_BURI"]

        # Quellen
        source_death = Source(id="S1", title="Kirchenbuch Sterbefälle")
        source_burial = Source(id="S2", title="Friedhofsregister")
        ofb.add_source(source_death)
        ofb.add_source(source_burial)

        # Quellen jeweils dem richtigen Ereignis zuordnen
        ofb.add_citation(
            SourceCitation(
                source_id="S1",
                target_type="event",
                target_id="EV_DEAT",
                page="S. 10",
            )
        )
        ofb.add_citation(
            SourceCitation(
                source_id="S2",
                target_type="event",
                target_id="EV_BURI",
                page="S. 22",
            )
        )

        # Validierung
        result = ofb.validate_all()
        assert result.is_valid

        # Beide Ereignisse existieren
        death_event = ofb.get_event("EV_DEAT")
        burial_event = ofb.get_event("EV_BURI")
        assert death_event is not None
        assert burial_event is not None

        # DEAT hat eigenes Datum
        assert death_event.date is not None
        assert death_event.date.original == "10 APR 1842"

        # BURI hat eigenes Datum
        assert burial_event.date is not None
        assert burial_event.date.original == "12 APR 1842"

        # Quellen sind getrennt
        death_citations = ofb.get_citations_for_target("event", "EV_DEAT")
        burial_citations = ofb.get_citations_for_target("event", "EV_BURI")
        assert len(death_citations) == 1
        assert len(burial_citations) == 1
        assert death_citations[0].source_id == "S1"
        assert burial_citations[0].source_id == "S2"


class TestGetOccupationsForPerson:
    """Tests für die Convenience-Methode get_occupations_for_person()."""

    def test_get_occupations_empty(self):
        """Testet, dass eine Person ohne OCCU-Events eine leere Liste liefert."""
        ofb = OFBData()
        person = Person(id="I1")
        ofb.add_person(person)

        assert ofb.get_occupations_for_person("I1") == []

    def test_get_occupations_unknown_person(self):
        """Testet, dass eine unbekannte Person eine leere Liste liefert."""
        ofb = OFBData()
        assert ofb.get_occupations_for_person("I999") == []

    def test_get_occupations_with_events(self):
        """Testet, dass OCCUPATION-Events zurückgegeben werden."""
        ofb = OFBData()
        person = Person(id="I1")
        ofb.add_person(person)

        occu1 = Event(id="EV1", type=EventType.OCCUPATION, value="Pfarrer", participants=["I1"])
        occu2 = Event(
            id="EV2", type=EventType.OCCUPATION, value="Ludimoderator", participants=["I1"]
        )
        birth = Event(id="EV3", type=EventType.BIRTH, participants=["I1"])
        ofb.add_event(occu1)
        ofb.add_event(occu2)
        ofb.add_event(birth)

        person.events = ["EV1", "EV2", "EV3"]

        occupations = ofb.get_occupations_for_person("I1")
        assert len(occupations) == 2
        assert all(e.type == EventType.OCCUPATION for e in occupations)


class TestUidUniqueness:
    """Tests für die UID-Eindeutigkeit."""

    def test_validate_uid_unique(self):
        """Testet, dass eindeutige UIDs gültig sind."""
        ofb = OFBData()
        ofb.add_person(Person(id="I1", uid="AAA"))
        ofb.add_person(Person(id="I2", uid="BBB"))
        result = ofb.validate_all()
        assert result.is_valid

    def test_validate_uid_duplicate(self):
        """Testet, dass doppelte UIDs als Fehler gemeldet werden."""
        ofb = OFBData()
        ofb.add_person(Person(id="I1", uid="AAA"))
        ofb.add_person(Person(id="I2", uid="AAA"))
        result = ofb.validate_all()
        assert not result.is_valid
        assert any("UID" in error for error in result.errors)

    def test_validate_uid_empty_ignored(self):
        """Testet, dass leere UIDs nicht als Duplikat gelten."""
        ofb = OFBData()
        ofb.add_person(Person(id="I1", uid=""))
        ofb.add_person(Person(id="I2", uid=""))
        result = ofb.validate_all()
        assert result.is_valid
