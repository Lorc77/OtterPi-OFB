#!/usr/bin/env python3
"""
GEDCOM 5.5.1 Import und Bericht

Importiert eine GEDCOM-Datei und erstellt einen detaillierten Importbericht.
"""

import os
import sys
import time

# Projektverzeichnis zum Python-Pfad hinzufügen
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from importers.gedcom551_importer import Gedcom551Importer


def main():
    """Führt den Import aus und gibt den Bericht aus."""
    # Standard-Datei oder Argument
    if len(sys.argv) > 1:
        gedcom_file = sys.argv[1]
    else:
        gedcom_file = os.path.join(
            os.path.dirname(__file__), "..", "data", "Ortsfamilienbuch_Hopfgarten_initial_v551.ged"
        )

    if not os.path.isfile(gedcom_file):
        print(f"FEHLER: Datei nicht gefunden: {gedcom_file}")
        sys.exit(1)

    print(f"Importiere: {gedcom_file}")
    print()

    # Import durchführen
    time.time()
    importer = Gedcom551Importer()
    ofb, report = importer.import_file(gedcom_file)

    # Bericht ausgeben
    print(report.to_text())

    # Zusätzliche Statistiken
    print()
    print("=" * 60)
    print("ZUSÄTZLICHE STATISTIKEN")
    print("=" * 60)
    print("Ereignisse nach Typ:")

    event_types = {}
    for event in ofb.events.values():
        event_types[event.type.value] = event_types.get(event.type.value, 0) + 1

    for event_type, count in sorted(event_types.items()):
        print(f"  {event_type}: {count}")

    print()
    print("Beziehungen nach Typ:")
    relation_types = {}
    for relation in ofb.relations:
        key = (
            f"{relation.type.value} (strukturiert)"
            if relation.is_structured
            else f"{relation.type.value} (Freitext)"
        )
        relation_types[key] = relation_types.get(key, 0) + 1

    for rel_type, count in sorted(relation_types.items()):
        print(f"  {rel_type}: {count}")

    print()
    print("UIDs:")
    persons_with_uid = sum(1 for p in ofb.persons.values() if p.uid)
    places_with_gov = sum(1 for p in ofb.places.values() if p.gov_id)
    print(f"  Personen mit UID: {persons_with_uid} / {ofb.person_count}")
    print(f"  Orte mit GOV:     {places_with_gov} / {ofb.place_count}")

    # Bericht speichern
    reports_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(reports_dir, exist_ok=True)

    base = os.path.splitext(os.path.basename(gedcom_file))[0]
    report_path = os.path.join(reports_dir, f"import_report_{base}.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report.to_text())
        f.write("\n\n")
        f.write("=" * 60 + "\n")
        f.write("ZUSÄTZLICHE STATISTIKEN\n")
        f.write("=" * 60 + "\n")
        f.write("Ereignisse nach Typ:\n")
        for event_type, count in sorted(event_types.items()):
            f.write(f"  {event_type}: {count}\n")
        f.write("\n")
        f.write("Beziehungen nach Typ:\n")
        for rel_type, count in sorted(relation_types.items()):
            f.write(f"  {rel_type}: {count}\n")
        f.write("\n")
        f.write("UIDs:\n")
        f.write(f"  Personen mit UID: {persons_with_uid} / {ofb.person_count}\n")
        f.write(f"  Orte mit GOV:     {places_with_gov} / {ofb.place_count}\n")

    print()
    print(f"Bericht gespeichert unter: {report_path}")


if __name__ == "__main__":
    main()
