#!/usr/bin/env python3
"""
Referenzprüfung für GEDCOM 5.5.1 und GEDCOM 7.0
- Prüft alle Querverweise im GEDCOM-Datensatz
- Validiert Familien-zu-Personen-Referenzen
- Validiert Personen-zu-Familien-Referenzen (FAMC, FAMS)
- Prüft Quellen- und Ortsreferenzen
- Erkennt ungültige Ziel-IDs
- Unterscheidet @VOID@ und andere Platzhalter
- Vergleicht Ergebnisse zwischen beiden Dateien
- Schreibt Bericht nach tools/reports/referenzen_pruefung.txt
"""

import os
import sys
from collections import defaultdict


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

    with open(filepath, encoding="utf-8-sig") as f:
        for line_num, line in enumerate(f, start=1):
            line = line.rstrip("\n")
            if not line.strip():
                continue

            parts = line.split(" ", 2)
            try:
                level = int(parts[0])
            except ValueError:
                print(f"WARNUNG: Ungültige Zeile {line_num} in {filepath}: {line!r}")
                continue

            tag = parts[1] if len(parts) > 1 else ""
            value = parts[2] if len(parts) > 2 else ""

            if level == 0:
                if len(parts) >= 3 and parts[1].startswith("@") and parts[1].endswith("@"):
                    record_id = parts[1]
                    record_type = parts[2]
                    current_id = record_id
                    records[record_id] = {"type": record_type, "lines": []}
                else:
                    current_id = None
            elif current_id:
                records[current_id]["lines"].append((level, tag, value))

    return records


def extract_references(records):
    """
    Extrahiert alle Referenzen aus den Datensätzen.
    Gibt eine Liste von Dicts zurück:
    {
      'source': str,      # ID des Quell-Datensatzes (z.B. "@F1@")
      'source_type': str, # Typ des Quell-Datensatzes (z.B. "FAM")
      'target': str,      # ID des Ziel-Datensatzes (z.B. "@I1@")
      'tag': str,         # Tag der Referenz (z.B. "HUSB", "CHIL", "FAMC")
      'line': int         # Zeilennummer (für Debugging)
    }
    """
    references = []

    # Referenz-Tags, die auf andere Datensätze verweisen
    PERSON_REF_TAGS = {"HUSB", "WIFE", "CHIL", "FAMC", "FAMS", "ASSO", "_ASSO"}
    SOUR_REF_TAG = "SOUR"
    LOC_REF_TAG = "_LOC"

    for record_id, rec in records.items():
        rec_type = rec["type"]
        lines = rec["lines"]

        for i, (_level, tag, value) in enumerate(lines):
            # Nur Tags, die Referenzen sein können
            if tag not in PERSON_REF_TAGS and tag != SOUR_REF_TAG and tag != LOC_REF_TAG:
                continue

            # Wert muss eine Referenz sein (z.B. "@I1@")
            if not (value.startswith("@") and value.endswith("@")):
                continue

            # @VOID@ ist ein Platzhalter, keine echte Referenz
            if value == "@VOID@":
                continue

            references.append(
                {
                    "source": record_id,
                    "source_type": rec_type,
                    "target": value,
                    "tag": tag,
                    "line": i,
                }
            )

    return references


def validate_references(records, references):
    """
    Validiert Referenzen gegen die vorhandenen Datensätze.
    Gibt eine Liste von Fehlern zurück.
    """
    errors = []

    for ref in references:
        target = ref["target"]
        tag = ref["tag"]
        source = ref["source"]
        source_type = ref["source_type"]

        # Ziel muss existieren
        if target not in records:
            errors.append(
                {
                    "type": "ziel_nicht_gefunden",
                    "source": source,
                    "source_type": source_type,
                    "target": target,
                    "tag": tag,
                    "detail": f"Referenz auf nicht vorhandenen Datensatz: {target}",
                }
            )
            continue

        target_type = records[target]["type"]

        # Typprüfung: HUSB/WIFE/CHIL müssen INDI sein
        if tag in ("HUSB", "WIFE", "CHIL") and target_type != "INDI":
            errors.append(
                {
                    "type": "falscher_zieltyp",
                    "source": source,
                    "source_type": source_type,
                    "target": target,
                    "tag": tag,
                    "detail": f"{tag} verweist auf {target_type}, erwartet INDI",
                }
            )

        # FAMC/FAMS müssen FAM sein
        if tag in ("FAMC", "FAMS") and target_type != "FAM":
            errors.append(
                {
                    "type": "falscher_zieltyp",
                    "source": source,
                    "source_type": source_type,
                    "target": target,
                    "tag": tag,
                    "detail": f"{tag} verweist auf {target_type}, erwartet FAM",
                }
            )

        # SOUR muss SOUR sein
        if tag == "SOUR" and target_type != "SOUR":
            errors.append(
                {
                    "type": "falscher_zieltyp",
                    "source": source,
                    "source_type": source_type,
                    "target": target,
                    "tag": tag,
                    "detail": f"SOUR verweist auf {target_type}, erwartet SOUR",
                }
            )

        # _LOC muss _LOC sein
        if tag == "_LOC" and target_type != "_LOC":
            errors.append(
                {
                    "type": "falscher_zieltyp",
                    "source": source,
                    "source_type": source_type,
                    "target": target,
                    "tag": tag,
                    "detail": f"_LOC verweist auf {target_type}, erwartet _LOC",
                }
            )

    return errors


