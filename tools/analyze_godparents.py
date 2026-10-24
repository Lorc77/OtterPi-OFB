#!/usr/bin/env python3
"""
Patenanalyse für GEDCOM 5.5.1 und GEDCOM 7.0
- Zentralisierte Rollenklassifikation für ALLE Assoziationen
- Extrahiert strukturierte Patenverknüpfungen (_ASSO/ASSO mit Godparent)
- Normalisiert die unterschiedlichen Kodierungen
- Bestimmt den Ereigniskontext anhand der GEDCOM-Hierarchie
- Zählt und klassifiziert ALLE Assoziationen (nicht nur Paten)
- Vergleicht Zielpersonen zwischen beiden Dateien
- Zählt _GODP-Freitexte separat und vergleicht Inhalte im Detail
- Prüft Referenzen auf gültige Personen (INDI)
- Erkennt Duplikate und meldet sie
- Gibt Original-Rollenwerte mit Häufigkeiten aus
- Schreibt Bericht nach tools/reports/paten_vergleich.txt
- Schreibt Detailanalyse nach tools/reports/freetext_details.txt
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

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        for line_num, line in enumerate(f, start=1):
            line = line.rstrip('\n')
            if not line.strip():
                continue

            parts = line.split(maxsplit=2)
            try:
                level = int(parts[0])
            except ValueError:
                print(f"WARNUNG: Ungültige Zeile {line_num} in {filepath}: {line!r}")
                continue

            tag = parts[1] if len(parts) > 1 else ''
            value = parts[2] if len(parts) > 2 else ''

            if level == 0:
                if len(parts) >= 3 and parts[1].startswith('@') and parts[1].endswith('@'):
                    record_id = parts[1]
                    record_type = parts[2]
                    current_id = record_id
                    records[record_id] = {
                        'type': record_type,
                        'lines': []
                    }
                else:
                    current_id = None
            elif current_id:
                records[current_id]['lines'].append((level, tag, value, line_num))

    return records


# Gültige Ereignis-Tags auf Ebene 1 in GEDCOM
EVENT_TAGS = {
    'BIRT', 'CHR', 'DEAT', 'BURI', 'MARR', 'OCCU', 'RESI',
    'EDUC', 'IMMI', 'EMIG', 'NATU', 'PROB', 'RETI', 'WILL'
}


def classify_association(lines, index, level):
    """
    Klassifiziert eine einzelne ASSO/_ASSO-Assoziation anhand ihrer Rolle.
    
    Parameter:
    - lines: Liste aller Zeilen des Datensatzes
    - index: Index der ASSO-Zeile
    - level: Ebene der ASSO-Zeile (normalerweise 2)
    
    Rückgabe:
    - (classification, role_original, role_detail)
    
    classification ist eine der folgenden:
    - 'godparent'   : Rolle wurde als Paten erkannt
    - 'other_role'  : Rolle vorhanden, aber nicht Godparent
    - 'missing_role': Keine Rollenangabe gefunden
    - 'ambiguous'   : Rolle nicht eindeutig interpretierbar
    """
    # Suche nach Rollenangabe bis zur nächsten Ebene-1-Zeile
    end_of_block = len(lines)
    for j in range(index + 1, len(lines)):
        if lines[j][0] <= level:
            end_of_block = j
            break

    for j in range(index + 1, end_of_block):
        lvl, t, v, line_num = lines[j]

        if t == 'RELA':
            # GEDCOM 5.5.1: RELA Godparent
            role_original = v.strip()
            if role_original.lower() == 'godparent':
                return ('godparent', role_original, role_original)
            else:
                return ('other_role', role_original, role_original)

        if t == 'ROLE':
            # GEDCOM 7.0: ROLE ... + PHRASE ...
            role_original = v.strip()
            if role_original == 'OTHER':
                # Suche nach PHRASE im selben Block
                for k in range(j + 1, end_of_block):
                    lvl2, t2, v2, line_num2 = lines[k]
                    if lvl2 <= lvl:
                        break
                    if t2 == 'PHRASE':
                        phrase = v2.strip()
                        if 'godparent' in phrase.lower():
                            return ('godparent', role_original, phrase)
                        else:
                            # Unbekannte Phrase -> ambiguous
                            return ('ambiguous', role_original, phrase)
                # ROLE OTHER ohne PHRASE
                return ('ambiguous', role_original, '(keine PHRASE)')
            elif role_original == '':
                return ('missing_role', role_original, '(leer)')
            else:
                # Andere ROLE-Werte -> other_role
                return ('other_role', role_original, role_original)

    # Keine Rollenangabe gefunden
    return ('missing_role', '(keine Rollenangabe)', '(keine Rollenangabe)')


def extract_all_associations(records):
    """
    Extrahiert ALLE _ASSO/ASSO-Einträge aus INDI-Datensätzen.
    Verwendet die zentrale Klassifikationsfunktion.
    
    Gibt eine Liste von Dicts zurück.
    """
    associations = []

    for person_id, rec in records.items():
        if rec['type'] != 'INDI':
            continue

        lines = rec['lines']
        current_event = None

        for i, (level, tag, value, line_num) in enumerate(lines):
            if level == 1:
                if tag in EVENT_TAGS:
                    current_event = tag
                else:
                    current_event = None
                continue

            if level == 2 and tag in ('_ASSO', 'ASSO'):
                target_id = value.strip()
                classification, role_original, role_detail = classify_association(
                    lines, i, level
                )

                associations.append({
                    'person': person_id,
                    'target': target_id,
                    'classification': classification,
                    'role_original': role_original,
                    'role_detail': role_detail,
                    'event': current_event,
                    'line': line_num
                })

    return associations


def extract_godp_freetext(records):
    """
    Extrahiert alle _GODP-Freitexte aus Personen-Datensätzen.
    Gibt eine Liste von Tupeln zurück: (person_id, freetext)
    """
    freetexts = []

    for person_id, rec in records.items():
        if rec['type'] != 'INDI':
            continue

        for level, tag, value, line_num in rec['lines']:
            if tag == '_GODP':
                freetexts.append((person_id, value.strip()))

    return freetexts


def group_freetexts(freetexts):
    """
    Gruppiert Freitexte pro Person.
    Gibt ein Dictionary zurück: {person_id: [text1, text2, ...]}
    """
    grouped = defaultdict(list)
    for person_id, text in freetexts:
        grouped[person_id].append(text)
    return {person_id: sorted(values) for person_id, values in grouped.items()}


def compare_freetexts_detailed(freetext551, freetext7, structured_targets551, structured_targets7):
    """
    Vergleicht die _GODP-Freitexte zwischen beiden Formaten im Detail.
    
    Gibt ein Dictionary zurück mit:
    - 'freetexts': Liste aller Freitexte mit Details
    - 'unterschiede': Liste von Unterschieden zwischen den Formaten
    - 'ohne_struktur': Liste der Fälle ohne strukturierte Verknüpfung
    """
    dict551 = defaultdict(list)
    for person, text in freetext551:
        dict551[person].append(text)
    dict7 = defaultdict(list)
    for person, text in freetext7:
        dict7[person].append(text)

    all_persons = sorted(set(dict551.keys()) | set(dict7.keys()))
    
    freetexts = []
    unterschiede = []
    ohne_struktur = []

    for person in all_persons:
        liste551 = dict551.get(person, [])
        liste7 = dict7.get(person, [])
        
        if liste551 != liste7:
            unterschiede.append({
                'person': person,
                '551': liste551,
                '7': liste7
            })

        hat_struktur_551 = person in structured_targets551
        hat_struktur_7 = person in structured_targets7

        freetexts.append({
            'person': person,
            'text_551': liste551,
            'text_7': liste7,
            'hat_struktur_551': hat_struktur_551,
            'hat_struktur_7': hat_struktur_7
        })

        if not hat_struktur_551 and not hat_struktur_7:
            ohne_struktur.append({
                'person': person,
                'text_551': liste551,
                'text_7': liste7
            })

    return {
        'freetexts': freetexts,
        'unterschiede': unterschiede,
        'ohne_struktur': ohne_struktur
    }


def export_freetext_list(freetexts, structured_targets, output_path, format_label):
    """
    Schreibt eine Liste aller _GODP-Freitexte in eine Datei.
    Markiert, ob eine strukturierte Patenverknüpfung existiert.
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"Freitext-Liste ({format_label})\n")
        f.write("=" * 80 + "\n")
        f.write("Person\tFreitext\tStrukturierte Verknüpfung\n")
        f.write("-" * 80 + "\n")
        for person_id, text in sorted(freetexts):
            has_structured = "Ja" if person_id in structured_targets else "Nein"
            f.write(f"{person_id}\t{text}\t{has_structured}\n")


