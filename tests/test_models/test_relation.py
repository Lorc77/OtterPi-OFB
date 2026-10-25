"""Tests für das Beziehungs-Modell."""

import pytest
from models import Relation, RelationType, OFBData, Person


class TestRelationCreation:
    """Tests für die Erstellung von Beziehungen."""

    def test_relation_creation(self):
        """Testet die Erstellung einer Patenbeziehung."""
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I7",
            related_person_id="I17",
            event_id="EV12",
            role_original="Godparent",
            is_structured=True,
        )
        assert relation.id == "REL1"
        assert relation.type == RelationType.GODPARENT
        assert relation.person_id == "I7"
        assert relation.related_person_id == "I17"
        assert relation.event_id == "EV12"
        assert relation.is_structured is True

    def test_relation_freetext(self):
        """Testet eine Freitext-Beziehung (nicht strukturiert)."""
        relation = Relation(
            id="REL2",
            type=RelationType.GODPARENT,
            person_id="I167",
            related_person_id=None,
            note="Elisabet LUSCH (Tochter des Val[en]tin)",
            is_structured=False,
        )
        assert relation.is_structured is False
        assert "LUSCH" in relation.note
        assert relation.related_person_id is None


class TestRelationDirections:
    """Tests für die Richtung der Beziehungstypen."""

    def test_godparent_direction(self):
        """Testet die Richtung: person_id = Kind, related_person_id = Pate."""
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I7",       # Das Kind
            related_person_id="I17",  # Der Pate
        )
        assert relation.type == RelationType.GODPARENT
        assert relation.person_id == "I7"
        assert relation.related_person_id == "I17"

    def test_parent_direction(self):
        """Testet die Richtung: person_id = Kind, related_person_id = Elternteil."""
        relation = Relation(
            id="REL2",
            type=RelationType.PARENT,
            person_id="I3",       # Das Kind
            related_person_id="I1",  # Der Elternteil
        )
        assert relation.type == RelationType.PARENT
        assert relation.person_id == "I3"
        assert relation.related_person_id == "I1"

    def test_child_direction(self):
        """Testet die Richtung: person_id = Elternteil, related_person_id = Kind."""
        relation = Relation(
            id="REL3",
            type=RelationType.CHILD,
            person_id="I1",       # Der Elternteil
            related_person_id="I3",  # Das Kind
        )
        assert relation.type == RelationType.CHILD
        assert relation.person_id == "I1"
        assert relation.related_person_id == "I3"

    def test_spouse_direction(self):
        """Testet die Richtung: person_id = Person A, related_person_id = Person B."""
        relation = Relation(
            id="REL4",
            type=RelationType.SPOUSE,
            person_id="I1",       # Person A
            related_person_id="I2",  # Person B
        )
        assert relation.type == RelationType.SPOUSE
        assert relation.person_id == "I1"
        assert relation.related_person_id == "I2"


class TestRelationRawData:
    """Tests für das raw-Feld von Beziehungen."""

    def test_relation_raw_default_none(self):
        """Testet, dass raw standardmäßig None ist."""
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id="I2",
        )
        assert relation.raw is None

    def test_relation_with_raw(self):
        """Testet eine Beziehung mit Rohdaten."""
        from models import RawData, RawNode

        raw = RawData(
            source_format="GEDCOM 5.5.1",
            original_id="@I7@",
            nodes=[RawNode(tag="_ASSO", value="@I17@", level=2)],
        )
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I7",
            related_person_id="I17",
            raw=raw,
        )
        assert relation.raw is not None
        assert relation.raw.source_format == "GEDCOM 5.5.1"
        assert len(relation.raw.nodes) == 1


class TestRelationFreetext:
    """Tests für unstrukturierte Freitext-Beziehungen (_GODP ohne _ASSO)."""

    def test_freetext_relation_with_none_related_person(self):
        """Testet: related_person_id=None ist gültig für Freitext."""
        ofb = OFBData()
        
        # Person anlegen
        person = Person(id="I1")
        ofb.add_person(person)

        # Freitext-Beziehung ohne verknüpfte Person
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id=None,  # Keine verknüpfte Person
            note="Elisabet LUSCH (Tochter des Val[en]tin)",
            is_structured=False,
        )
        ofb.add_relation(relation)

        # Validierung: Keine Fehler erwartet
        result = ofb.validate_all()
        assert result.is_valid
        assert len(result.errors) == 0

        # Freitext bleibt erhalten
        assert relation.note == "Elisabet LUSCH (Tochter des Val[en]tin)"
        assert relation.is_structured is False
        assert relation.related_person_id is None

    def test_invalid_related_person_id(self):
        """Testet: Nicht existierende Personen-ID erzeugt Validierungsfehler."""
        ofb = OFBData()
        
        # Person anlegen
        person = Person(id="I1")
        ofb.add_person(person)

        # Beziehung mit ungültiger Zielperson
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id="I999",  # Existiert nicht
        )
        ofb.add_relation(relation)

        # Validierung: Fehler erwartet
        result = ofb.validate_all()
        assert not result.is_valid
        assert any("I999" in error for error in result.errors)

    def test_structured_relation_requires_valid_related_person(self):
        """Testet: Strukturierte Beziehung braucht eine gültige related_person_id."""
        ofb = OFBData()
        
        # Personen anlegen
        person1 = Person(id="I1")
        person2 = Person(id="I2")
        ofb.add_person(person1)
        ofb.add_person(person2)

        # Strukturierte Beziehung mit gültiger Person
        relation = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id="I2",  # Existiert
            is_structured=True,
        )
        ofb.add_relation(relation)

        result = ofb.validate_all()
        assert result.is_valid
        assert len(result.errors) == 0

    def test_mixed_structured_and_freetext_relations(self):
        """Testet: Strukturierte und Freitext-Beziehungen koexistieren können."""
        ofb = OFBData()
        
        # Personen anlegen
        person1 = Person(id="I1")
        person2 = Person(id="I2")
        ofb.add_person(person1)
        ofb.add_person(person2)

        # Strukturierte Patenbeziehung
        rel_structured = Relation(
            id="REL1",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id="I2",
            is_structured=True,
        )
        ofb.add_relation(rel_structured)

        # Freitext-Patenbeziehung
        rel_freetext = Relation(
            id="REL2",
            type=RelationType.GODPARENT,
            person_id="I1",
            related_person_id=None,
            note="Hans SAUL jun.",
            is_structured=False,
        )
        ofb.add_relation(rel_freetext)

        # Validierung: Keine Fehler erwartet
        result = ofb.validate_all()
        assert result.is_valid
        assert len(result.errors) == 0

        # Beide Beziehungen existieren
        assert len(ofb.relations) == 2
        assert ofb.relations[0].is_structured is True
        assert ofb.relations[1].is_structured is False
        