"""Tests für das Familien-Modell."""

import pytest
from models import Family, FamilyPartner, FamilyType


class TestFamilyCreation:
    """Tests für die Erstellung von Familien."""

    def test_family_creation(self):
        """Testet die Erstellung einer Familie."""
        family = Family(
            id="F1",
            partners=[
                FamilyPartner(person_id="I1", role="HUSB"),
                FamilyPartner(person_id="I2", role="WIFE"),
            ],
            children=["I3", "I4"],
        )
        assert family.id == "F1"
        assert len(family.partners) == 2
        assert len(family.children) == 2
        assert family.partners[0].person_id == "I1"
        assert family.partners[0].role == "HUSB"
        assert family.partners[1].person_id == "I2"
        assert family.partners[1].role == "WIFE"

    def test_family_without_partners(self):
        """Testet eine Familie ohne Partner (unvollständige Angaben)."""
        family = Family(id="F2", children=["I5"])
        assert len(family.partners) == 0
        assert len(family.children) == 1

    def test_family_without_children(self):
        """Testet eine Familie ohne Kinder."""
        family = Family(id="F3")
        assert len(family.partners) == 0
        assert len(family.children) == 0


class TestFamilyType:
    """Tests für den Familien-Typ."""

    def test_family_type_default(self):
        """Testet den Standard-Familientyp."""
        family = Family(id="F1")
        assert family.type == FamilyType.UNKNOWN

    def test_family_type_marriage(self):
        """Testet den Familien-Typ MARRIAGE."""
        family = Family(id="F1", type=FamilyType.MARRIAGE)
        assert family.type == FamilyType.MARRIAGE


class TestFamilyEvents:
    """Tests für die Ereignis-Zuordnung von Familien."""

    def test_family_marriage_default_none(self):
        """Testet, dass marriage standardmäßig None ist."""
        family = Family(id="F1")
        assert family.marriage is None

    def test_family_marriage_with_id(self):
        """Testet die Zuordnung eines Heiratsereignisses."""
        family = Family(id="F1", marriage="EV10")
        assert family.marriage == "EV10"

    def test_family_events_default_empty(self):
        """Testet, dass die Ereignisliste standardmäßig leer ist."""
        family = Family(id="F1")
        assert family.events == []

    def test_family_events_with_ids(self):
        """Testet die Zuordnung von Ereignis-IDs."""
        family = Family(id="F1")
        family.events = ["EV11", "EV12"]
        assert len(family.events) == 2
        