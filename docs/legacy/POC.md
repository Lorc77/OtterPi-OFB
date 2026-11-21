> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Proof of Concept und technische Untersuchungen

## Status

Dieses Dokument beschreibt die **durchgeführten** technischen Untersuchungen.

Der Begriff POC bedeutet hier nicht zwingend eine fertige Software.

Vielmehr ging es darum, die technischen Annahmen des Konzeptes anhand realer Daten und existierender Werkzeuge zu überprüfen.

Die Datenanalyse der echten GEDCOM-Datei ist abgeschlossen. Der GEDCOM-Parser und -Importer sind implementiert (131/131 Tests bestanden).

---

# 1. Wichtigster POC

Der wichtigste technische Versuch war:

> Einen realen Ahnenblatt-OFB-Datenbestand in verschiedenen Exportformaten untersuchen.

Insbesondere:

```text
Ahnenblatt
   │
   ├── GEDCOM
   │
   └── XML / GedML
```

Die Ergebnisse wurden verglichen. GEDCOM 5.5.1 ist als primäres Importformat entschieden.

---

# 2. Warum reale Daten wichtig sind

Theoretische Aussagen über Exportformate reichen für dieses Projekt nicht aus.

Entscheidend ist, welche Informationen im tatsächlichen OFB-Datenbestand vorkommen.

Beispielsweise können relevant sein:

- Personen
- Familien
- Mehrfachheiraten
- Halbgeschwister
- unbekannte Eltern
- Namensvarianten
- Orte
- Ereignisse
- Quellen
- Medien
- Notizen
- Datenschutzinformationen

---

# 3. Exportvergleich

Die Vergleichsmatrix:

| Information | Ahnenblatt | GEDCOM 5.5.1 | XML | benötigt? | öffentlich? |
|---|---|---|---|---|---|
| Person | vorhanden | vorhanden | vorhanden | ja | ja |
| Geburtsdaten | vorhanden | vorhanden | vorhanden | ja | abhängig |
| Sterbedaten | vorhanden | vorhanden | vorhanden | ja | abhängig |
| Eltern | vorhanden | vorhanden | vorhanden | ja | ja |
| Partner | vorhanden | vorhanden | vorhanden | ja | ja |
| Kinder | vorhanden | vorhanden | vorhanden | ja | ja |
| Quellen | vorhanden | vorhanden | vorhanden | ja | abhängig |
| Orte | vorhanden | vorhanden | vorhanden | ja | abhängig |
| Medien | vorhanden | vorhanden | vorhanden | später | abhängig |
| Notizen | vorhanden | vorhanden | vorhanden | optional | meist nein |
| lebende Personen | vorhanden | vorhanden | vorhanden | ja | geschützt |

Die Ergebnisse sind eingetragen. GEDCOM 5.5.1 ist als primäres Importformat entschieden.

---

# 4. POC: GEDCOM

Untersucht:

- Welche Personen werden exportiert? → 547
- Welche Familienbeziehungen bleiben erhalten? → 148 Familien, alle Referenzen gültig
- Wie werden Quellen dargestellt? → 19 Quellen, 1571 Quellenzuordnungen
- Wie werden Orte dargestellt? → 23 Orte, 907 PLAC-Knoten mit _LOC
- Wie werden Ereignisse dargestellt? → 1522 Ereignisse
- Wie werden Namensvarianten dargestellt? → 814 NAME-Knoten, 267 TYPE
- Wie werden Medien referenziert? → nicht in der Datei
- Wie werden Datenschutzinformationen behandelt? → in RawData
- Wie werden unbekannte Angaben dargestellt? → 8 unbekannte Tags, in RawData
- Wie werden komplexe Familienstrukturen abgebildet? → 166 _ASSO, 39 _GODP

---

# 5. POC: XML / GedML

Untersucht:

- Personen → identisch mit GEDCOM
- Familien → identisch mit GEDCOM
- Beziehungen → identisch mit GEDCOM
- Quellen → identisch mit GEDCOM
- Orte → identisch mit GEDCOM
- Ereignisse → identisch mit GEDCOM
- Medien → identisch mit GEDCOM
- Namensvarianten → identisch mit GEDCOM
- interne Informationen → identisch mit GEDCOM
- Datenschutzinformationen → identisch mit GEDCOM

Ergebnis:

> XML/GedML bietet keine zusätzlichen Informationen, die für die Präsentation relevant sind. GEDCOM 5.5.1 ist ausreichend.

---

# 6. POC: Topola

Topola soll mit einem realen beziehungsweise repräsentativen GEDCOM-Bestand getestet werden.

Teststufen:

```text
500 Personen
     ↓
2.000 Personen
     ↓
5.000 Personen
     ↓
15.000 Personen
```

Dabei sind nicht nur Geschwindigkeit und Speicherverbrauch interessant.

Auch wichtig:

