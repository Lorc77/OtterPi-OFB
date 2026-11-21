> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Konzept – Digitales Ortsfamilienbuch

## 1. Zweck dieses Dokuments

Dieses Dokument beschreibt das bisher erarbeitete fachliche Konzept für ein digitales Ortsfamilienbuch (OFB).

Es handelt sich bewusst noch nicht um eine vollständige technische Spezifikation.

Insbesondere werden hier keine Implementierungsdetails als fest beschlossen dargestellt, wenn sie bisher lediglich als Möglichkeit diskutiert wurden.

Das Konzept soll zunächst festhalten:

- welches Problem gelöst werden soll,
- wie das System genutzt werden soll,
- welche Daten vorhanden sind,
- welche Daten veröffentlicht werden dürfen,
- welche Formen der Exploration vorgesehen sind,
- welche Erweiterungen langfristig denkbar sind.

---

# 2. Grundidee

Das Ortsfamilienbuch soll die Geschichte der Familien eines Ortes beziehungsweise eines regional abgegrenzten genealogischen Bestands über mehrere Jahrhunderte digital erfahrbar machen.

Der Ausgangspunkt ist nicht die Frage:

> „Wer sind meine Vorfahren?“

sondern:

> „Welche Menschen und Familien lebten über mehrere Jahrhunderte an diesem Ort und wie hängen sie miteinander zusammen?“

Damit entsteht kein einzelner Stammbaum, sondern ein genealogisches Netzwerk.

---

# 3. Erwartete Größenordnung

Der Zielbestand liegt derzeit ungefähr bei:

- 15.000 Personen
- circa 400 Jahre

Die tatsächliche Größe kann später davon abweichen.

Die Datenmenge selbst ist voraussichtlich technisch gut beherrschbar.

Die größere Herausforderung liegt in der Darstellung komplexer Beziehungen.

---

# 4. Genealogisches Netzwerk

### 4.1 Familiennetzwerk

Eine Person kann mit zahlreichen anderen Personen verbunden sein.

Beispiel:

```text
Person
├── Eltern
├── Geschwister
├── Partner
├── Kinder
├── Schwiegereltern
├── Schwager / Schwägerinnen
├── Neffen / Nichten
└── weitere verwandte Familien
```

Eine klassische Stammtafel bildet nur einen Teil dieser Beziehungen sinnvoll ab.

Deshalb soll das System verschiedene Betrachtungsebenen anbieten.

### 4.2 Patennetzwerk (neues Feature)

Zusätzlich zum klassischen Familiennetzwerk soll ein **Patennetzwerk** dargestellt werden können.

**Ziel:** Soziale Beziehungen im historischen Ort sichtbar machen, die nicht auf Blutsverwandtschaft beruhen.

**Beispiele für Patenbeziehungen:**
- Person A ist Pate von Person B
- Person A ist Patin von Person C

**Darstellung:**
- Getaufte Personen und ihre Paten bzw. Patinnen
- Auch außerhalb der Verwandtschaft
- Ermöglicht die Untersuchung von Überschneidungen zwischen Familien- und Patennetzwerk

**Technische Anforderung:**
- Patenbeziehungen müssen als eigenständige Beziehungen im internen Datenmodell gespeichert werden
- Sie dürfen nicht nur als Notiz oder Freitext vorliegen

**Zwei Arten von Patenbeziehungen:**

1. **Strukturiert (`_ASSO`):** Der Pate ist im Datensatz vorhanden und wird über `Relation(type=GODPARENT, is_structured=True)` verknüpft.
2. **Freitext (`_GODP`):** Der Pate ist **noch nicht** im Datensatz vorhanden (oder es ist eine Information). Er wird als `Relation(type=GODPARENT, is_structured=False)` mit `note` gespeichert.

**Wichtig:** Wenn eine Person später im Datensatz angelegt wird, kann `_GODP` durch `_ASSO` ersetzt werden. Die 4 Fälle mit `_GODP` + `_ASSO` sind **komplementär**, nicht redundant.

---

# 5. Zielgruppe

Die Anwendung richtet sich primär an Besucher, die genealogische oder ortsgeschichtliche Informationen erkunden möchten.

Mögliche Nutzer sind:

- Nachkommen ortsansässiger Familien
- Familienforscher
- Genealogen
- Ortsgeschichtler
- Heimatforscher
- historisch interessierte Besucher
- Personen, die nach einem bestimmten Familiennamen suchen

Die öffentliche Anwendung ist nicht als Redaktionssystem gedacht.

---

# 6. Read-only-Prinzip