def main():
    # Pfade zu den tatsächlichen Dateien
    base_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    ged551 = os.path.join(base_dir, 'Ortsfamilienbuch_Hopfgarten_initial_v551.ged')
    ged7 = os.path.join(base_dir, 'Ortsfamilienbuch_Hopfgarten_initial_v7.ged')

    for path in (ged551, ged7):
        if not os.path.isfile(path):
            print(f"FEHLER: Datei nicht gefunden: {path}")
            sys.exit(1)

    # GEDCOM-Dateien parsen
    rec551 = parse_gedcom(ged551)
    rec7 = parse_gedcom(ged7)

    # Nur INDI-Datensätze sind gültige Zielpersonen für Paten
    valid_ids551 = {
        record_id
        for record_id, record in rec551.items()
        if record['type'] == 'INDI'
    }
    valid_ids7 = {
        record_id
        for record_id, record in rec7.items()
        if record['type'] == 'INDI'
    }

    # ALLE Assoziationen extrahieren und klassifizieren
    all_assoc551 = extract_all_associations(rec551)
    all_assoc7 = extract_all_associations(rec7)

    # Patenverknüpfungen herausfiltern
    godparents551 = [
        (a['person'], a['target'], a['event'])
        for a in all_assoc551 if a['classification'] == 'godparent'
    ]
    godparents7 = [
        (a['person'], a['target'], a['event'])
        for a in all_assoc7 if a['classification'] == 'godparent'
    ]

    # _GODP-Freitexte extrahieren
    freetext551 = extract_godp_freetext(rec551)
    freetext7 = extract_godp_freetext(rec7)

    # Freitexte gruppieren
    grouped_freetext551 = group_freetexts(freetext551)
    grouped_freetext7 = group_freetexts(freetext7)

    # Freitext-Inhalte vergleichen
    all_freetext_persons = sorted(set(grouped_freetext551.keys()) | set(grouped_freetext7.keys()))
    freetext_unterschiede = []
    for person_id in all_freetext_persons:
        list551 = grouped_freetext551.get(person_id, [])
        list7 = grouped_freetext7.get(person_id, [])
        if list551 != list7:
            freetext_unterschiede.append((person_id, list551, list7))

    # Strukturierte Zielpersonen für Freitext-Vergleich
    structured_targets551 = {p for p, t, e in godparents551}
    structured_targets7 = {p for p, t, e in godparents7}

    # Detaillierter Freitext-Vergleich
    freetext_details = compare_freetexts_detailed(
        freetext551, freetext7, structured_targets551, structured_targets7
    )

    # Normalisierte Darstellung für den Vergleich
    norm551 = sorted(godparents551)
    norm7 = sorted(godparents7)

    # Eindeutige Verknüpfungen
    set551 = set(norm551)
    set7 = set(norm7)

    # Duplikate finden
    def find_duplicates(sorted_list):
        duplicates = []
        seen = set()
        for item in sorted_list:
            if item in seen:
                duplicates.append(item)
            else:
                seen.add(item)
        return duplicates

    duplicates551 = find_duplicates(norm551)
    duplicates7 = find_duplicates(norm7)

    # Unterschiede berechnen
    nur_in_551 = set551 - set7
    nur_in_7 = set7 - set551

    # Referenzprüfung für ALLE Assoziationen
    invalid_refs551 = [
        (a['person'], a['target'], a['event'], a['classification'])
        for a in all_assoc551 if a['target'] not in valid_ids551
    ]
    invalid_refs7 = [
        (a['person'], a['target'], a['event'], a['classification'])
        for a in all_assoc7 if a['target'] not in valid_ids7
    ]

    # _GODP-Freitext: Personen mit Freitext, aber ohne strukturierte Verknüpfung
    freetext_only551 = [(p, txt) for p, txt in freetext551 if p not in structured_targets551]
    freetext_only7 = [(p, txt) for p, txt in freetext7 if p not in structured_targets7]

    # Ereigniskontext-Statistik
    event_counter551 = defaultdict(int)
    for p, t, e in godparents551:
        event_counter551[e or "(kein Ereignis)"] += 1
    event_counter7 = defaultdict(int)
    for p, t, e in godparents7:
        event_counter7[e or "(kein Ereignis)"] += 1

    # Klassifikations-Statistik
    def count_by_classification(associations):
        counter = defaultdict(int)
        for a in associations:
            counter[a['classification']] += 1
        return counter

    class_counter551 = count_by_classification(all_assoc551)
    class_counter7 = count_by_classification(all_assoc7)

    # Original-Rollen-Statistik
    def count_original_roles(associations):
        counter = defaultdict(int)
        for a in associations:
            role = a['role_original']
            if a['classification'] == 'godparent':
                counter[f"godparent ({role})"] += 1
            elif a['classification'] == 'other_role':
                counter[f"other_role ({role})"] += 1
            elif a['classification'] == 'missing_role':
                counter["missing_role"] += 1
            elif a['classification'] == 'ambiguous':
                counter[f"ambiguous ({role} / {a['role_detail']})"] += 1
        return counter

    role_counter551 = count_original_roles(all_assoc551)
    role_counter7 = count_original_roles(all_assoc7)

    # Bericht erstellen
    report = []
    report.append("=" * 60)
    report.append("PATENANALYSE GEDCOM 5.5.1 vs. GEDCOM 7.0")
    report.append("=" * 60)
    report.append("")

    report.append("Alle Assoziationen (vollständige Klassifikation):")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1:")
    report.append(f"    Erkannte Paten:      {class_counter551.get('godparent', 0)}")
    report.append(f"    Andere Rollen:       {class_counter551.get('other_role', 0)}")
    report.append(f"    Fehlende Rollen:     {class_counter551.get('missing_role', 0)}")
    report.append(f"    Nicht eindeutig:     {class_counter551.get('ambiguous', 0)}")
    report.append(f"    Gesamt:              {len(all_assoc551)}")
    report.append(f"  GEDCOM 7.0:")
    report.append(f"    Erkannte Paten:      {class_counter7.get('godparent', 0)}")
    report.append(f"    Andere Rollen:       {class_counter7.get('other_role', 0)}")
    report.append(f"    Fehlende Rollen:     {class_counter7.get('missing_role', 0)}")
    report.append(f"    Nicht eindeutig:     {class_counter7.get('ambiguous', 0)}")
    report.append(f"    Gesamt:              {len(all_assoc7)}")

    # Konsistenzprüfung
    sum551 = sum(class_counter551.get(k, 0) for k in ['godparent', 'other_role', 'missing_role', 'ambiguous'])
    sum7 = sum(class_counter7.get(k, 0) for k in ['godparent', 'other_role', 'missing_role', 'ambiguous'])
    report.append("")
    report.append("Konsistenzprüfung (Summe = Gesamtzahl):")
    report.append(f"  5.5.1: {sum551} == {len(all_assoc551)} -> {'OK' if sum551 == len(all_assoc551) else 'FEHLER!'}")
    report.append(f"  7.0:   {sum7} == {len(all_assoc7)} -> {'OK' if sum7 == len(all_assoc7) else 'FEHLER!'}")
    report.append("")

    report.append("Original-Rollen (Häufigkeiten):")
    report.append("-" * 40)
    report.append("  GEDCOM 5.5.1:")
    for role, count in sorted(role_counter551.items()):
        report.append(f"    {role}: {count}")
    report.append("  GEDCOM 7.0:")
    for role, count in sorted(role_counter7.items()):
        report.append(f"    {role}: {count}")
    report.append("")

    report.append("Strukturierte Patenverknüpfungen:")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1: {len(godparents551)} Verknüpfungen")
    report.append(f"  GEDCOM 7.0:   {len(godparents7)} Verknüpfungen")
    report.append(f"  Eindeutig in 5.5.1: {len(set551)}")
    report.append(f"  Eindeutig in 7.0:   {len(set7)}")
    report.append(f"  Duplikate in 5.5.1: {len(duplicates551)}")
    report.append(f"  Duplikate in 7.0:   {len(duplicates7)}")
    report.append("")

    report.append("Ereigniskontext (5.5.1):")
    report.append("-" * 40)
    for event, count in sorted(event_counter551.items()):
        report.append(f"  {event}: {count}")
    report.append("")
    report.append("Ereigniskontext (7.0):")
    report.append("-" * 40)
    for event, count in sorted(event_counter7.items()):
        report.append(f"  {event}: {count}")
    report.append("")

    report.append("Übereinstimmung der Verknüpfungen (Person -> Pate -> Ereignis):")
    report.append("-" * 40)
    report.append(f"  In beiden Dateien:     {len(set551 & set7)}")
    report.append(f"  Nur in GEDCOM 5.5.1:   {len(nur_in_551)}")
    report.append(f"  Nur in GEDCOM 7.0:     {len(nur_in_7)}")

    if nur_in_551:
        report.append("")
        report.append("  Nur in GEDCOM 5.5.1:")
        for p, t, e in sorted(nur_in_551)[:20]:
            report.append(f"    {p} -> {t} ({e})")
    if nur_in_7:
        report.append("")
        report.append("  Nur in GEDCOM 7.0:")
        for p, t, e in sorted(nur_in_7)[:20]:
            report.append(f"    {p} -> {t} ({e})")

    report.append("")
    report.append("_GODP-Freitexte:")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1: {len(freetext551)} Freitexte")
    report.append(f"  GEDCOM 7.0:   {len(freetext7)} Freitexte")
    report.append(f"  Personen mit Freitext (5.5.1): {len(grouped_freetext551)}")
    report.append(f"  Personen mit Freitext (7.0):   {len(grouped_freetext7)}")
    report.append(f"  Freitext ohne strukturierte Verknüpfung (5.5.1): {len(freetext_only551)}")
    report.append(f"  Freitext ohne strukturierte Verknüpfung (7.0):   {len(freetext_only7)}")
    report.append(f"  Inhaltliche Unterschiede zwischen den Formaten: {len(freetext_unterschiede)}")

    if freetext_unterschiede:
        report.append("")
        report.append("  Unterschiede in _GODP-Freitexten:")
        for p, list551, list7 in freetext_unterschiede[:10]:
            report.append(f"    {p}:")
            report.append(f"      5.5.1: {list551}")
            report.append(f"      7.0:   {list7}")

    report.append("")
    report.append("Detaillierter _GODP-Freitext-Vergleich:")
    report.append("-" * 40)
    report.append(f"  Gesamtzahl Personen mit Freitext: {len(freetext_details['freetexts'])}")
    report.append(f"  Unterschiede zwischen Formaten: {len(freetext_details['unterschiede'])}")
    report.append(f"  Fälle ohne strukturierte Verknüpfung: {len(freetext_details['ohne_struktur'])}")
    report.append("")

    if freetext_details['unterschiede']:
        report.append("  Unterschiede im Detail:")
        for diff in freetext_details['unterschiede']:
            report.append(f"    {diff['person']}:")
            report.append(f"      5.5.1: {diff['551']}")
            report.append(f"      7.0:   {diff['7']}")
    else:
        report.append("  Keine inhaltlichen Unterschiede zwischen den Formaten.")
    report.append("")

    if freetext_details['ohne_struktur']:
        report.append("  Fälle ohne strukturierte Patenverknüpfung:")
        for fall in freetext_details['ohne_struktur']:
            report.append(f"    {fall['person']}:")
            for text in fall['text_551']:
                report.append(f"      Freitext: {text}")
    report.append("")

    report.append("Referenzprüfung für ALLE Assoziationen (Zielpersonen müssen INDI sein):")
    report.append("-" * 40)
    report.append(f"  GEDCOM 5.5.1: {len(invalid_refs551)} ungültige Referenzen")
    report.append(f"  GEDCOM 7.0:   {len(invalid_refs7)} ungültige Referenzen")

    if invalid_refs551:
        report.append("  Details (5.5.1):")
        for p, t, e, c in invalid_refs551[:10]:
            report.append(f"    {p} -> {t} ({e}, {c})")
    if invalid_refs7:
        report.append("  Details (7.0):")
        for p, t, e, c in invalid_refs7[:10]:
            report.append(f"    {p} -> {t} ({e}, {c})")

    report.append("")
    report.append("Hinweis:")
    report.append("  _GODP-Freitexte werden separat erfasst und nicht automatisch")
    report.append("  als Personenverknüpfungen interpretiert.")
    report.append("  Duplikate werden nur gemeldet, nicht verworfen.")
    report.append("  Unbekannte Rollen werden nicht als Paten gewertet, aber")
    report.append("  hier gesondert aufgeführt.")

    # Bericht speichern
    reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, 'paten_vergleich.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))

    # Freitext-Listen exportieren (beide Formate)
    freetext_list_551 = os.path.join(reports_dir, 'freetext_liste_551.txt')
    freetext_list_7 = os.path.join(reports_dir, 'freetext_liste_7.txt')
    export_freetext_list(freetext551, structured_targets551, freetext_list_551, "GEDCOM 5.5.1")
    export_freetext_list(freetext7, structured_targets7, freetext_list_7, "GEDCOM 7.0")

    # Detailanalyse exportieren
    freetext_details_path = os.path.join(reports_dir, 'freetext_details.txt')
    with open(freetext_details_path, 'w', encoding='utf-8') as f:
        f.write("DETAILANALYSE _GODP-FREITEXTE\n")
        f.write("=" * 60 + "\n\n")
        
        f.write(f"Personen mit Freitext: {len(freetext_details['freetexts'])}\n")
        f.write(f"Unterschiede: {len(freetext_details['unterschiede'])}\n")
        f.write(f"Ohne strukturierte Verknüpfung: {len(freetext_details['ohne_struktur'])}\n\n")
        
        f.write("ALLE FREITEXTE:\n")
        f.write("-" * 40 + "\n")
        for freetext in freetext_details['freetexts']:
            f.write(f"\n{freetext['person']}:\n")
            f.write(f"  5.5.1: {freetext['text_551']}\n")
            f.write(f"  7.0:   {freetext['text_7']}\n")
            f.write(f"  Struktur 5.5.1: {'Ja' if freetext['hat_struktur_551'] else 'Nein'}\n")
            f.write(f"  Struktur 7.0:   {'Ja' if freetext['hat_struktur_7'] else 'Nein'}\n")
        
        f.write("\n\nFÄLLE OHNE STRUKTURIERTE VERKNÜPFUNG:\n")
        f.write("-" * 40 + "\n")
        for fall in freetext_details['ohne_struktur']:
            f.write(f"\n{fall['person']}:\n")
            for text in fall['text_551']:
                f.write(f"  {text}\n")

    # Auf Konsole ausgeben
    print('\n'.join(report))
    print(f"\nBericht gespeichert unter: {report_path}")
    print(f"Freitext-Liste (5.5.1) gespeichert unter: {freetext_list_551}")
    print(f"Freitext-Liste (7.0) gespeichert unter: {freetext_list_7}")
    print(f"Detailanalyse gespeichert unter: {freetext_details_path}")


if __name__ == '__main__':
    main()
    