#!/usr/bin/env python3
"""
Grundparser für GEDCOM 5.5.1 und GEDCOM 7.0
- Liest Datensätze korrekt ein (0 @ID@ TAG)
- Zählt Personen, Familien, Quellen, Orte
- Vergleicht IDs zwischen beiden Dateien
- Schreibt Bericht nach tools/reports/vergleich_grunddaten.txt
"""

import os
import sys


def parse_gedcom(filepath):
    """
    Liest eine GEDCOM-Datei und gibt ein Dictionary zurück:
    {
      "@I1@": {"type": "INDI", "lines": [(level, tag, value), ...]},
      "@F1@": {"type": "FAM",  "lines": [...]},
      ...
    }
    """
    records = {}
    current_id = None

    # utf-8-sig entfernt das BOM (Byte Order Mark) am Dateianfang
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line.strip():
                continue

            # Zeile zerlegen: Level, Tag, optionaler Wert
            parts = line.split(' ', 2)
            level = int(parts[0])
            tag = parts[1] if len(parts) > 1 else ''
            value = parts[2] if len(parts) > 2 else ''

            if level == 0:
                # Neuer Datensatz: z.B. "0 @I1@ INDI" oder "0 HEAD"
                if len(parts) >= 3 and parts[1].startswith('@') and parts[1].endswith('@'):
                    # Es ist ein Datensatz mit ID
                    record_id = parts[1]          # z.B. "@I1@"
                    record_type = parts[2]        # z.B. "INDI"
                    current_id = record_id
                    records[record_id] = {
                        'type': record_type,
                        'lines': []
                    }
                else:
                    # Kopfzeile oder andere Zeile ohne ID (z.B. "0 HEAD")
                    current_id = None
            elif current_id:
                # Zeile gehört zum aktuellen Datensatz
                records[current_id]['lines'].append((level, tag, value))

    return records


def count_records(records, rec_type):
    """Zählt Datensätze eines bestimmten Typs (z.B. 'INDI')."""
    return sum(1 for rec in records.values() if rec['type'] == rec_type)


def compare_ids(rec551, rec7):
    """
    Vergleicht die IDs aller Datensätze zwischen beiden Dateien.
    Gibt eine Liste mit Unterschieden zurück.
    """
    ids551 = set(rec551.keys())
    ids7 = set(rec7.keys())

    nur_in_551 = ids551 - ids7
    nur_in_7 = ids7 - ids551

    differences = []
    if nur_in_551:
        differences.append(f"  Nur in GEDCOM 5.5.1: {sorted(nur_in_551)}")
    if nur_in_7:
        differences.append(f"  Nur in GEDCOM 7.0: {sorted(nur_in_7)}")
    if not differences:
        differences.append("  Alle IDs stimmen überein.")

    return differences


def main():
    # Pfade zu den tatsächlichen Dateien
    base_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    ged551 = os.path.join(base_dir, 'Ortsfamilienbuch_Hopfgarten_initial_v551.ged')
    ged7 = os.path.join(base_dir, 'Ortsfamilienbuch_Hopfgarten_initial_v7.ged')

    # Prüfen, ob die Dateien existieren
    for path in (ged551, ged7):
        if not os.path.isfile(path):
            print(f"FEHLER: Datei nicht gefunden: {path}")
            sys.exit(1)

    # GEDCOM-Dateien parsen
    rec551 = parse_gedcom(ged551)
    rec7 = parse_gedcom(ged7)

    # Grundstatistiken
    stats = {
        'Personen (INDI)': (count_records(rec551, 'INDI'), count_records(rec7, 'INDI')),
        'Familien (FAM)':  (count_records(rec551, 'FAM'),  count_records(rec7, 'FAM')),
        'Quellen (SOUR)':  (count_records(rec551, 'SOUR'), count_records(rec7, 'SOUR')),
        'Orte (_LOC)':     (count_records(rec551, '_LOC'), count_records(rec7, '_LOC')),
    }

    # Bericht erstellen
    report = []
    report.append("=" * 60)
    report.append("VERGLEICH GEDCOM 5.5.1 vs. GEDCOM 7.0")
    report.append("=" * 60)
    report.append("")
    report.append(f"GEDCOM 5.5.1: {os.path.basename(ged551)}")
    report.append(f"GEDCOM 7.0:   {os.path.basename(ged7)}")
    report.append("")
    report.append("Datensatz-Statistik:")
    report.append("-" * 40)

    all_ok = True
    for name, (c551, c7) in stats.items():
        status = "OK" if c551 == c7 else "UNTerschied!"
        if c551 != c7:
            all_ok = False
        report.append(f"  {name}: 5.5.1={c551}, 7.0={c7} -> {status}")

    report.append("")
    report.append("ID-Vergleich:")
    report.append("-" * 40)
    report.extend(compare_ids(rec551, rec7))

    report.append("")
    report.append("Ergebnis: " + ("Alle Zählungen stimmen überein." if all_ok else "Es gibt Abweichungen!"))
    report.append("")
    report.append("Nächste Schritte:")
    report.append("  - Patenverknüpfungen vergleichen (analyze_godparents.py)")
    report.append("  - Referenzen prüfen (validate_references.py)")

    # Bericht speichern
    reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, 'vergleich_grunddaten.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))

    # Auf Konsole ausgeben
    print('\n'.join(report))
    print(f"\nBericht gespeichert unter: {report_path}")


if __name__ == '__main__':
    main()
    