Die öffentliche Anwendung soll ausschließlich der Präsentation und Exploration dienen.

Besucher sollen:

- suchen,
- lesen,
- navigieren,
- Beziehungen untersuchen,
- Visualisierungen verwenden

können.

Besucher sollen nicht:

- Personen bearbeiten,
- Beziehungen ändern,
- Quellen verändern,
- Daten hinzufügen,
- Daten löschen.

Damit bleibt die redaktionelle Verantwortung außerhalb der Webanwendung.

---

# 7. Master-System

Das Master-System ist Ahnenblatt.

Dort werden die genealogischen Daten gepflegt.

Der Master kann wesentlich mehr Informationen enthalten als die öffentliche Anwendung.

Beispielsweise:

```text
Ahnenblatt-Master
│
├── öffentliche historische Daten
├── lebende Personen
├── vollständige Quellen
├── Forschungsnotizen
├── interne Bewertungen
├── ungeprüfte Forschung
├── private Medien
└── sonstige interne Informationen
```

Diese Informationen dürfen nicht automatisch vollständig veröffentlicht werden.

---

# 8. Veröffentlichung

Die Veröffentlichung soll über einen kontrollierten Export erfolgen.

Grundprinzip:

```text
                AHNENBLATT
                    │
                    │ Master
                    ▼
             redaktionelle Auswahl
                    │
                    ▼
              Datenschutzfilter
                    │
                    ▼
               PUBLIC EXPORT
                    │
                    ▼
              Publikationsdaten
                    │
                    ▼
                Webanwendung
```

Die Webanwendung besitzt damit keinen direkten Zugriff auf die vollständige Masterdatei.

---

# 9. Öffentlicher Datenbestand

Der öffentliche Datenbestand kann beispielsweise Informationen über folgende Bereiche enthalten:

## Personen

- Name
- Namensvarianten
- Geburtsdaten
- Sterbedaten
- Berufe (als `Event(type=OCCUPATION)`)
- öffentliche Orte
- öffentliche Beziehungen

## Familien

- Ehepartner
- Eltern
- Kinder
- Familienbeziehungen

## Orte

- Geburtsorte
- Sterbeorte
- Wohnorte
- Heiratsorte
- weitere öffentliche Ortsbezüge

## Ereignisse

- Geburt
- Taufe
- Heirat
- Tod
- Begräbnis
- weitere veröffentlichbare Ereignisse

## Quellen

Nur die ausdrücklich freigegebenen Informationen.

## Medien

Langfristig eventuell ebenfalls nur freigegebene Medien.

---

# 10. Datenschutz

Datenschutz wird als Designprinzip betrachtet und nicht als nachträgliche Funktion.

Das gewünschte Modell lautet:

```text
MASTER
│
├── historische Daten
├── lebende Personen
├── interne Notizen
├── vollständige Quellen
├── Forschungsstand
└── private Medien

          │
          │ kontrollierter Export
          ▼

PUBLIC
│
├── veröffentlichbare Personen
├── öffentliche Ereignisse
├── öffentliche Quellen
└── freigegebene Medien
```

Es soll ausdrücklich vermieden werden, einfach „alles aus Ahnenblatt“ ins Web zu übertragen.

---

# 11. Suche

Die Suche ist eine zentrale Funktion.

Mögliche Suchkriterien:

- Vorname
- Nachname
- Namensvariante
- Zeitraum
- Ort
- Person
- Familie

Beispielsweise:

```text
Müller, Johann
```

führt zu einer Trefferliste.

Von dort gelangt der Besucher auf die entsprechende Personenseite.

---

# 12. Personenregister

Neben der direkten Suche ist ein Personenregister denkbar.

Beispielsweise:

```text
A
B
C
D
...
M
  Müller
  Muster
...
```

Bei einem größeren Bestand muss die Darstellung nicht zwingend alle Personen gleichzeitig im Browser rendern.

Pagination oder virtuelle Listen sind mögliche spätere technische Lösungen.

---

# 13. Familiennamen

Ein eigenes Familiennamenregister ist für ein Ortsfamilienbuch besonders interessant.

Beispielsweise:

```text
Familiennamen

A
B
C
D
...

M
  Müller
  Muster

S
  Schmidt
```

Von einem Namen könnte anschließend zu den zugehörigen Personen und Familien navigiert werden.

---

# 14. Ortsregister

Auch Orte besitzen für ein OFB einen besonderen Stellenwert.

Ein mögliches Modell:

```text
Musterort
├── Müller
├── Schmidt
├── Weber
└── Fischer
```

