"""Tests für den JSON-Exporter."""

import json
import os

from exporters import GraphExportConfig, JsonExportConfig, JsonExporter
from filters import FilterResult
from importers import Gedcom551Importer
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
    Relation,
    RelationType,
    Sex,
    Source,
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
GEDCOM_WITNESS = os.path.join(DATA_DIR, "test_trauzeuge.ged")
GEDCOM_551 = os.path.join(DATA_DIR, "Ortsfamilienbuch_Hopfgarten_initial_v551.ged")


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


def _make_ofb_with_witness():
    """Erstellt ein OFBData mit einer Trauzeugen-Relation."""
    ofb = _make_ofb()
    witness = Person(
        id="I2",
        uid="BBBB",
        names=[Name(full="Bert /TEST/", given="Bert", surname="TEST")],
        sex=Sex.MALE,
    )
    ofb.add_person(witness)
    relation = Relation(
        id="REL1",
        type=RelationType.WITNESS,
        family_id="F1",
        related_person_id="I2",
    )
    ofb.add_relation(relation)
    return ofb


def _make_ofb_with_witness_and_godparent():
    """Erstellt ein OFBData mit Trauzeuge UND Pate für dieselbe Person."""
    ofb = _make_ofb_with_witness()
    # I2 ist auch Pate von I1
    relation = Relation(
        id="REL2",
        type=RelationType.GODPARENT,
        person_id="I1",
        related_person_id="I2",
    )
    ofb.add_relation(relation)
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
            "sex",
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


class TestJsonExporterWitness:
    """Tests für Trauzeugen im Export."""

    def test_graph_witness_relation(self, tmp_path):
        """Testet, dass Trauzeugen-Relationen in graph.json erscheinen."""
        ofb = _make_ofb_with_witness()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        witness_rels = [r for r in graph["relations"] if r["type"] == "witness"]
        assert len(witness_rels) == 1
        assert witness_rels[0]["family_id"] == "F1"
        assert witness_rels[0]["related_person_id"] == "I2"

    def test_family_witnesses(self, tmp_path):
        """Testet, dass Trauzeugen in families/<id>.json erscheinen."""
        ofb = _make_ofb_with_witness()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        family = json.loads((tmp_path / "families" / "F1.json").read_text(encoding="utf-8"))
        assert family["witnesses"] == ["I2"]

    def test_person_witnesses(self, tmp_path):
        """Testet, dass Ehepartner ihre Trauzeugen im Personendetail haben."""
        ofb = _make_ofb_with_witness()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        person = json.loads((tmp_path / "persons" / "AA" / "AAAA.json").read_text(encoding="utf-8"))
        assert person["witnesses"] == ["I2"]

    def test_person_witness_of(self, tmp_path):
        """Testet, dass Trauzeugen ihre Ehen im Personendetail haben."""
        ofb = _make_ofb_with_witness()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        person = json.loads((tmp_path / "persons" / "BB" / "BBBB.json").read_text(encoding="utf-8"))
        assert person["witness_of"] == ["F1"]


