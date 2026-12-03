"""
JSON-Export für die Public-Publikation.

Erzeugt:
- graph.json          (Netzwerk-Darstellung: Personen vereinfacht + Familien + Orte + Patenschaften)
- index.json          (Suchindex)
- places.json         (Orts-Tabelle)
- persons/<shard>/<uid>.json  (volle Personendaten, geshardet nach UID-Präfix)

Die Felder in graph.json sind über GraphExportConfig konfigurierbar.
"""

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from filters import FilterResult
from models import Event, EventType, Name, OFBData, Person, RelationType


@dataclass
class GraphExportConfig:
    """Konfiguration für graph.json (Netzwerk-Darstellung).

    Die Felder können später angepasst werden, ohne den Serializer umzubauen.
    """

    include_dates: bool = True  # volle Datumsstrings (sonst nur Jahre)
    include_places: bool = True  # Orts-IDs (+ places-Tabelle)
    include_christening: bool = True  # Taufe mit aufnehmen
    include_burial: bool = False  # Begräbnis mit aufnehmen


@dataclass
class JsonExportConfig:
    """Gesamtkonfiguration für den JSON-Export."""

    graph: GraphExportConfig = field(default_factory=GraphExportConfig)
    shard_length: int = 2  # Anzahl Zeichen der UID für die Unterordner