Später könnte daraus zusätzlich eine Kartenansicht entstehen.

Eine Karte ist jedoch kein Bestandteil der ersten Entwicklungsphase.

---

# 15. Zeitachse

Die zeitliche Dimension über mehrere Jahrhunderte bietet eine interessante zusätzliche Explorationsmöglichkeit.

Beispielsweise:

```text
1600 ───── 1700 ───── 1800 ───── 1900 ───── 2000
  │          │          │          │          │
 Familien   ...        ...        ...        ...
```

Mögliche spätere Funktionen:

- Familien nach Zeitraum
- Personen nach Zeitraum
- Ereignisse
- Ortsentwicklung
- Familienzweige

---

# 16. Personenseite

Die Personenseite ist vermutlich die wichtigste Detailansicht.

Beispiel:

```text
Johann Müller
1842–1911

Geboren:
Musterort, 12.04.1842

Gestorben:
Musterort, 08.11.1911

Beruf:
Pfarrer (aus Event(type=OCCUPATION))

Ehe:
Maria Schmidt
1847–1920

Eltern
├── Friedrich Müller
└── Anna Weber

Kinder
├── Wilhelm Müller
├── Karl Müller
└── Elisabeth Müller
```

Von dort aus soll die Navigation in alle relevanten Richtungen möglich sein.

---

# 17. Familienansicht

Neben der Einzelperson ist eine Familie als eigene Betrachtungsebene sinnvoll.

Beispielsweise:

```text
Friedrich Müller ── Anna Weber
          │
    ┌─────┼─────┐
    │     │     │
 Wilhelm Karl Elisabeth
```

Die Familienansicht muss später mit komplexeren Familienkonstellationen umgehen können.

---

# 18. 2D-Stammbaum

Eine klassische genealogische Darstellung bleibt ein wesentlicher Bestandteil des Projektes.

Aktueller Hauptkandidat:

**Topola**

Die bisherige Bewertung liegt bei ungefähr:

**9/10**

Die endgültige Entscheidung ist jedoch noch nicht getroffen.

---

# 19. 3D-Familiennetz

Die 3D-Darstellung soll nicht als Ersatz für den klassischen Stammbaum verstanden werden.

Sie soll eine zusätzliche Perspektive auf komplexe Beziehungen liefern.

Beispielsweise:

```text
                         Ausgangsperson
                               │
             ┌─────────────────┼─────────────────┐
             │                 │                 │
           Eltern            Partner         Geschwister
             │                 │                 │
        Großeltern          Kinder          Partnerfamilien
```

Die Darstellung soll möglichst lokal und interaktiv aufgebaut sein.

---

# 20. Fokus statt Vollansicht

Eine vollständige Darstellung von 15.000 Personen gleichzeitig ist fachlich wenig sinnvoll.

Das Ziel soll deshalb sein:

```text
15.000 Personen
       │
       ▼
Ausgangspunkt
       │
       ▼
lokaler Beziehungsraum
       │
       ▼
Benutzer erweitert
       │
       ▼
weitere Beziehungen
```

Mögliche Filter:

- Ausgangsperson
- direkte Familie
- eine Generation
- zwei Generationen
- Vorfahren
- Nachfahren
- Partnerfamilien
- väterlicher Zweig
- mütterlicher Zweig

---

# 21. Quellen

Quellen sollen Bestandteil der öffentlichen Darstellung sein, sofern sie freigegeben werden.

Beispiel:

```text
Quellen

[1] Kirchenbuch Musterort
    Taufen 1842
    Seite 123

[2] Ortsfamilienbuch Musterort
    Band II, Familie 384
```

Interne Quelleninformationen müssen von öffentlichen Informationen getrennt werden können.

---

# 22. Medien

Fotos, Dokumente und Scans sind langfristig denkbar.

Sie gehören jedoch nicht zwingend zur ersten Version.

Der Grund:

Die genealogischen Kerndaten sind vergleichsweise klein.

Medien können dagegen sehr schnell große Mengen an Speicher benötigen.

Deshalb sollte ein späteres Datenmodell Medien logisch von den genealogischen Kerndaten trennen.

---

# 23. Private Nutzung

Langfristig soll dieselbe technische Grundlage für einen privaten Familienstammbaum genutzt werden können.

Dafür sind zwei getrennte Datenbestände vorgesehen:

```text
Genealogy Platform
│
├── OFB
│   └── PUBLIC
│
└── Familie
    └── PRIVATE
```

Beide Datenbestände bleiben logisch getrennt.

---

# 24. Privater Datenbestand

