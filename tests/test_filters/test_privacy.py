"""Tests für den Datenschutzfilter (DEC-021 bis DEC-024)."""

from filters import FilterParam, ModeFilterParam, PrivacyFilter, PrivacyFilterConfig
from models import (
    DateType,
    DateValue,
    Event,
    EventType,
    Family,
    FamilyPartner,
    OFBData,
    Person,
)


def _make_person(ofb, person_id, birth_year=None, death_year=None):
    """Erstellt eine Person mit optionalem Geburts-/Todesjahr."""
    person = Person(id=person_id)
    ofb.add_person(person)

    if birth_year is not None:
        event = Event(
            id=f"EV_BIRT_{person_id}",
            type=EventType.BIRTH,
            date=DateValue(original=str(birth_year), type=DateType.EXACT, year=birth_year),
            participants=[person_id],
        )
        ofb.add_event(event)
        person.events.append(event.id)

    if death_year is not None:
        event = Event(
            id=f"EV_DEAT_{person_id}",
            type=EventType.DEATH,
            date=DateValue(original=str(death_year), type=DateType.EXACT, year=death_year),
            participants=[person_id],
        )
        ofb.add_event(event)
        person.events.append(event.id)

    return person


def _make_family(ofb, family_id, partner_ids):
    """Erstellt eine Familie mit Partnern."""
    family = Family(
        id=family_id,
        partners=[FamilyPartner(person_id=pid, role="HUSB") for pid in partner_ids],
    )
    ofb.add_family(family)
    for pid in partner_ids:
        person = ofb.get_person(pid)
        if person:
            person.families.append(family_id)
    return family


class TestMaxAgeYears:
    """Tests für max_age_years."""

    def test_living_person_excluded(self):
        """Person, die noch keine 120 Jahre alt wäre, wird ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.excluded_persons

    def test_old_person_included(self):
        """Person, die älter als 120 Jahre wäre, bleibt drin."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1800)
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" not in result.excluded_persons


class TestEmbargoYears:
    """Tests für embargo_years."""

    def test_recent_death_excluded(self):
        """Person, die vor kurzem gestorben ist, wird ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1950, death_year=2020)
        config = PrivacyFilterConfig(
            embargo_years=FilterParam(enabled=True, value=30),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.excluded_persons

    def test_old_death_included(self):
        """Person, die lange tot ist, bleibt drin."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1800, death_year=1850)
        config = PrivacyFilterConfig(
            embargo_years=FilterParam(enabled=True, value=30),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" not in result.excluded_persons


class TestExcludeUnknownDates:
    """Tests für exclude_unknown_dates."""

    def test_no_dates_excluded(self):
        """Person ohne Geburt und Tod wird ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1")
        config = PrivacyFilterConfig(
            exclude_unknown_dates=FilterParam(enabled=True),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.excluded_persons

    def test_no_dates_included_when_disabled(self):
        """Person ohne Daten bleibt drin, wenn Filter aus ist."""
        ofb = OFBData()
        _make_person(ofb, "I1")
        config = PrivacyFilterConfig(reference_year=2026)
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" not in result.excluded_persons

    def test_birth_only_not_unknown(self):
        """Person mit Geburtsdatum gilt nicht als 'unbekannt'."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1800)
        config = PrivacyFilterConfig(
            exclude_unknown_dates=FilterParam(enabled=True),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" not in result.excluded_persons


class TestDefault:
    """Tests für den Default (alle Filter aus)."""

    def test_all_disabled_includes_everyone(self):
        """Ohne aktive Filter wird niemand ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)
        _make_person(ofb, "I2")
        config = PrivacyFilterConfig(reference_year=2026)
        result = PrivacyFilter(config).apply(ofb)
        assert result.excluded_persons == set()


class TestEventFilter:
    """Tests für exclude_events_with_excluded_person."""

    def test_event_with_excluded_person_excluded(self):
        """Ereignis mit ausgeschlossener Person wird ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)  # lebend → ausgeschlossen
        _make_person(ofb, "I2", birth_year=1800)  # öffentlich
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            exclude_events_with_excluded_person=FilterParam(enabled=True),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.excluded_persons
        assert "EV_BIRT_I1" in result.excluded_events
        assert "EV_BIRT_I2" not in result.excluded_events

    def test_event_filter_disabled(self):
        """Ohne Ereignis-Filter werden keine Ereignisse ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.excluded_persons
        assert result.excluded_events == set()


class TestFamilyFilter:
    """Tests für exclude_families_with_excluded_person."""

    def test_any_mode_excludes_family_with_one_excluded(self):
        """mode='any': Familie mit einem ausgeschlossenen Partner wird ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)  # lebend → ausgeschlossen
        _make_person(ofb, "I2", birth_year=1800)  # öffentlich
        _make_family(ofb, "F1", ["I1", "I2"])
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            exclude_families_with_excluded_person=ModeFilterParam(enabled=True, mode="any"),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "F1" in result.excluded_families

    def test_any_mode_keeps_family_without_excluded(self):
        """mode='any': Familie ohne ausgeschlossene Partner bleibt drin."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1800)
        _make_person(ofb, "I2", birth_year=1800)
        _make_family(ofb, "F1", ["I1", "I2"])
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            exclude_families_with_excluded_person=ModeFilterParam(enabled=True, mode="any"),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "F1" not in result.excluded_families

    def test_all_mode_excludes_family_with_all_excluded(self):
        """mode='all': Familie mit allen Partnern ausgeschlossen wird ausgeschlossen."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)
        _make_person(ofb, "I2", birth_year=2000)
        _make_family(ofb, "F1", ["I1", "I2"])
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            exclude_families_with_excluded_person=ModeFilterParam(enabled=True, mode="all"),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "F1" in result.excluded_families

    def test_all_mode_keeps_family_with_one_public(self):
        """mode='all': Familie mit einem öffentlichen Partner bleibt drin."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)  # ausgeschlossen
        _make_person(ofb, "I2", birth_year=1800)  # öffentlich
        _make_family(ofb, "F1", ["I1", "I2"])
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            exclude_families_with_excluded_person=ModeFilterParam(enabled=True, mode="all"),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "F1" not in result.excluded_families


class TestPersonReasons:
    """Tests für die Ausschlussgründe (person_reasons)."""

    def test_reason_max_age(self):
        """Grund für max_age_years wird gespeichert."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=2000)
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.person_reasons
        assert "max_age_years" in result.person_reasons["I1"]

    def test_reason_embargo(self):
        """Grund für embargo_years wird gespeichert."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1950, death_year=2020)
        config = PrivacyFilterConfig(
            embargo_years=FilterParam(enabled=True, value=30),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.person_reasons
        assert "embargo_years" in result.person_reasons["I1"]

    def test_reason_unknown_dates(self):
        """Grund für exclude_unknown_dates wird gespeichert."""
        ofb = OFBData()
        _make_person(ofb, "I1")
        config = PrivacyFilterConfig(
            exclude_unknown_dates=FilterParam(enabled=True),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" in result.person_reasons
        assert "exclude_unknown_dates" in result.person_reasons["I1"]

    def test_no_reason_when_included(self):
        """Für nicht ausgeschlossene Personen gibt es keinen Grund."""
        ofb = OFBData()
        _make_person(ofb, "I1", birth_year=1800)
        config = PrivacyFilterConfig(
            max_age_years=FilterParam(enabled=True, value=120),
            reference_year=2026,
        )
        result = PrivacyFilter(config).apply(ofb)
        assert "I1" not in result.person_reasons
