"""Tests für das Ereignis-Modell."""

from models import DateType, DateValue, Event, EventType


class TestEventCreation:
    """Tests für die Erstellung von Ereignissen."""

    def test_event_creation(self):
        """Testet die Erstellung eines Ereignisses."""
        event = Event(
            id="EV1",
            type=EventType.BIRTH,
            date=DateValue(original="12 APR 1842", type=DateType.EXACT, year=1842),
            participants=["I1"],
        )
        assert event.id == "EV1"
        assert event.type == EventType.BIRTH
        assert event.date is not None
        assert event.date.original == "12 APR 1842"
        assert event.date.year == 1842
        assert len(event.participants) == 1

    def test_event_default_type(self):
        """Testet den Standard-Ereignistyp."""
        event = Event(id="EV1")
        assert event.type == EventType.OTHER

    def test_event_without_date(self):
        """Testet ein Ereignis ohne Datum."""
        event = Event(id="EV1", type=EventType.BIRTH)
        assert event.date is None


class TestDateValue:
    """Tests für Datumswerte."""

    def test_date_original_preserved(self):
        """Testet, dass der Originaltext immer erhalten bleibt."""
        original = "ABT 1635"
        date = DateValue(original=original, type=DateType.APPROXIMATE, year=1635)
        assert date.original == original
        assert date.year == 1635

    def test_date_exact(self):
        """Testet ein exaktes Datum."""
        date = DateValue(original="12 APR 1842", type=DateType.EXACT, year=1842, month=4, day=12)
        assert date.type == DateType.EXACT
        assert date.is_approximate is False
        assert date.is_bounded is False

    def test_date_approximate(self):
        """Testet ein ungefähres Datum."""
        date = DateValue(original="ABT 1635", type=DateType.APPROXIMATE)
        assert date.type == DateType.APPROXIMATE
        assert date.is_approximate is True
        assert date.is_bounded is False

    def test_date_before(self):
        """Testet ein Datum mit 'vor'-Begrenzung."""
        date = DateValue(original="BEF 1700", type=DateType.BEFORE)
        assert date.type == DateType.BEFORE
        assert date.is_approximate is False
        assert date.is_bounded is True

    def test_date_after(self):
        """Testet ein Datum mit 'nach'-Begrenzung."""
        date = DateValue(original="AFT 1700", type=DateType.AFTER)
        assert date.type == DateType.AFTER
        assert date.is_approximate is False
        assert date.is_bounded is True

    def test_date_between(self):
        """Testet ein Datum mit 'zwischen'-Angabe."""
        date = DateValue(
            original="BET 1620 AND 1630",
            type=DateType.BETWEEN,
            date1="1620",
            date2="1630",
        )
        assert date.type == DateType.BETWEEN
        assert date.date1 == "1620"
        assert date.date2 == "1630"
        assert date.is_approximate is False
        assert date.is_bounded is False

    def test_date_range(self):
        """Testet ein Datum mit Zeitraum-Angabe."""
        date = DateValue(
            original="FROM 1620 TO 1630",
            type=DateType.RANGE,
            date1="1620",
            date2="1630",
        )
        assert date.type == DateType.RANGE
        assert date.date1 == "1620"
        assert date.date2 == "1630"

    def test_date_unknown(self):
        """Testet ein unbekanntes Datum."""
        date = DateValue(original="")
        assert date.type == DateType.UNKNOWN
        assert date.is_approximate is False
        assert date.is_bounded is False

    def test_date_with_calendar(self):
        """Testet ein Datum mit Kalenderangabe."""
        date = DateValue(
            original="12 APR 1842 (julian)",
            type=DateType.EXACT,
            calendar="julian",
        )
        assert date.calendar == "julian"


class TestEventTypes:
    """Tests für die Ereignistypen."""

    def test_all_event_types(self):
        """Testet alle definierten Ereignistypen."""
        assert EventType.BIRTH.value == "BIRT"
        assert EventType.CHRISTENING.value == "CHR"
        assert EventType.DEATH.value == "DEAT"
        assert EventType.BURIAL.value == "BURI"
        assert EventType.MARRIAGE.value == "MARR"
        assert EventType.OCCUPATION.value == "OCCU"
        assert EventType.RESIDENCE.value == "RESI"
        assert EventType.OTHER.value == "OTHER"


class TestEventNewFields:
    """Tests für die neuen Event-Felder."""

    def test_event_value_default(self):
        """Testet, dass value standardmäßig leer ist."""
        event = Event(id="EV1")
        assert event.value == ""

    def test_event_value_set(self):
        """Testet, dass value gesetzt werden kann."""
        event = Event(id="EV1", type=EventType.OCCUPATION, value="Pfarrer")
        assert event.value == "Pfarrer"

    def test_event_address_default(self):
        """Testet, dass address standardmäßig None ist."""
        event = Event(id="EV1")
        assert event.address is None

    def test_event_address_set(self):
        """Testet, dass address gesetzt werden kann."""
        event = Event(id="EV1", address="St. Vitus")
        assert event.address == "St. Vitus"

    def test_event_age_default(self):
        """Testet, dass age standardmäßig None ist."""
        event = Event(id="EV1")
        assert event.age is None

    def test_event_age_set(self):
        """Testet, dass age gesetzt werden kann."""
        event = Event(id="EV1", age="STILLBORN")
        assert event.age == "STILLBORN"
