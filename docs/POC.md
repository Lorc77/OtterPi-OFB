# Proof of Concept und technische Untersuchungen

## Status

Dieses Dokument beschreibt die bisher bekannten beziehungsweise geplanten technischen Untersuchungen.

Der Begriff POC bedeutet hier zunächst nicht zwingend eine fertige Software.

Vielmehr geht es darum, die technischen Annahmen des Konzeptes anhand realer Daten und existierender Werkzeuge zu überprüfen.

---

# 1. Wichtigster POC

Der wichtigste bisher identifizierte technische Versuch ist:

> Einen realen Ahnenblatt-OFB-Datenbestand in verschiedenen Exportformaten untersuchen.

Insbesondere:

```text
Ahnenblatt
   │
   ├── GEDCOM
   │
   └── XML / GedML
```

Danach sollen die Ergebnisse verglichen werden.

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

Eine spätere Vergleichsmatrix soll ungefähr so aussehen:

| Information | Ahnenblatt | GEDCOM | XML | benötigt? | öffentlich? |
|---|---|---|---|---|---|
| Person | vorhanden | zu prüfen | zu prüfen | ja | ja |
| Geburtsdaten | vorhanden | zu prüfen | zu prüfen | ja | abhängig |
| Sterbedaten | vorhanden | zu prüfen | zu prüfen | ja | abhängig |
| Eltern | vorhanden | zu prüfen | zu prüfen | ja | ja |
| Partner | vorhanden | zu prüfen | zu prüfen | ja | ja |
| Kinder | vorhanden | zu prüfen | zu prüfen | ja | ja |
| Quellen | vorhanden | zu prüfen | zu prüfen | ja | abhängig |
| Orte | vorhanden | zu prüfen | zu prüfen | ja | abhängig |
| Medien | vorhanden | zu prüfen | zu prüfen | später | abhängig |
| Notizen | vorhanden | zu prüfen | zu prüfen | optional | meist nein |
| lebende Personen | vorhanden | zu prüfen | zu prüfen | ja | geschützt |

Die tatsächlichen Ergebnisse sollen erst nach dem Export eingetragen werden.

---

# 4. POC: GEDCOM

Zu untersuchen:

- Welche Personen werden exportiert?
- Welche Familienbeziehungen bleiben erhalten?
- Wie werden Quellen dargestellt?
- Wie werden Orte dargestellt?
- Wie werden Ereignisse dargestellt?
- Wie werden Namensvarianten dargestellt?
- Wie werden Medien referenziert?
- Wie werden Datenschutzinformationen behandelt?
- Wie werden unbekannte Angaben dargestellt?
- Wie werden komplexe Familienstrukturen abgebildet?

---

# 5. POC: XML / GedML

Analog zum GEDCOM-Test soll untersucht werden:

- Personen
- Familien
- Beziehungen
- Quellen
- Orte
- Ereignisse
- Medien
- Namensvarianten
- interne Informationen
- Datenschutzinformationen

Zusätzlich:

> Enthält XML Informationen, die im GEDCOM-Export nicht oder nur schlechter verfügbar sind?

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

Nach dem Exportvergleich soll ein minimales Datenmodell entwickelt werden.

Beispielsweise:

```text
Person
├── id
├── name
├── birth
├── death
├── places
├── parents
├── partners
├── children
├── occupations
└── sources

Family
├── id
├── partners
├── children
└── sources

Place
├── id
├── name
└── coordinates (optional)

Source
├── id
├── title
└── public_information

Event
├── id
├── type
├── date
├── place
└── participants
```

Dies ist ausdrücklich nur ein Denkmodell.

Das tatsächliche Modell soll aus den realen Daten abgeleitet werden.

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

# 17. POC-Ergebnis, das wir erreichen wollen

Am Ende der Analyse sollte klar sein:

1. Welcher Ahnenblatt-Export ist die beste Grundlage?
2. Welche Informationen gehen beim Export verloren?
3. Welches eigene Publikationsformat wird benötigt?
4. Welche Daten müssen öffentlich gefiltert werden?
5. Wie groß werden die erzeugten Daten?
6. Wie funktioniert die Suche?
7. Wie funktioniert die 2D-Darstellung?
8. Welche 3D-Lösung ist realistisch?
9. Welche Architektur benötigt der otterpi?
10. Welche Teile sollten selbst entwickelt werden?

---

# 18. Noch kein Produktionscode

Der POC soll bewusst vor der eigentlichen Produktentwicklung stattfinden.

Nicht sinnvoll wäre derzeit:

```text
Framework auswählen
      ↓
komplette Web-App bauen
      ↓
später feststellen:
Datenmodell passt nicht
```

Sinnvoller:

```text
echte Daten
    ↓
Export analysieren
    ↓
Datenmodell verstehen
    ↓
Visualisierung testen
    ↓
Architektur festlegen
    ↓
erst dann implementieren
```

---

# 19. Aktueller POC-Status

| Untersuchung | Status |
|---|---|
| Konzept erarbeitet | erledigt |
| Ahnenblatt als Master definiert | erledigt |
| GEDCOM als Kandidat identifiziert | offen zu testen |
| XML/GedML als Kandidat identifiziert | offen zu testen |
| eigenes Publikationsformat | konzeptionell |
| Topola als 2D-Kandidat | betrachtet |
| Treemich als 3D-Kandidat | betrachtet |
| Datenschutzpipeline | konzeptionell |
| statische Veröffentlichung | konzeptionell |
| echter Exportvergleich | nächster wichtiger Schritt |
| Performance mit 15.000 Personen | offen |
| finale Architektur | bewusst noch offen |

---

# 20. Nächster technischer Meilenstein

Der nächste sinnvolle Meilenstein lautet:

> **Einen kleinen echten Ahnenblatt-OFB-Export analysieren und GEDCOM und XML direkt miteinander vergleichen.**

Erst danach sollte die endgültige Datenarchitektur konzipiert werden.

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