Der private Bestand kann wesentlich umfangreicher sein.

Mögliche Inhalte:

- vollständige Quellen
- Forschungsnotizen
- Fotos
- Dokumente
- Briefe
- Scans
- Familiengeschichten
- ungeprüfte Forschungsergebnisse
- Informationen zu lebenden Personen
- interne Anmerkungen

Langfristig könnte daraus ein digitales Familienarchiv entstehen.

---

# 25. Gemeinsame Präsentationslogik

Die langfristige Idee besteht darin, eine gemeinsame Präsentationsengine zu entwickeln.

```text
                 gemeinsames Datenmodell
                         │
              ┌──────────┴──────────┐
              │                     │
              ▼                     ▼
             OFB                 Familie
           PUBLIC                PRIVATE
              │                     │
              └──────────┬──────────┘
                         ▼
                Präsentationsengine
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
         Suche          Person       Familie
                         │
                ┌────────┴────────┐
                ▼                 ▼
               2D                3D
```

Die Präsentationslogik soll möglichst unabhängig vom konkreten Datenbestand sein.

---

# 26. Sicherheitsprinzip der privaten Daten

Die öffentliche Anwendung soll idealerweise überhaupt keinen Zugriff auf private Daten erhalten.

Das gewünschte Prinzip:

```text
                         otterpi
                            │
              ┌─────────────┴─────────────┐
              │                           │
              ▼                           ▼
        PUBLIC-BEREICH              PRIVATE-BEREICH
              │                           │
          OFB-Daten                 Familien-Daten
              │                           │
          Internet                  LAN / VPN
```

Ob beide Bereiche später tatsächlich auf demselben Raspberry Pi laufen, ist eine Implementierungsfrage.

Das Prinzip der logischen Trennung bleibt unabhängig davon bestehen.

---

# 27. Sicherheitsmodell des öffentlichen Systems

Der öffentliche Dienst soll möglichst wenig Angriffsfläche besitzen.

Bevorzugtes Zielbild:

```text
Internet
   │
   ▼
HTTPS
   │
   ▼
nginx
   │
   ▼
statische Anwendung
   │
   ▼
öffentliche Daten
```

Nicht erforderlich sind zunächst:

- Benutzerkonten
- Schreibzugriffe
- öffentliche API für Änderungen
- CMS
- Online-Redaktion
- Datenbankadministration

---

# 28. otterpi als Publikationsserver

Der Raspberry Pi soll primär die Veröffentlichung übernehmen.

Die eigentliche genealogische Datenpflege findet außerhalb des Pi statt.

Das hat mehrere Vorteile:

- geringe Schreiblast
- einfache Sicherung
- geringe Komplexität
- geringe Angriffsfläche
- klare Trennung zwischen Redaktion und Veröffentlichung

Der Publish-Vorgang kann grundsätzlich so aussehen:

```text
Ahnenblatt
    ↓
Export
    ↓
Aufbereitung
    ↓
lokaler Test
    ↓
Deployment
    ↓
otterpi
```

---

# 29. Versionierte Veröffentlichungen

Öffentliche Datenstände sollen langfristig versionierbar sein.

Beispiel:

```text
OFB v0.1 – Prototyp
OFB v0.2 – Testbestand
OFB v0.3 – 5.000 Personen
OFB v1.0 – erste öffentliche Veröffentlichung
OFB v1.1 – Datenupdate
OFB v1.2 – Datenupdate
```

Auf der Webseite könnte zusätzlich stehen:

```text
Datenstand: März 2027
15.247 Personen
5.821 Familien
```

---

# 30. Langfristiges Ziel

Das langfristige Zielbild lautet:

> Eine selbstgehostete genealogische Präsentationsplattform, auf der unterschiedliche Ahnenblatt-Datenbestände getrennt veröffentlicht beziehungsweise präsentiert werden können.

Das OFB ist der erste Anwendungsfall.

Der private Familienstammbaum ist eine spätere Nutzung derselben technischen Grundlage.

---

# 31. Wichtigste fachliche Leitlinien

1. Ahnenblatt bleibt Master.
2. Die öffentliche Anwendung ist read-only.
3. Öffentliche und private Daten werden getrennt.
4. Datenschutz findet vor der Veröffentlichung statt.
5. 2D und 3D sind Darstellungsformen, keine Datenquellen.
6. Die Webanwendung wird nicht zum zweiten genealogischen Master.
7. Die lokale Exploration ist wichtiger als die Vollansicht des gesamten Bestands.
8. Die Datenarchitektur basiert auf der Analyse realer Exporte (abgeschlossen).