class JsonExporter:
    """Exportiert OFBData als JSON für die Web-Schicht."""

    def __init__(self, config: JsonExportConfig):
        self.config = config

    def export(self, ofb: OFBData, filter_result: FilterResult, output_dir: Path) -> None:
        """Exportiert die Daten in das angegebene Verzeichnis."""
        output_dir.mkdir(parents=True, exist_ok=True)
        self._export_places(ofb, output_dir)
        self._export_sources(ofb, output_dir)
        self._export_source_freetext(ofb, output_dir)
        self._export_index(ofb, filter_result, output_dir)
        self._export_graph(ofb, filter_result, output_dir)
        self._export_persons(ofb, filter_result, output_dir)
        self._export_families(ofb, filter_result, output_dir)
        self._export_redirects(ofb, output_dir)
        self._export_meta(ofb, output_dir)

    def _export_places(self, ofb: OFBData, output_dir: Path) -> None:
        """Exportiert places.json (Orts-Tabelle als id -> {name, gov, ...})."""
        places = {}
        for place_id, place in ofb.places.items():
            places[place_id] = {
                "name": place.name,
                "gov": place.gov_id,
                "latitude": place.latitude,
                "longitude": place.longitude,
                "postal_code": place.postal_code,
                "state": place.state,
                "country": place.country,
                "notes": place.notes,
            }
        path = output_dir / "places.json"
        path.write_text(json.dumps(places, ensure_ascii=False, indent=2), encoding="utf-8")

    def _get_year(
        self,
        ofb: OFBData,
        person: Person,
        event_type: EventType,
        fallback_type: EventType | None = None,
    ) -> int | None:
        """Liefert das Jahr eines Ereignistyps (mit optionalem Fallback)."""
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == event_type and event.date and event.date.year:
                return event.date.year
        if fallback_type:
            for event_id in person.events:
                event = ofb.get_event(event_id)
                if event and event.type == fallback_type and event.date and event.date.year:
                    return event.date.year
        return None

    def _export_index(self, ofb: OFBData, filter_result: FilterResult, output_dir: Path) -> None:
        """Exportiert index.json (Suchindex, kompakt als Array)."""
        fields = ["uid", "name", "given", "surname", "birth_year", "death_year", "sex", "variants"]
        persons = []
        for person_id, person in ofb.persons.items():
            if person_id in filter_result.excluded_persons:
                continue
            primary = person.primary_name
            given = primary.given if primary else ""
            surname = primary.surname if primary else ""
            name = f"{given} {surname}".strip()
            birth_year = self._get_year(ofb, person, EventType.BIRTH, EventType.CHRISTENING)
            death_year = self._get_year(ofb, person, EventType.DEATH, EventType.BURIAL)
            variants = []
            seen = {name}
            for n in person.names:
                candidates = []
                if n is not primary:
                    candidates.append(f"{n.given} {n.surname}".strip())
                if n.married_name:
                    candidates.append(f"{n.given} {n.married_name}".strip())
                if n.call_name:
                    candidates.append(f"{n.call_name} {n.surname}".strip())
                for v in candidates:
                    if v and v not in seen:
                        seen.add(v)
                        variants.append(v)
            persons.append(
                [
                    person.uid,
                    name,
                    given,
                    surname,
                    birth_year,
                    death_year,
                    person.sex.value,
                    variants,
                ]
            )
        data = {"fields": fields, "persons": persons}
        path = output_dir / "index.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _export_graph(self, ofb: OFBData, filter_result: FilterResult, output_dir: Path) -> None:
        """Exportiert graph.json (Netzwerk-Darstellung)."""
        persons = []
        for person_id, person in ofb.persons.items():
            if person_id in filter_result.excluded_persons:
                continue
            primary = person.primary_name
            given = primary.given if primary else ""
            surname = primary.surname if primary else ""
            name = f"{given} {surname}".strip()
            person_data: dict[str, object] = {
                "id": person.id,
                "uid": person.uid,
                "name": name,
                "sex": person.sex.value,
            }
            birth = self._event_data(ofb, person, EventType.BIRTH)
            if birth:
                person_data["birth"] = birth
            chr_data = self._event_data(ofb, person, EventType.CHRISTENING)
            if chr_data and self.config.graph.include_christening:
                person_data["chr"] = chr_data
            death = self._event_data(ofb, person, EventType.DEATH)
            if death:
                person_data["death"] = death
            buri = self._event_data(ofb, person, EventType.BURIAL)
            if buri and self.config.graph.include_burial:
                person_data["buri"] = buri
            persons.append(person_data)

        families = []
        for family_id, family in ofb.families.items():
            if family_id in filter_result.excluded_families:
                continue
            partner_ids = [
                p.person_id
                for p in family.partners
                if p.person_id not in filter_result.excluded_persons
            ]
            child_ids = [c for c in family.children if c not in filter_result.excluded_persons]
            family_data: dict[str, object] = {
                "id": family.id,
                "type": family.type.value,
                "partner_ids": partner_ids,
                "child_ids": child_ids,
            }
            if family.marriage:
                marriage_event = ofb.get_event(family.marriage)
                if marriage_event:
                    marriage_data = self._event_to_data(marriage_event)
                    if marriage_data:
                        family_data["marriage"] = marriage_data
            families.append(family_data)

        relations = []
        for relation in ofb.relations:
            if not relation.is_structured:
                continue
            if relation.related_person_id is None:
                continue
            if (
                relation.person_id is not None
                and relation.person_id in filter_result.excluded_persons
            ):
                continue
            if relation.related_person_id in filter_result.excluded_persons:
                continue
            if (
                relation.family_id is not None
                and relation.family_id in filter_result.excluded_families
            ):
                continue
            rel_data: dict[str, object] = {
                "type": relation.type.value,
                "related_person_id": relation.related_person_id,
            }
            if relation.person_id is not None:
                rel_data["person_id"] = relation.person_id
            if relation.family_id is not None:
                rel_data["family_id"] = relation.family_id
            relations.append(rel_data)

        data = {
            "persons": persons,
            "families": families,
            "relations": relations,
        }
        path = output_dir / "graph.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _event_to_data(self, event: Event) -> dict | None:
        """Baut ein Ereignis-Objekt aus einem Event."""
        data = {}
        if event.date and event.date.year:
            data["year"] = event.date.year
        if self.config.graph.include_dates and event.date:
            data["date"] = event.date.original
        if self.config.graph.include_places and event.place:
            data["place_id"] = event.place
        return data if data else None

    def _event_data(self, ofb: OFBData, person: Person, event_type: EventType) -> dict | None:
        """Baut ein Ereignis-Objekt für graph.json (Jahr, optional Datum + Ort)."""
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == event_type:
                return self._event_to_data(event)
        return None

    def _name_full(self, name: Name) -> dict:
        """Serialisiert einen Namen vollständig."""
        data: dict[str, object] = {
            "full": name.full,
            "given": name.given,
            "surname": name.surname,
            "type": name.type,
        }
        if name.prefix:
            data["prefix"] = name.prefix
        if name.suffix:
            data["suffix"] = name.suffix
        if name.married_name:
            data["married_name"] = name.married_name
        if name.call_name:
            data["call_name"] = name.call_name
        return data

    def _citations_for(self, ofb: OFBData, target_type: str, target_id: str) -> list[dict]:
        """Liefert die Zitate für ein Ziel als Liste von Dicts."""
        result = []
        for citation in ofb.citations:
            if citation.target_type == target_type and citation.target_id == target_id:
                data: dict[str, object] = {"source_id": citation.source_id}
                if citation.page:
                    data["page"] = citation.page
                if citation.quality is not None:
                    data["quality"] = citation.quality
                if citation.text:
                    data["text"] = citation.text
                if citation.note:
                    data["note"] = citation.note
                result.append(data)
        return result

    def _event_full(self, ofb: OFBData, event: Event) -> dict:
        """Serialisiert ein Ereignis vollständig."""
        data: dict[str, object] = {"type": event.type.value}
        if event.value:
            data["value"] = event.value
        if event.date:
            data["date"] = event.date.original
            data["date_type"] = event.date.type.value
            if event.date.year:
                data["year"] = event.date.year
            if event.date.month:
                data["month"] = event.date.month
            if event.date.day:
                data["day"] = event.date.day
            if event.date.date1:
                data["date1"] = event.date.date1
            if event.date.date2:
                data["date2"] = event.date.date2
        if event.place:
            data["place_id"] = event.place
        if event.address:
            data["address"] = event.address
        if event.age:
            data["age"] = event.age
        if event.causes:
            data["causes"] = event.causes
        if event.notes:
            data["notes"] = event.notes
        if event.source_freetext:
            data["source_freetext"] = event.source_freetext
        citations = self._citations_for(ofb, "event", event.id)
        if citations:
            data["citations"] = citations
        return data

    def _export_persons(self, ofb: OFBData, filter_result: FilterResult, output_dir: Path) -> None:
        """Exportiert persons/<shard>/<uid>.json für alle nicht ausgeschlossenen Personen."""
        for person_id, person in ofb.persons.items():
            if person_id in filter_result.excluded_persons:
                continue
            if not person.uid:
                continue  # ohne UID kein Permalink
            self._export_person(ofb, person, output_dir)

    def _export_person(self, ofb: OFBData, person: Person, output_dir: Path) -> None:
        """Exportiert die Detaildaten einer Person."""
        shard = person.uid[: self.config.shard_length]
        person_dir = output_dir / "persons" / shard
        person_dir.mkdir(parents=True, exist_ok=True)
        events = []
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event:
                events.append(self._event_full(ofb, event))
        data: dict[str, object] = {
            "id": person.id,
            "uid": person.uid,
            "names": [self._name_full(n) for n in person.names],
            "sex": person.sex.value,
            "events": events,
            "families": person.families,
            "child_in": person.child_in,
        }
        if person.religion:
            data["religion"] = person.religion
        if person.religion_baptism:
            data["religion_baptism"] = person.religion_baptism
        if person.notes:
            data["notes"] = person.notes
        if person.source_freetext:
            data["source_freetext"] = person.source_freetext
        citations = self._citations_for(ofb, "person", person.id)
        if citations:
            data["citations"] = citations
        godparents, godchildren = self._godparent_data(ofb, person)
        if godparents:
            data["godparents"] = godparents
            data["godparent_uids"] = self._uids_for(ofb, godparents)
            data["godparent_names"] = self._names_for(ofb, godparents)
        if godchildren:
            data["godchildren"] = godchildren
            data["godchildren_uids"] = self._uids_for(ofb, godchildren)
            data["godchildren_names"] = self._names_for(ofb, godchildren)
        freetext = self._godparent_freetext(ofb, person)
        if freetext:
            data["godparent_freetext"] = freetext
        witnesses = self._witnesses_for_person(ofb, person)
        if witnesses:
            data["witnesses"] = witnesses
            data["witness_uids"] = self._uids_for(ofb, witnesses)
            data["witness_names"] = self._names_for(ofb, witnesses)
        witness_of = self._witness_of(ofb, person)
        if witness_of:
            data["witness_of"] = witness_of
        path = person_dir / f"{person.uid}.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _export_sources(self, ofb: OFBData, output_dir: Path) -> None:
        """Exportiert sources.json (Quellen-Tabelle als id -> {title, ...})."""
        sources = {}
        for source_id, source in ofb.sources.items():
            sources[source_id] = {
                "title": source.title,
                "abbreviation": source.abbreviation,
                "author": source.author,
                "publication": source.publication,
            }
        path = output_dir / "sources.json"
        path.write_text(json.dumps(sources, ensure_ascii=False, indent=2), encoding="utf-8")

    def _export_source_freetext(self, ofb: OFBData, output_dir: Path) -> None:
        """Exportiert source_freetext.json (Freitext-Quellen für die Quellen-Seite)."""
        entries = []
        for person_id, person in ofb.persons.items():
            for text in person.source_freetext:
                entries.append(
                    {
                        "target_type": "person",
                        "target_id": person_id,
                        "target_uid": person.uid,
                        "label": self._names_for(ofb, [person_id])[0] or person_id,
                        "sex": person.sex.value,
                        "text": text,
                    }
                )
        for family_id, family in ofb.families.items():
            for text in family.source_freetext:
                partner_ids = [p.person_id for p in family.partners if p.person_id]
                names = self._names_for(ofb, partner_ids)
                entries.append(
                    {
                        "target_type": "family",
                        "target_id": family_id,
                        "label": " & ".join(names) if names else family.id,
                        "text": text,
                    }
                )
        for event_id, event in ofb.events.items():
            for text in event.source_freetext:
                uid = None
                sex = None
                label = event.type.value
                if event.participants:
                    person = ofb.get_person(event.participants[0])
                    if person:
                        uid = person.uid
                        sex = person.sex.value
                        label = self._names_for(ofb, [person.id])[0] or person.id
                entries.append(
                    {
                        "target_type": "event",
                        "target_id": event_id,
                        "target_uid": uid,
                        "label": label,
                        "sex": sex,
                        "text": text,
                    }
                )
        path = output_dir / "source_freetext.json"
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")

    def _godparent_data(self, ofb: OFBData, person: Person) -> tuple[list[str], list[str]]:
        """Liefert (godparents, godchildren) für eine Person."""
        godparents = []
        godchildren = []
        for relation in ofb.relations:
            if relation.type != RelationType.GODPARENT:
                continue
            if not relation.is_structured or relation.related_person_id is None:
                continue
            if relation.person_id == person.id:
                godparents.append(relation.related_person_id)
            elif relation.related_person_id == person.id:
                godchildren.append(relation.person_id)
        return godparents, godchildren

    def _godparent_freetext(self, ofb: OFBData, person: Person) -> list[str]:
        """Liefert die Freitext-Paten (_GODP) einer Person."""
        result = []
        for relation in ofb.relations:
            if relation.type != RelationType.GODPARENT:
                continue
            if relation.is_structured:
                continue
            if relation.person_id == person.id and relation.note:
                result.append(relation.note)
        return result

    def _witness_of(self, ofb: OFBData, person: Person) -> list[str]:
        """Liefert die Familien, bei denen die Person Trauzeuge ist."""
        result = []
        for relation in ofb.relations:
            if relation.type != RelationType.WITNESS:
                continue
            if not relation.is_structured:
                continue
            if relation.related_person_id == person.id and relation.family_id:
                result.append(relation.family_id)
        return result

    def _witnesses_for_person(self, ofb: OFBData, person: Person) -> list[str]:
        """Liefert die Trauzeugen bei den Ehen der Person."""
        result = []
        for family_id in person.families:
            for relation in ofb.relations:
                if relation.type != RelationType.WITNESS:
                    continue
                if not relation.is_structured:
                    continue
                if relation.family_id == family_id and relation.related_person_id:
                    result.append(relation.related_person_id)
        return result

    def _uids_for(self, ofb: OFBData, person_ids: list[str]) -> list[str]:
        """Liefert die UIDs für eine Liste von Personen-IDs."""
        result = []
        for pid in person_ids:
            person = ofb.get_person(pid)
            if person and person.uid:
                result.append(person.uid)
        return result

    def _names_for(self, ofb: OFBData, person_ids: list[str]) -> list[str]:
        """Liefert die Namen für eine Liste von Personen-IDs."""
        result = []
        for pid in person_ids:
            person = ofb.get_person(pid)
            if person:
                primary = person.primary_name
                given = primary.given if primary else ""
                surname = primary.surname if primary else ""
                result.append(f"{given} {surname}".strip())
        return result

    def _export_families(self, ofb: OFBData, filter_result: FilterResult, output_dir: Path) -> None:
        """Exportiert families/<id>.json für alle nicht ausgeschlossenen Familien."""
        families_dir = output_dir / "families"
        families_dir.mkdir(parents=True, exist_ok=True)
        for family_id, family in ofb.families.items():
            if family_id in filter_result.excluded_families:
                continue
            partner_ids = [
                p.person_id
                for p in family.partners
                if p.person_id not in filter_result.excluded_persons
            ]
            child_ids = [c for c in family.children if c not in filter_result.excluded_persons]
            partner_uids = []
            partner_names = []
            for pid in partner_ids:
                person = ofb.get_person(pid)
                if person and person.uid:
                    partner_uids.append(person.uid)
                    primary = person.primary_name
                    given = primary.given if primary else ""
                    surname = primary.surname if primary else ""
                    partner_names.append(f"{given} {surname}".strip())
            child_uids = []
            child_names = []
            for cid in child_ids:
                person = ofb.get_person(cid)
                if person and person.uid:
                    child_uids.append(person.uid)
                    primary = person.primary_name
                    given = primary.given if primary else ""
                    surname = primary.surname if primary else ""
                    child_names.append(f"{given} {surname}".strip())
            data: dict[str, object] = {
                "id": family.id,
                "type": family.type.value,
                "partner_ids": partner_ids,
                "partner_uids": partner_uids,
                "partner_names": partner_names,
                "child_ids": child_ids,
                "child_uids": child_uids,
                "child_names": child_names,
            }
            if family.marriage:
                marriage_event = ofb.get_event(family.marriage)
                if marriage_event:
                    data["marriage"] = self._event_full(ofb, marriage_event)
            events = []
            for event_id in family.events:
                if event_id == family.marriage:
                    continue
                event = ofb.get_event(event_id)
                if event:
                    events.append(self._event_full(ofb, event))
            if events:
                data["events"] = events
            if family.notes:
                data["notes"] = family.notes
            if family.source_freetext:
                data["source_freetext"] = family.source_freetext
            witnesses = []
            witnesses_freetext = []
            for relation in ofb.relations:
                if relation.family_id != family.id:
                    continue
                if relation.type != RelationType.WITNESS:
                    continue
                if relation.is_structured and relation.related_person_id:
                    if relation.related_person_id not in filter_result.excluded_persons:
                        witnesses.append(relation.related_person_id)
                elif not relation.is_structured and relation.note:
                    witnesses_freetext.append(relation.note)
            if witnesses:
                data["witnesses"] = witnesses
                data["witness_uids"] = self._uids_for(ofb, witnesses)
                data["witness_names"] = self._names_for(ofb, witnesses)
            if witnesses_freetext:
                data["witnesses_freetext"] = witnesses_freetext
            citations = self._citations_for(ofb, "family", family.id)
            if citations:
                data["citations"] = citations
            path = families_dir / f"{family.id}.json"
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _export_redirects(self, ofb: OFBData, output_dir: Path) -> None:
        """Exportiert redirects.json (alias UID -> primäre UID)."""
        redirects = {}
        for person in ofb.persons.values():
            for alias in person.uid_aliases:
                redirects[alias] = person.uid
        path = output_dir / "redirects.json"
        path.write_text(json.dumps(redirects, ensure_ascii=False, indent=2), encoding="utf-8")

    def _export_meta(self, ofb: OFBData, output_dir: Path) -> None:
        """Exportiert meta.json (Datenstand)."""
        years = []
        for event in ofb.events.values():
            if event.date and event.date.year:
                years.append(event.date.year)
        meta = {
            "year_min": min(years) if years else None,
            "year_max": max(years) if years else None,
            "person_count": ofb.person_count,
            "family_count": ofb.family_count,
            "import_date": date.today().isoformat(),
        }
        path = output_dir / "meta.json"
        path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