- Darstellung komplexer Familien
- Mehrfachheiraten
- Halbgeschwister
- unbekannte Eltern
- große Familien
- Partnerfamilien
- Navigation
- Zoom
- mobile Nutzung
- Integration in die eigene Anwendung

---

# 7. POC: 3D

Treemich soll zunächst experimentell untersucht werden.

Dabei ist insbesondere wichtig:

- Wie viele Personen können sinnvoll dargestellt werden?
- Wie gut funktioniert lokales Ein-/Ausblenden?
- Wie werden Ehepartner dargestellt?
- Wie werden Geschwister dargestellt?
- Wie werden Partnerfamilien dargestellt?
- Wie gut funktioniert Navigation?
- Wie performant ist die Darstellung?
- Wie gut funktioniert das mit echten genealogischen Daten?

---

# 8. POC: Alternativen für 3D

Falls Treemich nicht geeignet ist, sollen weitere Kandidaten untersucht werden.

Bereits als Referenzen betrachtet:

- Clanview
- Progeny 3D Family Tree
- Blood Lines
- eigener Viewer

Dabei geht es zunächst nicht darum, möglichst viele Werkzeuge einzubauen.

Es soll vielmehr herausgefunden werden, ob eine bestehende Lösung den tatsächlichen Anforderungen genügt.

---

# 9. POC: eigenes Datenmodell

Das Datenmodell ist in `src/models/` implementiert.

Die zentralen Objekte sind:

```text
Person
├── id
├── names
├── sex
├── events
├── families
├── child_in
├── religion
├── notes
└── raw

Family
├── id
├── type
├── partners
├── children
├── marriage
├── events
├── notes
└── raw

Event
├── id
├── type
├── value
├── date
├── place
├── address
├── age
├── participants
├── families
├── causes
├── notes
└── raw

Source
├── id
├── title
├── abbreviation
├── author
├── publication
└── raw

SourceCitation
├── source_id
├── target_type
├── target_id
├── page
├── quality
├── text
└── note

Place
├── id
├── name
├── latitude
├── longitude
├── postal_code
├── state
├── country
├── gov_id
├── notes
└── raw

Relation
├── id
├── type
├── person_id
├── related_person_id
├── event_id
├── role_original
├── note
├── is_structured
└── raw

RawData
├── source_format
├── original_id
├── nodes
└── warnings

OFBData
├── persons
├── families
├── events
├── sources
├── places
├── relations
└── citations
```

Das Modell ist abgeschlossen (83/83 Unit-Tests bestanden).

---

# 10. POC: Datenschutz

Der Exportprozess muss überprüfen können, welche Informationen veröffentlicht werden dürfen.

Testfall:

```text
Ahnenblatt
   │
   ▼
vollständiger Export
   │
   ▼
Datenschutz-/Public-Filter
   │
   ▼
öffentliche Daten
```

Zu prüfen:

- lebende Personen
- jüngere Personen
- private Notizen
- interne Quellen
- private Medien
- interne Kennzeichnungen

---

# 11. POC: statische Veröffentlichung

Ein sehr interessanter technischer Versuch ist eine vollständig statische Veröffentlichung.

Beispiel:

```text
Ahnenblatt
    ↓
Export
    ↓
Konverter
    ↓
public/
    ↓
statische Webanwendung
    ↓
nginx
```

Ziel:

Keine laufende genealogische Datenbank auf dem öffentlichen otterpi.

---

# 12. POC: Performance

Die relevante Frage ist nicht ausschließlich:

> „Kann der otterpi 15.000 Personen speichern?“

Das wird voraussichtlich kein wesentliches Problem darstellen.

Interessanter sind:

- Suchgeschwindigkeit
- Ladezeit
- Datenpaketgröße
- Rendering
- 2D-Visualisierung
- 3D-Visualisierung
- Browser-Speicher
- mobile Geräte

---

# 13. POC: lokale Exploration

Ein zentraler Test soll die lokale Darstellung eines genealogischen Ausschnitts sein.

Beispielsweise:

```text
Ausgangspunkt:
Johann Müller

Darstellung:
├── Eltern
├── Geschwister
├── Partner
├── Kinder
└── Partnerfamilien
```

Danach kann der Benutzer einen Zweig erweitern.

Die Frage lautet:

> Wie groß darf der sichtbare Graph werden, bevor die Darstellung unübersichtlich oder technisch problematisch wird?

---

# 14. POC: Quellen

Quellen müssen nicht nur importiert, sondern auch sinnvoll dargestellt werden.

Test:

```text
Person
   │
   └── Quelle
          │
          ├── Titel
          ├── Datum
          ├── Seite
          └── öffentliche Zusatzinformation
```

Dabei muss zwischen internen und öffentlichen Quelleninformationen unterschieden werden.

---

# 15. POC: Medien

Medien gehören zunächst nicht zum Kern-POC.

Später soll untersucht werden:

- Foto
- Scan
- Dokument
- PDF
- Bilddatei
- Dateigröße
- Thumbnail
- Rechte / Datenschutz
- Speicherort

---

# 16. POC: privater Datenbestand