def check_mutual_references(records):
    """
    Prüft gegenseitige Referenzen zwischen Personen und Familien.
    - Jede FAM-Referenz auf eine Person sollte eine Gegenreferenz haben (FAMC/FAMS)
    - Jede Personen-Referenz auf eine Familie sollte eine Gegenreferenz haben (HUSB/WIFE/CHIL)

    Gibt eine Liste von Warnungen zurück.
    """
    warnings = []

    # Sammle alle Referenzen
    person_to_family = {}  # person -> set(families)
    family_to_person = {}  # family -> {role: set(persons)}

    for record_id, rec in records.items():
        rec_type = rec["type"]
        lines = rec["lines"]

        if rec_type == "INDI":
            families = set()
            for _level, tag, value in lines:
                if (
                    tag in ("FAMC", "FAMS")
                    and value.startswith("@")
                    and value.endswith("@")
                    and value != "@VOID@"
                ):
                    families.add(value)
            person_to_family[record_id] = families

        elif rec_type == "FAM":
            persons = {"HUSB": set(), "WIFE": set(), "CHIL": set()}
            for _level, tag, value in lines:
                if (
                    tag in persons
                    and value.startswith("@")
                    and value.endswith("@")
                    and value != "@VOID@"
                ):
                    persons[tag].add(value)
            family_to_person[record_id] = persons

    # Gegenreferenzen prüfen
    for person_id, families in person_to_family.items():
        for fam_id in families:
            if fam_id not in family_to_person:
                warnings.append(
                    {
                        "type": "familie_nicht_gefunden",
                        "person": person_id,
                        "family": fam_id,
                        "detail": (
                            f"Person {person_id} verweist auf Familie {fam_id}, die nicht existiert"
                        ),
                    }
                )
                continue

            # Prüfen, ob die Person in der Familie vorkommt
            family_persons = set()
            for _role, persons in family_to_person[fam_id].items():
                family_persons.update(persons)

            if person_id not in family_persons:
                warnings.append(
                    {
                        "type": "fehlende_gegenreferenz",
                        "person": person_id,
                        "family": fam_id,
                        "detail": (
                            f"Person {person_id} verweist auf Familie {fam_id}, "
                            f"aber Familie enthält diese Person nicht"
                        ),
                    }
                )

    for fam_id, persons in family_to_person.items():
        all_persons = set()
        for _role, person_set in persons.items():
            all_persons.update(person_set)

        for person_id in all_persons:
            if person_id not in person_to_family:
                warnings.append(
                    {
                        "type": "person_nicht_gefunden",
                        "person": person_id,
                        "family": fam_id,
                        "detail": (
                            f"Familie {fam_id} verweist auf Person {person_id}, die nicht existiert"
                        ),
                    }
                )
                continue

            if fam_id not in person_to_family[person_id]:
                warnings.append(
                    {
                        "type": "fehlende_gegenreferenz",
                        "person": person_id,
                        "family": fam_id,
                        "detail": (
                            f"Familie {fam_id} enthält Person {person_id}, "
                            f"aber Person verweist nicht auf diese Familie"
                        ),
                    }
                )

    return warnings