class TestWitnessPipeline:
    """Integrationstest: Import + Export der Trauzeugen-Testdatei."""

    def test_witness_pipeline(self, tmp_path):
        """Testet die ganze Pipeline mit der echten Trauzeugen-Testdatei."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_WITNESS)

        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        # graph.json: Trauzeugen-Relationen
        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        witness_rels = [r for r in graph["relations"] if r["type"] == "witness"]
        assert len(witness_rels) == 2
        f1_rels = [r for r in witness_rels if r["family_id"] == "F1"]
        assert len(f1_rels) == 1
        assert f1_rels[0]["related_person_id"] == "I7"

        # families/F1.json: witnesses
        family = json.loads((tmp_path / "families" / "F1.json").read_text(encoding="utf-8"))
        assert family["witnesses"] == ["I7"]


class TestFullPipeline:
    """Integrationstest: Import + Export der großen Referenzdatei."""

    def test_full_pipeline(self, tmp_path):
        """Testet die ganze Pipeline mit der großen Referenzdatei."""
        importer = Gedcom551Importer()
        ofb, report = importer.import_file(GEDCOM_551)

        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        # graph.json: Zählungen
        graph = json.loads((tmp_path / "graph.json").read_text(encoding="utf-8"))
        assert len(graph["persons"]) == 547
        assert len(graph["families"]) == 148

        # Personendateien (547, geshardet)
        person_files = list((tmp_path / "persons").rglob("*.json"))
        assert len(person_files) == 547

        # Familiendateien (148)
        family_files = list((tmp_path / "families").glob("*.json"))
        assert len(family_files) == 148


class TestWitnessAndGodparent:
    """Tests, dass Trauzeuge und Pate nicht vermischt werden."""

    def test_witness_and_godparent_not_mixed(self, tmp_path):
        """Testet, dass I2 sowohl Trauzeuge als auch Pate ist (getrennt)."""
        ofb = _make_ofb_with_witness_and_godparent()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        person = json.loads((tmp_path / "persons" / "BB" / "BBBB.json").read_text(encoding="utf-8"))
        assert person["witness_of"] == ["F1"]
        assert person["godchildren"] == ["I1"]

    def test_godparent_not_affected_by_witness(self, tmp_path):
        """Testet, dass I1 I2 als Paten hat (nicht als Trauzeugen)."""
        ofb = _make_ofb_with_witness_and_godparent()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        person = json.loads((tmp_path / "persons" / "AA" / "AAAA.json").read_text(encoding="utf-8"))
        assert person["godparents"] == ["I2"]


def _make_ofb_with_source_freetext():
    """Erstellt ein OFBData mit Freitext-Quellen auf Person, Familie und Ereignis."""
    ofb = _make_ofb()
    person = ofb.get_person("I1")
    assert person is not None
    person.source_freetext.append("Taufen 1886-1921, Mühlberg, K 17/17-11, S. 107")
    family = ofb.get_family("F1")
    assert family is not None
    family.source_freetext.append("Trauungen 1847-1885, Mühlberg, K 17/17-10, S. 102")
    event = ofb.get_event("EV1")
    assert event is not None
    event.source_freetext.append("Geburtsregister 1901, S. 5")
    return ofb


class TestJsonExporterSourceFreetext:
    """Tests für Freitext-Quellen im Export."""

    def test_person_source_freetext(self, tmp_path):
        """Testet, dass person.source_freetext im Personen-JSON erscheint."""
        ofb = _make_ofb_with_source_freetext()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        person = json.loads((tmp_path / "persons" / "AA" / "AAAA.json").read_text(encoding="utf-8"))
        assert person["source_freetext"] == ["Taufen 1886-1921, Mühlberg, K 17/17-11, S. 107"]

    def test_family_source_freetext(self, tmp_path):
        """Testet, dass family.source_freetext im Familien-JSON erscheint."""
        ofb = _make_ofb_with_source_freetext()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        family = json.loads((tmp_path / "families" / "F1.json").read_text(encoding="utf-8"))
        assert family["source_freetext"] == ["Trauungen 1847-1885, Mühlberg, K 17/17-10, S. 102"]

    def test_event_source_freetext(self, tmp_path):
        """Testet, dass event.source_freetext im Ereignis-JSON erscheint."""
        ofb = _make_ofb_with_source_freetext()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        person = json.loads((tmp_path / "persons" / "AA" / "AAAA.json").read_text(encoding="utf-8"))
        birth = next(e for e in person["events"] if e["type"] == "BIRT")
        assert birth["source_freetext"] == ["Geburtsregister 1901, S. 5"]

    def test_source_freetext_file(self, tmp_path):
        """Testet, dass source_freetext.json alle Freitext-Quellen enthält."""
        ofb = _make_ofb_with_source_freetext()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        assert (tmp_path / "source_freetext.json").exists()
        entries = json.loads((tmp_path / "source_freetext.json").read_text(encoding="utf-8"))
        assert len(entries) == 3
        assert {e["target_type"] for e in entries} == {"person", "family", "event"}

        person_entry = next(e for e in entries if e["target_type"] == "person")
        assert person_entry["target_uid"] == "AAAA"
        assert person_entry["label"]
        assert "sex" in person_entry

        family_entry = next(e for e in entries if e["target_type"] == "family")
        assert family_entry["label"]

        event_entry = next(e for e in entries if e["target_type"] == "event")
        assert event_entry["label"]
        assert "target_uid" in event_entry
        assert "sex" in event_entry

    def test_source_freetext_file_empty(self, tmp_path):
        """Testet, dass source_freetext.json ohne Freitexte leer ist."""
        ofb = _make_ofb()
        exporter = JsonExporter(JsonExportConfig())
        exporter.export(ofb, FilterResult(), tmp_path)

        entries = json.loads((tmp_path / "source_freetext.json").read_text(encoding="utf-8"))
        assert entries == []
