"""
Datenschutzfilter für die Public-Publikation.

DEC-021 bis DEC-024.
"""

from dataclasses import dataclass, field
from datetime import date

from models import EventType, OFBData, Person


@dataclass
class FilterParam:
    """Ein Filter-Parameter mit enabled-Flag und optionalem Wert."""

    enabled: bool = False
    value: int | None = None


@dataclass
class ModeFilterParam:
    """Ein Filter-Parameter mit enabled-Flag und Modus."""

    enabled: bool = False
    mode: str = "all"  # "any" | "all"


@dataclass
class PrivacyFilterConfig:
    """Konfiguration des Datenschutzfilters (DEC-021 bis DEC-024)."""

    max_age_years: FilterParam = field(default_factory=lambda: FilterParam(value=120))
    embargo_years: FilterParam = field(default_factory=lambda: FilterParam(value=30))
    exclude_unknown_dates: FilterParam = field(default_factory=FilterParam)
    exclude_events_with_excluded_person: FilterParam = field(default_factory=FilterParam)
    exclude_families_with_excluded_person: ModeFilterParam = field(default_factory=ModeFilterParam)
    reference_year: int = field(default_factory=lambda: date.today().year)


@dataclass
class FilterResult:
    """Ergebnis des Datenschutzfilters."""

    excluded_persons: set[str] = field(default_factory=set)
    excluded_events: set[str] = field(default_factory=set)
    excluded_families: set[str] = field(default_factory=set)
    person_reasons: dict[str, str] = field(default_factory=dict)


class PrivacyFilter:
    """Wendet den Datenschutzfilter auf ein OFBData an."""

    def __init__(self, config: PrivacyFilterConfig):
        self.config = config

    def apply(self, ofb: OFBData) -> FilterResult:
        """Wendet den Filter an und liefert das Ergebnis."""
        result = FilterResult()

        # 1. Personen
        for person_id, person in ofb.persons.items():
            reason = self._is_person_excluded(ofb, person)
            if reason:
                result.excluded_persons.add(person_id)
                result.person_reasons[person_id] = reason

        # 2. Ereignisse (DEC-024)
        if self.config.exclude_events_with_excluded_person.enabled:
            for event_id, event in ofb.events.items():
                if any(p in result.excluded_persons for p in event.participants):
                    result.excluded_events.add(event_id)

        # 3. Familien
        if self.config.exclude_families_with_excluded_person.enabled:
            mode = self.config.exclude_families_with_excluded_person.mode
            for family_id, family in ofb.families.items():
                partner_ids = [p.person_id for p in family.partners]
                if not partner_ids:
                    continue
                excluded_partners = [pid for pid in partner_ids if pid in result.excluded_persons]
                if mode == "any":
                    if excluded_partners:
                        result.excluded_families.add(family_id)
                else:  # "all"
                    if len(excluded_partners) == len(partner_ids):
                        result.excluded_families.add(family_id)

        return result

    def _get_birth_year(self, ofb: OFBData, person: Person) -> int | None:
        """Liefert das Geburtsjahr (BIRT, sonst CHR als Proxy)."""
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == EventType.BIRTH and event.date and event.date.year:
                return event.date.year
        # Fallback: Taufe als Geburts-Proxy
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == EventType.CHRISTENING and event.date and event.date.year:
                return event.date.year
        return None

    def _get_death_year(self, ofb: OFBData, person: Person) -> int | None:
        """Liefert das Todesjahr (DEAT, sonst BURI als Proxy)."""
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == EventType.DEATH and event.date and event.date.year:
                return event.date.year
        # Fallback: Begräbnis als Todes-Proxy
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if event and event.type == EventType.BURIAL and event.date and event.date.year:
                return event.date.year
        return None

    def _has_known_date(self, ofb: OFBData, person: Person) -> bool:
        """Prüft, ob das Datum der Person bekannt ist.

        Bekannt ist es, wenn:
        - ein DEAT/BURI-Event existiert (verstorben, auch ohne Datum), oder
        - ein BIRT/CHR-Event mit Datum existiert.
        """
        for event_id in person.events:
            event = ofb.get_event(event_id)
            if not event:
                continue
            if event.type in (EventType.DEATH, EventType.BURIAL):
                return True
            if event.type in (EventType.BIRTH, EventType.CHRISTENING) and event.date is not None:
                return True
        return False

    def _is_person_excluded(self, ofb: OFBData, person: Person) -> str | None:
        """Prüft, ob eine Person ausgeschlossen werden soll. Gibt den Grund zurück oder None."""
        birth_year = self._get_birth_year(ofb, person)
        death_year = self._get_death_year(ofb, person)

        # max_age_years: ohne Todesdatum → gilt als verstorben ab max_age_years
        if self.config.max_age_years.enabled and death_year is None and birth_year is not None:
            assumed_death = birth_year + (self.config.max_age_years.value or 0)
            if assumed_death > self.config.reference_year:
                return (
                    f"max_age_years: Geburt {birth_year}, "
                    f"angenommenes Sterbejahr {assumed_death} > {self.config.reference_year}"
                )

        # embargo_years: Sperrfrist nach Tod
        if self.config.embargo_years.enabled and death_year is not None:
            embargo_end = death_year + (self.config.embargo_years.value or 0)
            if embargo_end > self.config.reference_year:
                return (
                    f"embargo_years: Tod {death_year}, "
                    f"Sperrfrist bis {embargo_end} > {self.config.reference_year}"
                )

        # exclude_unknown_dates: Datum unbekannt
        if self.config.exclude_unknown_dates.enabled and not self._has_known_date(ofb, person):
            return "exclude_unknown_dates: kein bekanntes Datum"

        return None