Der private Familienstammbaum ist zunächst kein eigener Entwicklungszweig.

Er soll erst relevant werden, wenn die gemeinsame Präsentationsengine ausreichend stabil ist.

Dann soll überprüft werden:

```text
Ahnenblatt
    │
    ▼
Private Exportpipeline
    │
    ▼
Private Daten
    │
    ▼
gleiche Präsentationsengine
    │
    ▼
geschützte Anwendung
```

---

# 17. POC-Ergebnis

Die Analyse hat geklärt:

1. Welcher Ahnenblatt-Export ist die beste Grundlage? → GEDCOM 5.5.1
2. Welche Informationen gehen beim Export verloren? → keine (identisch mit GEDCOM 7.0)
3. Welches eigene Publikationsformat wird benötigt? → implementiert in `src/models/`
4. Welche Daten müssen öffentlich gefiltert werden? → noch offen (Datenschutzfilter)
5. Wie groß werden die erzeugten Daten? → 380 KB GEDCOM, JSON-Ausgabe noch offen
6. Wie funktioniert die Suche? → noch offen (Weboberfläche)
7. Wie funktioniert die 2D-Darstellung? → noch offen (Topola)
8. Welche 3D-Lösung ist realistisch? → noch offen (Treemich)
9. Welche Architektur benötigt der otterpi? → teilweise implementiert
10. Welche Teile sollten selbst entwickelt werden? → Parser, Importer, Datenmodell

---

# 18. POC abgeschlossen

Der POC ist abgeschlossen. Die Produktentwicklung hat begonnen.

Der Weg war:

```text
echte Daten
    ↓
Export analysieren
    ↓
Datenmodell verstehen
    ↓
Datenmodell implementieren
    ↓
Parser und Importer implementieren
    ↓
Visualisierung testen (noch offen)
    ↓
Weboberfläche implementieren (noch offen)
```

---

# 19. Aktueller POC-Status

| Untersuchung | Status |
|---|---|
| Konzept erarbeitet | erledigt |
| Ahnenblatt als Master definiert | erledigt |
| GEDCOM 5.5.1 als primäres Importformat | entschieden |
| XML/GedML | zurückgestellt |
| eigenes Publikationsformat | implementiert (`src/models/`) |
| GEDCOM-Parser | implementiert (29/29 Tests) |
| GEDCOM-Importer | implementiert (19/19 Tests) |
| Integrationstests | bestanden (48/48 Tests) |
| Topola als 2D-Kandidat | betrachtet |
| Treemich als 3D-Kandidat | betrachtet |
| Datenschutzpipeline | konzeptionell |
| statische Veröffentlichung | konzeptionell |
| echter Exportvergleich | abgeschlossen |
| Performance mit 15.000 Personen | offen |
| finale Architektur | teilweise implementiert |

---

# 20. Nächster technischer Meilenstein

Der Meilenstein ist erreicht:

> **Ein kleiner echter Ahnenblatt-OFB-Export wurde analysiert und GEDCOM und XML direkt miteinander verglichen.**

Die Datenarchitektur ist implementiert. Der nächste Meilenstein ist die Weboberfläche.

---

## 21. Ergebnisse der Datenanalyse

### 21.1 GEDCOM 5.5.1 vs. GEDCOM 7.0

**Ergebnis:** Inhaltlich weitgehend identisch. Unterschiede in Syntax und Tag-Bezeichnungen.

### 21.2 XML/GedML

**Ergebnis:** Für den produktiven Import zurückgestellt. Probleme bei Quellen, Koordinaten und Namensvarianten.

### 21.3 Patenverknüpfungen

**Ergebnis (validiert):**
- 166 strukturierte Patenverknüpfungen in beiden Formaten
- 166 übereinstimmende Verknüpfungen (Person -> Pate -> Ereignis)
- Keine Duplikate
- Keine ungültigen Zielpersonen
- 39 _GODP-Freitexte in beiden Formaten, inhaltlich identisch
- 35 Freitexte ohne strukturierte Verknüpfung (separate Auswertung erforderlich)

### 21.4 Referenzprüfung

**Ergebnis (validiert):**
- 3927 Referenzen in beiden Formaten
- Alle Referenzen gültig (keine ungültigen Ziel-IDs)
- Keine Gegenreferenz-Warnungen
- Keine doppelten IDs
- Einziger Unterschied: `_ASSO` in 5.5.1 vs. `ASSO` in 7.0 (erwartete Formatänderung)

## 21.5 Formatentscheidung

**GEDCOM 5.5.1** wird als primäres Importformat für OtterPi-OFB verwendet.

Die Entscheidung basiert auf:
- Identischen Inhalten zwischen 5.5.1 und 7.0 (alle Prüfungen bestanden)
- Viewer-Kompatibilität (Topola, Treemich, Family Plot)
- Geringerer Implementierungsaufwand (ein Parser statt zwei)
- GEDCOM 7.0 bleibt als spätere Erweiterung offen
