"""
OtterPi-OFB Gesamtmodell
"""

from dataclasses import dataclass, field

from .event import Event, EventType
from .family import Family
from .person import Person
from .place import Place
from .relation import Relation
from .source import Source, SourceCitation

# Gültige Zieltypen für Quellenzuordnungen
VALID_CITATION_TARGETS = ("person", "event", "family", "relation")


@dataclass
class ValidationResult:
    """Ergebnis einer Validierung."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


@dataclass
class OFBData:
    """Das gesamte Ortsfamilienbuch."""

    persons: dict[str, Person] = field(default_factory=dict)
    families: dict[str, Family] = field(default_factory=dict)
    events: dict[str, Event] = field(default_factory=dict)
    sources: dict[str, Source] = field(default_factory=dict)
    places: dict[str, Place] = field(default_factory=dict)
    relations: list[Relation] = field(default_factory=list)
    citations: list[SourceCitation] = field(default_factory=list)  # Zentrale Zitationsliste

    # ---- Statistik ----
    @property
    def person_count(self) -> int:
        return len(self.persons)

    @property
    def family_count(self) -> int:
        return len(self.families)

    @property
    def event_count(self) -> int:
        return len(self.events)

    @property
    def source_count(self) -> int:
        return len(self.sources)

    @property
    def place_count(self) -> int:
        return len(self.places)

    @property
    def relation_count(self) -> int:
        return len(self.relations)

    @property
    def citation_count(self) -> int:
        return len(self.citations)

    # ---- Add-Methoden mit Duplikatprüfung ----
    def add_person(self, person: Person) -> None:
        if person.id in self.persons:
            raise ValueError(f"Person mit ID {person.id} existiert bereits")
        self.persons[person.id] = person

    def add_family(self, family: Family) -> None:
        if family.id in self.families:
            raise ValueError(f"Familie mit ID {family.id} existiert bereits")
        self.families[family.id] = family

    def add_event(self, event: Event) -> None:
        if event.id in self.events:
            raise ValueError(f"Ereignis mit ID {event.id} existiert bereits")
        self.events[event.id] = event

    def add_source(self, source: Source) -> None:
        if source.id in self.sources:
            raise ValueError(f"Quelle mit ID {source.id} existiert bereits")
        self.sources[source.id] = source

    def add_place(self, place: Place) -> None:
        if place.id in self.places:
            raise ValueError(f"Ort mit ID {place.id} existiert bereits")
        self.places[place.id] = place

    def add_relation(self, relation: Relation) -> None:
        # Prüfen, ob die ID bereits existiert
        for existing in self.relations:
            if existing.id == relation.id:
                raise ValueError(f"Beziehung mit ID {relation.id} existiert bereits")
        self.relations.append(relation)

    def add_citation(self, citation: SourceCitation) -> None:
        """Fügt eine Quellenzuordnung hinzu und validiert sie."""
        errors = self.validate_citation(citation)
        if errors:
            raise ValueError(f"Ungültige Quellenzuordnung: {errors}")
        self.citations.append(citation)

    # ---- Get-Methoden ----
    def get_person(self, person_id: str) -> Person | None:
        return self.persons.get(person_id)

    def get_family(self, family_id: str) -> Family | None:
        return self.families.get(family_id)

    def get_event(self, event_id: str) -> Event | None:
        return self.events.get(event_id)

    def get_source(self, source_id: str) -> Source | None:
        return self.sources.get(source_id)

    def get_place(self, place_id: str) -> Place | None:
        return self.places.get(place_id)

    def get_relation(self, relation_id: str) -> Relation | None:
        for relation in self.relations:
            if relation.id == relation_id:
                return relation
        return None

    def get_citations_for_target(self, target_type: str, target_id: str) -> list[SourceCitation]:
        """Liefert alle Quellenzuordnungen für ein bestimmtes Ziel."""
        return [
            citation
            for citation in self.citations
            if citation.target_type == target_type and citation.target_id == target_id
        ]

    # ---- Komfort-Abfragen ----
    def get_events_for_person(self, person_id: str) -> list[Event]:
        """Liefert alle Ereignisse einer Person. Überspringt ungültige Referenzen."""
        person = self.get_person(person_id)
        if not person:
            return []
        events = []
        for event_id in person.events:
            event = self.get_event(event_id)
            if event:
                events.append(event)
        return events

    def get_families_for_person(self, person_id: str) -> list[Family]:
        """Liefert alle Familien, in denen eine Person Partner ist."""
        person = self.get_person(person_id)
        if not person:
            return []
        families = []
        for family_id in person.families:
            family = self.get_family(family_id)
            if family:
                families.append(family)
        return families

    def get_families_as_child(self, person_id: str) -> list[Family]:
        """Liefert alle Familien, in denen eine Person Kind ist."""
        person = self.get_person(person_id)
        if not person:
            return []
        families = []
        for family_id in person.child_in:
            family = self.get_family(family_id)
            if family:
                families.append(family)
        return families

    def get_occupations_for_person(self, person_id: str) -> list[Event]:
        """Liefert alle OCCUPATION-Events einer Person."""
        return [e for e in self.get_events_for_person(person_id) if e.type == EventType.OCCUPATION]

    # ---- Validierung ----
    def validate_citation(self, citation: SourceCitation) -> list[str]:
        """Validiert eine einzelne Quellenzuordnung. Gibt Fehlerliste zurück."""
        errors = []

        # Quelle muss existieren
        if citation.source_id not in self.sources:
            errors.append(f"Quelle {citation.source_id} existiert nicht")

        # Zieltyp muss unterstützt sein
        if citation.target_type not in VALID_CITATION_TARGETS:
            errors.append(f"Ungültiger Zieltyp: {citation.target_type}")

        # Zielobjekt muss existieren
        if citation.target_type == "person" and citation.target_id not in self.persons:
            errors.append(f"Person {citation.target_id} existiert nicht")
        elif citation.target_type == "event" and citation.target_id not in self.events:
            errors.append(f"Ereignis {citation.target_id} existiert nicht")
        elif citation.target_type == "family" and citation.target_id not in self.families:
            errors.append(f"Familie {citation.target_id} existiert nicht")
        elif citation.target_type == "relation":
            if not self.get_relation(citation.target_id):
                errors.append(f"Beziehung {citation.target_id} existiert nicht")

        return errors

    def validate_all(self) -> ValidationResult:
        """
        Validiert alle Referenzen im gesamten Datenbestand.

        WICHTIGE DESIGN-ENTSCHEIDUNGEN:
        1. Person.events ist die maßgebliche Quelle für Person <-> Ereignis.
           Event.participants muss als Rückverweis konsistent sein.
        2. Person.families ist maßgeblich für Partner <-> Familie.
           Family.partners muss als Rückverweis konsistent sein.
        3. Person.child_in ist maßgeblich für Kind <-> Familie.
           Family.children muss als Rückverweis konsistent sein.
        4. Family.events/marriage ist maßgeblich für Familie <-> Ereignis.
           Event.families muss als Rückverweis konsistent sein.

        Es werden KEINE Referenzen repariert oder erzeugt - nur gemeldet.

        Rückgabe: ValidationResult mit errors (harte Fehler) und warnings (Hinweise).
        """
        result = ValidationResult()

        # ---- FEHLER: Ungültige Referenzen ----

        # 1. Personen <-> Ereignisse (Person.events ist maßgeblich)
        for person_id, person in self.persons.items():
            # Doppelte Event-IDs prüfen
            seen_events = set()
            for event_id in person.events:
                if event_id in seen_events:
                    result.warnings.append(
                        f"Person {person_id} hat doppelte Ereignis-ID {event_id} in events"
                    )
                seen_events.add(event_id)

                if event_id not in self.events:
                    result.errors.append(
                        f"Person {person_id} verweist auf nicht existierendes Ereignis {event_id}"
                    )
                else:
                    # Rückverweis prüfen
                    event = self.events[event_id]
                    if person_id not in event.participants:
                        result.errors.append(
                            f"Person {person_id} verweist auf Ereignis {event_id}, "
                            f"aber Ereignis enthält Person nicht in participants"
                        )

        # 2. Ereignisse <-> Personen (Event.participants als Rückverweis)
        for event_id, event in self.events.items():
            seen_persons = set()
            for person_id in event.participants:
                if person_id in seen_persons:
                    result.warnings.append(
                        f"Ereignis {event_id} hat doppelte Person-ID {person_id} in participants"
                    )
                seen_persons.add(person_id)

                if person_id not in self.persons:
                    result.errors.append(
                        f"Ereignis {event_id} verweist auf nicht existierende Person {person_id}"
                    )
                else:
                    # Rückverweis prüfen
                    person = self.persons[person_id]
                    if event_id not in person.events:
                        result.errors.append(
                            f"Ereignis {event_id} hat Person {person_id} in participants, "
                            f"aber Person verweist nicht auf Ereignis in events"
                        )

            # Ereignis-Orte prüfen
            if event.place and event.place not in self.places:
                result.errors.append(
                    f"Ereignis {event_id} verweist auf nicht existierenden Ort {event.place}"
                )

            # Ereignis-Familien prüfen
            seen_families = set()
            for family_id in event.families:
                if family_id in seen_families:
                    result.warnings.append(
                        f"Ereignis {event_id} hat doppelte Familien-ID {family_id} in families"
                    )
                seen_families.add(family_id)

                if family_id not in self.families:
                    result.errors.append(
                        f"Ereignis {event_id} verweist auf nicht existierende Familie {family_id}"
                    )
                else:
                    # Rückverweis prüfen
                    family = self.families[family_id]
                    if event_id != family.marriage and event_id not in family.events:
                        result.errors.append(
                            f"Ereignis {event_id} hat Familie {family_id} in families, "
                            f"aber Familie verweist nicht auf Ereignis"
                        )

        # 3. Personen <-> Familien als Partner (Person.families ist maßgeblich)
        for person_id, person in self.persons.items():
            seen_families = set()
            for family_id in person.families:
                if family_id in seen_families:
                    result.warnings.append(
                        f"Person {person_id} hat doppelte Familien-ID {family_id} in families"
                    )
                seen_families.add(family_id)

                if family_id not in self.families:
                    result.errors.append(
                        f"Person {person_id} verweist auf nicht existierende Familie {family_id}"
                    )
                else:
                    # Rückverweis prüfen
                    family = self.families[family_id]
                    if not any(p.person_id == person_id for p in family.partners):
                        result.errors.append(
                            f"Person {person_id} verweist auf Familie {family_id} als Partner, "
                            f"aber Familie enthält Person nicht als Partner"
                        )

        # 4. Personen <-> Familien als Kind (Person.child_in ist maßgeblich)
        for person_id, person in self.persons.items():
            seen_families = set()
            for family_id in person.child_in:
                if family_id in seen_families:
                    result.warnings.append(
                        f"Person {person_id} hat doppelte Familien-ID {family_id} in child_in"
                    )
                seen_families.add(family_id)

                if family_id not in self.families:
                    result.errors.append(
                        f"Person {person_id} verweist auf nicht existierende "
                        f"Familie {family_id} (als Kind)"
                    )
                else:
                    # Rückverweis prüfen
                    family = self.families[family_id]
                    if person_id not in family.children:
                        result.errors.append(
                            f"Person {person_id} verweist auf Familie {family_id} als Kind, "
                            f"aber Familie enthält Person nicht als Kind"
                        )

        # 5. Familien <-> Personen als Partner (Family.partners als Rückverweis)
        for family_id, family in self.families.items():
            seen_partners = set()
            for partner in family.partners:
                if partner.person_id in seen_partners:
                    result.warnings.append(
                        f"Familie {family_id} hat doppelten Partner {partner.person_id}"
                    )
                seen_partners.add(partner.person_id)

                if partner.person_id not in self.persons:
                    result.errors.append(
                        f"Familie {family_id} verweist auf nicht existierende "
                        f"Person {partner.person_id}"
                    )
                else:
                    # Rückverweis prüfen
                    person = self.persons[partner.person_id]
                    if family_id not in person.families:
                        result.errors.append(
                            f"Familie {family_id} hat Person {partner.person_id} als Partner, "
                            f"aber Person verweist nicht auf Familie in families"
                        )

            # Familien <-> Personen als Kinder (Family.children als Rückverweis)
            seen_children = set()
            for child_id in family.children:
                if child_id in seen_children:
                    result.warnings.append(f"Familie {family_id} hat doppeltes Kind {child_id}")
                seen_children.add(child_id)

                if child_id not in self.persons:
                    result.errors.append(
                        f"Familie {family_id} verweist auf nicht existierendes Kind {child_id}"
                    )
                else:
                    # Rückverweis prüfen
                    person = self.persons[child_id]
                    if family_id not in person.child_in:
                        result.errors.append(
                            f"Familie {family_id} hat Person {child_id} als Kind, "
                            f"aber Person verweist nicht auf Familie in child_in"
                        )

            # Familienereignisse prüfen
            if family.marriage:
                if family.marriage not in self.events:
                    result.errors.append(
                        f"Familie {family_id} verweist auf nicht existierendes "
                        f"Ereignis {family.marriage}"
                    )
                else:
                    event = self.events[family.marriage]
                    # Fachliche Prüfung: Heiratsereignis sollte Typ MARRIAGE haben
                    if event.type != EventType.MARRIAGE:
                        result.warnings.append(
                            f"Familie {family_id} hat Heiratsereignis {family.marriage} "
                            f"mit Typ {event.type} (erwartet MARR)"
                        )
                    # Rückverweis prüfen
                    if family_id not in event.families:
                        result.errors.append(
                            f"Familie {family_id} hat Heiratsereignis {family.marriage}, "
                            f"aber Ereignis verweist nicht auf Familie in families"
                        )

            # Weitere Familienereignisse prüfen
            seen_events = set()
            for event_id in family.events:
                if event_id in seen_events:
                    result.warnings.append(
                        f"Familie {family_id} hat doppelte Ereignis-ID {event_id} in events"
                    )
                seen_events.add(event_id)

                if event_id not in self.events:
                    result.errors.append(
                        f"Familie {family_id} verweist auf nicht existierendes Ereignis {event_id}"
                    )
                else:
                    # Rückverweis prüfen
                    event = self.events[event_id]
                    if family_id not in event.families:
                        result.errors.append(
                            f"Familie {family_id} hat Ereignis {event_id}, "
                            f"aber Ereignis verweist nicht auf Familie in families"
                        )

        # 6. Beziehungen prüfen
        for relation in self.relations:
            # person_id kann None sein (bei Familie-Person-Beziehungen)
            if relation.person_id is not None and relation.person_id not in self.persons:
                result.errors.append(
                    f"Beziehung {relation.id} verweist auf nicht existierende "
                    f"Person {relation.person_id}"
                )

            # related_person_id kann None sein (bei unstrukturiertem Freitext)
            if relation.related_person_id is not None:
                if relation.related_person_id not in self.persons:
                    result.errors.append(
                        f"Beziehung {relation.id} verweist auf nicht existierende "
                        f"Person {relation.related_person_id}"
                    )

            # family_id kann None sein (bei Person-Person-Beziehungen)
            if relation.family_id is not None and relation.family_id not in self.families:
                result.errors.append(
                    f"Beziehung {relation.id} verweist auf nicht existierende "
                    f"Familie {relation.family_id}"
                )

            if relation.event_id and relation.event_id not in self.events:
                result.errors.append(
                    f"Beziehung {relation.id} verweist auf nicht existierendes "
                    f"Ereignis {relation.event_id}"
                )

        # 7. Quellenzuordnungen validieren
        for citation in self.citations:
            citation_errors = self.validate_citation(citation)
            result.errors.extend(citation_errors)

        # 8. Doppelte Quellenzuordnungen prüfen (Warnung)
        # Nur IDENTISCHE Zuordnungen (gleiche Quelle, gleiches Ziel, gleiche Seite)
        # als Duplikat melden
        citation_keys = {}
        for i, citation in enumerate(self.citations):
            key = (citation.source_id, citation.target_type, citation.target_id, citation.page)
            if key in citation_keys:
                result.warnings.append(
                    f"Doppelte Quellenzuordnung: Quelle {citation.source_id} -> "
                    f"{citation.target_type} {citation.target_id} (Seite: {citation.page})"
                )
            citation_keys[key] = i

        # 9. UID-Eindeutigkeit bei Personen
        seen_uids: dict[str, str] = {}
        for person_id, person in self.persons.items():
            if not person.uid:
                continue
            if person.uid in seen_uids:
                result.errors.append(
                    f"Person {person_id} hat dieselbe UID wie Person "
                    f"{seen_uids[person.uid]}: {person.uid}"
                )
            else:
                seen_uids[person.uid] = person_id

        return result
