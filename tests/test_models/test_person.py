"""Tests für das Personen-Modell."""

from models import Name, Person, Sex


class TestPersonCreation:
    """Tests für die Erstellung von Personen."""

    def test_person_creation(self):
        """Testet die Erstellung einer Person."""
        person = Person(
            id="I1",
            names=[Name(full="Catharina /SCHELL/", given="Catharina", surname="SCHELL")],
            sex=Sex.FEMALE,
        )
        assert person.id == "I1"
        assert person.sex == Sex.FEMALE
        assert len(person.names) == 1
        assert person.names[0].surname == "SCHELL"

    def test_person_without_names(self):
        """Testet eine Person ohne Namen."""
        person = Person(id="I1")
        assert person.id == "I1"
        assert person.primary_name is None

    def test_person_with_multiple_names(self):
        """Testet eine Person mit mehreren Namen."""
        person = Person(
            id="I1",
            names=[
                Name(full="Hans /MÜLLER/", given="Hans", surname="MÜLLER", type="variant"),
                Name(full="Johann /MÜLLER/", given="Johann", surname="MÜLLER", type="primary"),
            ],
        )
        assert len(person.names) == 2
        primary_name = person.primary_name
        assert primary_name is not None
        assert primary_name.given == "Johann"


class TestPrimaryName:
    """Tests für die Ermittlung des primären Namens."""

    def test_primary_name(self):
        """Testet die Ermittlung des primären Namens."""
        person = Person(
            id="I2",
            names=[
                Name(full="Hans /MÜLLER/", given="Hans", surname="MÜLLER", type="variant"),
                Name(full="Johann /MÜLLER/", given="Johann", surname="MÜLLER", type="primary"),
            ],
        )
        primary_name = person.primary_name
        assert primary_name is not None
        assert primary_name.given == "Johann"

    def test_primary_name_fallback_first(self):
        """Testet den Fallback auf den ersten Namen, wenn kein primary existiert."""
        person = Person(
            id="I3",
            names=[
                Name(full="Maria /SCHMIDT/", given="Maria", surname="SCHMIDT", type="variant"),
            ],
        )
        primary_name = person.primary_name
        assert primary_name is not None
        assert primary_name.given == "Maria"

    def test_primary_name_empty(self):
        """Testet eine Person ohne Namen."""
        person = Person(id="I4")
        assert person.primary_name is None


class TestPersonEvents:
    """Tests für die Ereignis-Zuordnung von Personen."""

    def test_person_events_default_empty(self):
        """Testet, dass die Ereignisliste standardmäßig leer ist."""
        person = Person(id="I1")
        assert person.events == []

    def test_person_events_with_ids(self):
        """Testet die Zuordnung von Ereignis-IDs."""
        person = Person(id="I1")
        person.events = ["EV1", "EV2"]
        assert len(person.events) == 2
        assert "EV1" in person.events
        assert "EV2" in person.events


class TestPersonFamilies:
    """Tests für die Familien-Zuordnung von Personen."""

    def test_person_families_default_empty(self):
        """Testet, dass die Familienlisten standardmäßig leer sind."""
        person = Person(id="I1")
        assert person.families == []
        assert person.child_in == []

    def test_person_families_with_ids(self):
        """Testet die Zuordnung von Familien-IDs."""
        person = Person(id="I1")
        person.families = ["F1"]
        person.child_in = ["F2"]
        assert person.families == ["F1"]
        assert person.child_in == ["F2"]


class TestNameNewFields:
    """Tests für die neuen Name-Felder."""

    def test_name_married_name_default(self):
        """Testet, dass married_name standardmäßig leer ist."""
        name = Name(full="Catharina /SCHELL/")
        assert name.married_name == ""

    def test_name_married_name_set(self):
        """Testet, dass married_name gesetzt werden kann."""
        name = Name(full="Catharina /SCHELL/", married_name="AGRICOLA")
        assert name.married_name == "AGRICOLA"

    def test_name_call_name_default(self):
        """Testet, dass call_name standardmäßig leer ist."""
        name = Name(full="Ernst Nicolaus /ACKERMANN/")
        assert name.call_name == ""

    def test_name_call_name_set(self):
        """Testet, dass call_name gesetzt werden kann."""
        name = Name(full="Ernst Nicolaus /ACKERMANN/", call_name="Nicolaus")
        assert name.call_name == "Nicolaus"


class TestPersonUid:
    """Tests für das uid-Feld."""

    def test_person_uid_default(self):
        """Testet, dass uid standardmäßig leer ist."""
        person = Person(id="I1")
        assert person.uid == ""

    def test_person_uid_set(self):
        """Testet, dass uid gesetzt werden kann."""
        person = Person(id="I1", uid="37E0D2A3534D44F9BAD24919F11B1CB736B4")
        assert person.uid == "37E0D2A3534D44F9BAD24919F11B1CB736B4"