def main():
    # Pfade zu den tatsächlichen Dateien
    base_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    ged551 = os.path.join(base_dir, "Ortsfamilienbuch_Hopfgarten_initial_v551.ged")
    ged7 = os.path.join(base_dir, "Ortsfamilienbuch_Hopfgarten_initial_v7.ged")

    for path in (ged551, ged7):
        if not os.path.isfile(path):
            print(f"FEHLER: Datei nicht gefunden: {path}")
            sys.exit(1)

    # GEDCOM-Dateien parsen
    rec551 = parse_gedcom(ged551)
    rec7 = parse_gedcom(ged7)

    # Referenzen extrahieren
    refs551 = extract_references(rec551)
    refs7 = extract_references(rec7)

    # Referenzen validieren
    errors551 = validate_references(rec551, refs551)
    errors7 = validate_references(rec7, refs7)

    # Gegenreferenzen prüfen
    mutual_warnings551 = check_mutual_references(rec551)
    mutual_warnings7 = check_mutual_references(rec7)

    # Referenzen nach Typ gruppieren (für Statistik)
    def count_refs_by_tag(references):
        counter = defaultdict(int)
        for ref in references:
            counter[ref["tag"]] += 1
        return counter

    ref_counter551 = count_refs_by_tag(refs551)
    ref_counter7 = count_refs_by_tag(refs7)

    # Unterschiede zwischen den Formaten
    ref_set551 = set((r["source"], r["target"], r["tag"]) for r in refs551)
    ref_set7 = set((r["source"], r["target"], r["tag"]) for r in refs7)

    refs_nur_551 = ref_set551 - ref_set7
    refs_nur_7 = ref_set7 - ref_set551

    # Bericht erstellen
    report = []
    report.append("=" * 60)
    report.append("REFERENZPRÜFUNG GEDCOM 5.5.1 vs. GEDCOM 7.0")
    report.append("=" * 60)
    report.append("")

    report.append("Referenzen nach Typ:")
    report.append("-" * 40)
    report.append("  GEDCOM 5.5.1:")
    for tag, count in sorted(ref_counter551.items()):
        report.append(f"    {tag}: {count}")
    report.append("  GEDCOM 7.0:")
    for tag, count in sorted(ref_counter7.items()):
        report.append(f"    {tag}: {count}")
    report.append("")

    report.append("Gesamtzahl Referenzen:")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1: {len(refs551)}")
    report.append(f"  GEDCOM 7.0:   {len(refs7)}")
    report.append("")

    report.append("Referenz-Unterschiede zwischen den Formaten:")
    report.append("-" * 40)
    report.append(f"  Nur in 5.5.1: {len(refs_nur_551)}")
    report.append(f"  Nur in 7.0:   {len(refs_nur_7)}")
    if refs_nur_551:
        report.append("  Details (5.5.1, erste 20):")
        for src, tgt, tag in sorted(refs_nur_551)[:20]:
            report.append(f"    {src} -> {tgt} ({tag})")
    if refs_nur_7:
        report.append("  Details (7.0, erste 20):")
        for src, tgt, tag in sorted(refs_nur_7)[:20]:
            report.append(f"    {src} -> {tgt} ({tag})")
    report.append("")

    report.append("Validierungsergebnisse:")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1: {len(errors551)} Fehler")
    report.append(f"  GEDCOM 7.0:   {len(errors7)} Fehler")

    if errors551:
        report.append("  Details (5.5.1, erste 20):")
        for err in errors551[:20]:
            report.append(f"    [{err['type']}] {err['source']} -> {err['target']} ({err['tag']})")
    if errors7:
        report.append("  Details (7.0, erste 20):")
        for err in errors7[:20]:
            report.append(f"    [{err['type']}] {err['source']} -> {err['target']} ({err['tag']})")
    report.append("")

    report.append("Gegenreferenz-Prüfung (Personen <-> Familien):")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1: {len(mutual_warnings551)} Warnungen")
    report.append(f"  GEDCOM 7.0:   {len(mutual_warnings7)} Warnungen")

    if mutual_warnings551:
        report.append("  Details (5.5.1, erste 20):")
        for warn in mutual_warnings551[:20]:
            report.append(
                f"    [{warn['type']}] {warn.get('person', '?')} <-> {warn.get('family', '?')}"
            )
    if mutual_warnings7:
        report.append("  Details (7.0, erste 20):")
        for warn in mutual_warnings7[:20]:
            report.append(
                f"    [{warn['type']}] {warn.get('person', '?')} <-> {warn.get('family', '?')}"
            )
    report.append("")

    report.append("Fazit:")
    report.append("-" * 40)
    if not errors551 and not errors7 and not mutual_warnings551 and not mutual_warnings7:
        report.append("  Alle Referenzen sind gültig. Keine Fehler oder Warnungen gefunden.")
    else:
        report.append(f"  Es wurden {len(errors551) + len(errors7)} Fehler und")
        report.append(f"  {len(mutual_warnings551) + len(mutual_warnings7)} Warnungen gefunden.")
    report.append("")
    report.append("Hinweis:")
    report.append("  @VOID@ wird als Platzhalter behandelt und nicht als Referenz gewertet.")

    # Bericht speichern
    reports_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, "referenzen_pruefung.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    # Auf Konsole ausgeben
    print("\n".join(report))
    print(f"\nBericht gespeichert unter: {report_path}")


if __name__ == "__main__":
    main()
