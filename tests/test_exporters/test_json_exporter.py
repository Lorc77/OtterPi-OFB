"""Tests für den JSON-Exporter."""

import json

from exporters import GraphExportConfig, JsonExportConfig, JsonExporter
from filters import FilterResult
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
    Sex,
    Source,
)


def _make_ofb():
    """Erstellt ein kleines OFBData für Tests."""
    ofb = OFBData()
    person = Person(
        id="I1",
        uid="AAAA",
        names=[Name(full="Anna /TEST/", given="Anna", surname="TEST")],
        sex=Sex.FEMALE,
    )
    ofb.add_person(person)
    place = Place(id="L1", name="Teststadt", gov_id="GOV1")
    ofb.add_place(place)
    source = Source(id="S1", title="Kirchenbuch")
    ofb.add_source(source)
    event = Event(
        id="EV1",
        type=EventType.BIRTH,
        date=DateValue(original="1901", type=DateType.EXACT, year=1901),
        place="L1",
        participants=["I1"],
    )
    ofb.add_event(event)
    person.events.append("EV1")
    family = Family(
        id="F1",
        type=FamilyType.MARRIAGE,
        partners=[FamilyPartner(person_id="I1", role="WIFE")],
    )
    ofb.add_family(family)
    person.families.append("F1")
    return ofb


class TestJsonExporterFiles:
    """Tests für die erzeugten Dateien."""

    def test_export_creates_files(self, tmp_path):
        """Testet, dass alle erwarteten Dateien erzeugt werden."""
        ofb = _make_ofb()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        assert (tmp_path / "places.json").exists()
        assert (tmp_path / "sources.json").exists()
        assert (tmp_path / "index.json").exists()
        assert (tmp_path / "graph.json").exists()
        assert (tmp_path / "redirects.json").exists()
        assert (tmp_path / "persons" / "AA" / "AAAA.json").exists()
        assert (tmp_path / "families" / "F1.json").exists()


class TestJsonExporterContent:
    """Tests für die Inhalte der exportierten Dateien."""

    def test_export_excludes_persons(self, tmp_path):
        """Testet, dass ausgeschlossene Personen nicht exportiert werden."""
        ofb = _make_ofb()
        filter_result = FilterResult()
        filter_result.excluded_persons.add("I1")
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, filter_result, tmp_path)

        index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
        assert all(p[0] != "AAAA" for p in index["persons"])

        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        assert all(p["id"] != "I1" for p in graph["persons"])

        assert not (tmp_path / "persons" / "AA" / "AAAA.json").exists()

    def test_index_content(self, tmp_path):
        """Testet den Inhalt von index.json."""
        ofb = _make_ofb()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
        assert index["fields"] == [
            "uid",
            "name",
            "given",
            "surname",
            "birth_year",
            "death_year",
            "variants",
        ]
        assert len(index["persons"]) == 1
        person = index["persons"][0]
        assert person[0] == "AAAA"
        assert person[1] == "Anna TEST"
        assert person[4] == 1901

    def test_graph_content(self, tmp_path):
        """Testet den Inhalt von graph.json."""
        ofb = _make_ofb()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        assert len(graph["persons"]) == 1
        assert graph["persons"][0]["id"] == "I1"
        assert graph["persons"][0]["uid"] == "AAAA"
        assert len(graph["families"]) == 1
        assert graph["families"][0]["type"] == "marriage"


class TestJsonExporterConfig:
    """Tests für die Konfiguration des Exports."""

    def test_include_dates_false(self, tmp_path):
        """Testet, dass ohne include_dates nur das Jahr exportiert wird."""
        ofb = _make_ofb()
        config = JsonExportConfig(graph=GraphExportConfig(include_dates=False))
        exporter = JsonExporter(config)
        exporter.export(ofb, FilterResult(), tmp_path)

        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        birth = graph["persons"][0]["birth"]
        assert "year" in birth
        assert "date" not in birth

    def test_include_places_false(self, tmp_path):
        """Testet, dass ohne include_places kein place_id exportiert wird."""
        ofb = _make_ofb()
        config = JsonExportConfig(graph=GraphExportConfig(include_places=False))
        exporter = JsonExporter(config)
        exporter.export(ofb, FilterResult(), tmp_path)

        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        birth = graph["persons"][0]["birth"]
        assert "place_id" not in birth
