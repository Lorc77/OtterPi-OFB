# Architekturüberlegungen

## Status

Dieses Dokument beschreibt den **bisherigen Architekturgedanken**, nicht eine bereits vollständig beschlossene Softwarearchitektur.

Es soll ausdrücklich zwischen drei Dingen unterscheiden:

- bisherige Leitentscheidungen,
- bevorzugte Optionen,
- noch offene technische Fragen.

Dadurch vermeiden wir, dass frühe Überlegungen später fälschlicherweise als endgültige Architekturentscheidungen interpretiert werden.

---

# 1. Grundprinzip

Die wichtigste bisher formulierte Leitentscheidung lautet:

> **Ahnenblatt ist der genealogische Master. Die Webanwendung ist ausschließlich Präsentations- und Explorationsschicht.**

Das bedeutet:

```text
                   AHNENBLATT
                 MASTERDATEN
                     │
                     │ Export
                     ▼
             Datenaufbereitung
                     │
          ┌──────────┴──────────┐
          │                     │
          ▼                     ▼
       PUBLIC                 PRIVATE
       Export                 Export
          │                     │
          ▼                     ▼
       OFB-App               Familie-App
```

Die Webanwendung soll nicht zum führenden System für genealogische Daten werden.

---

# 2. Was bisher bewusst NICHT entschieden wurde

Noch nicht endgültig entschieden sind insbesondere:

- GEDCOM oder XML als primäre Importquelle
- konkretes internes Datenmodell
- Datenbank oder rein statische Daten
- konkrete Webtechnologie
- konkrete JavaScript-Architektur
- endgültige Integration von Topola
- endgültige 3D-Technologie
- konkrete Serverstruktur
- konkrete Deploymentmechanik
- konkrete Authentifizierung der privaten Anwendung

Diese Entscheidungen sollen erst nach den entsprechenden Untersuchungen getroffen werden.

---

# 3. Grobes Architekturmodell

Der bisherige Gedanke:

```text
                        AHNENBLATT
                       MASTERDATEN
                            │
                            ▼
                     Export / Auswahl
                            │
                            ▼
                    Datenschutzfilter
                            │
                            ▼
                       Konverter
                            │
                            ▼
                  Publikationsdatenmodell
                            │
              ┌─────────────┼─────────────┐
              │             │             │
              ▼             ▼             ▼
            Suche         Person        Familie
              │             │             │
              └─────────────┼─────────────┘
                            │
                 ┌──────────┴──────────┐
                 ▼                     ▼
                2D                    3D
```

Dieses Modell ist als konzeptioneller Rahmen gedacht.

---

# 4. Export aus Ahnenblatt

Ahnenblatt ist derzeit das bekannte Quellsystem.

Betrachtete Exportmöglichkeiten:

- GEDCOM
- XML / GedML
- CSV
- HTML

Für die eigentliche Publikationspipeline erscheinen insbesondere GEDCOM und XML interessant.

Geplant ist deshalb ein direkter Vergleich anhand eines realen Datenbestands.

---

# 5. GEDCOM

GEDCOM ist interessant, weil es ein etabliertes genealogisches Austauschformat ist und von verschiedenen Werkzeugen unterstützt wird.

Vorteile für unser Konzept könnten sein:

- verbreitete Unterstützung
- gute Kompatibilität mit Genealogiesoftware
- direkte Nutzung durch manche Visualisierer
- insbesondere interessant für Topola

Nachteile beziehungsweise offene Punkte:

- mögliche Informationsverluste
- genaue Abbildung spezieller Ahnenblatt-Funktionen
- Umgang mit Quellen
- Umgang mit Medien
- Namensvarianten
- spezielle Ereignisse
- Datenschutzinformationen

Diese Punkte müssen mit echten Exportdaten geprüft werden.

---

# 6. XML / GedML

XML beziehungsweise GedML ist ebenfalls interessant.

Die zentrale offene Frage lautet:

> Enthält der XML-Export Informationen, die im GEDCOM-Export fehlen oder besser strukturiert verfügbar sind?

Daher:

```text
Ahnenblatt
   │
   ├── GEDCOM ──→ Analyse
   │
   └── XML ─────→ Analyse
                    │
                    ▼
              Vergleichsmatrix
```

Es soll keine Entscheidung ausschließlich aufgrund theoretischer Vorteile getroffen werden.

---

# 7. Eigener Konverter

Ein eigener Konverter erscheint langfristig als ein wichtiger Bestandteil der Lösung.

Seine Aufgabe wäre nicht die genealogische Pflege, sondern:

```text
Ahnenblatt-Export
       │
       ▼
Parser
       │
       ▼
Normalisierung
       │
       ▼
Datenschutz / Public Filter
       │
       ▼
Publikationsformat
```

Damit kann die öffentliche Anwendung unabhängig vom ursprünglichen Exportformat arbeiten.

---

# 8. Eigenes Publikationsformat

Das genaue Format ist noch offen.

Eine mögliche Struktur wäre:

```text
persons
families
places
sources
events
```

Alternativ könnte ein anderes normalisiertes Modell oder eine kombinierte Struktur sinnvoller sein.

Entscheidend ist das Prinzip:

> Das öffentliche Datenmodell soll die Anforderungen der Präsentation erfüllen und nicht unnötig die interne Struktur von Ahnenblatt nachbilden.

---

# 9. Warum kein direkter Masterzugriff?

Die Webanwendung sollte niemals direkt auf die vollständige Ahnenblatt-Masterdatei zugreifen.

Stattdessen:

```text
MASTER
  │
  │ kontrollierter Export
  ▼
PUBLIC DATA
  │
  ▼
WEB
```

Vorteile:

- Datenschutz
- klare Verantwortlichkeiten
- geringere Angriffsfläche
- reproduzierbare Veröffentlichungen
- unabhängige Webentwicklung
- einfache Rollbacks

---

# 10. Statische Veröffentlichung

Für die öffentliche Anwendung ist eine möglichst statische Veröffentlichung besonders interessant.

Beispielsweise:

```text
Ahnenblatt
    ↓
Konverter
    ↓
public-data
    ↓
Build
    ↓
statische Webanwendung
    ↓
nginx
```

Dadurch könnte der otterpi hauptsächlich Dateien ausliefern.

Das würde die Schreiblast und die Komplexität gering halten.

Ob tatsächlich vollständig statisch gearbeitet wird, soll später anhand der Anforderungen entschieden werden.

---

# 11. 2D-Visualisierung

Aktueller Hauptkandidat:

**Topola**

Grund:

Topola passt konzeptionell zu einer Anwendung, die genealogische Daten anzeigen, aber nicht redaktionell bearbeiten soll.

Mögliche Rolle:

```text
OFB-Webseite
      │
      │ „Stammbaum anzeigen“
      ▼
    Topola
      │
      ▼
genealogische Visualisierung
```

Ob Topola direkt eingebettet, angepasst oder nur als Referenz genutzt wird, ist noch offen.

---

# 12. 3D-Visualisierung

Aktueller Kandidat:

**Treemich**

Status:

**Technologie-Kandidat / experimentell**

Es gibt noch keine endgültige Entscheidung für eine 3D-Technologie.

Weitere betrachtete beziehungsweise erwähnte Kandidaten:

- Clanview
- Progeny 3D Family Tree
- Blood Lines
- eigener Viewer

---

# 13. Eigener 3D-Viewer

Ein eigener 3D-Viewer ist langfristig möglich.

Gedankliches Modell:

```text
Publikationsdaten
      │
      ▼
Graphmodell
      │
      ▼
3D-Layout
      │
      ▼
WebGL / Three.js
      │
      ▼
interaktiver Viewer
```

Das soll ausdrücklich **keine frühe Entwicklungsaufgabe** sein.

Vorher sollen vorhandene Lösungen getestet werden.

---

# 14. Lokale Exploration

Die Architektur muss berücksichtigen, dass 15.000 Personen nicht sinnvoll gleichzeitig visualisiert werden müssen.

Das gewünschte Prinzip:

```text
15.000 Personen
      │
      ▼
Ausgangsperson
      │
      ▼
lokaler Graph
      │
      ▼
Benutzer erweitert
```

Damit wird die Datenmenge von der tatsächlich dargestellten Datenmenge entkoppelt.

---

# 15. Public und Private

Langfristig soll dieselbe Präsentationslogik zwei getrennte Datenbestände unterstützen.

```text
                 Präsentationsengine
                         │
               ┌─────────┴─────────┐
               │                   │
               ▼                   ▼
              OFB               Familie
            PUBLIC              PRIVATE
               │                   │
           Internet             LAN/VPN
```

Die Trennung muss auf Daten-, Zugriffs- und Konfigurationsebene berücksichtigt werden.

---

# 16. Physische und logische Trennung

Eine mögliche spätere Struktur:

```text
/data/
    ofb-public/
    family-private/
```

und:

```text
/var/www/
    ofb/
    family/
```

Dies ist nur ein Beispiel.

Die eigentliche Verzeichnisstruktur wird erst bei der Implementierung festgelegt.

Wichtig ist das Prinzip:

> Public und Private sind getrennte Datenräume.

---

# 17. Sicherheitsmodell

Das öffentliche OFB soll möglichst wenig dynamische Infrastruktur benötigen.

Zielbild:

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
OFB
   │
   ▼
öffentliche Daten
```

Das private System benötigt dagegen eine zusätzliche Zugriffskontrolle.

Beispielsweise:

```text
LAN / VPN
    │
    ▼
Authentifizierung
    │
    ▼
private Anwendung
    │
    ▼
private Daten
```

---

# 18. Medien

Medien sollten logisch von den genealogischen Kerndaten getrennt werden.

Beispielsweise:

```text
Genealogische Daten
       │
       ├── Personen
       ├── Familien
       ├── Orte
       └── Ereignisse

Medien
       │
       ├── Fotos
       ├── Dokumente
       ├── Scans
       └── sonstige Dateien
```

Die konkrete Speicherarchitektur ist noch offen.

---

# 19. Veröffentlichungsprozess

Der bisher gedachte Prozess:

```text
1. Ahnenblatt öffnen
        ↓
2. Masterdaten bearbeiten
        ↓
3. Plausibilitätsprüfung
        ↓
4. öffentliche Auswahl erzeugen
        ↓
5. GEDCOM/XML exportieren
        ↓
6. Konverter ausführen
        ↓
7. Publikationsdaten erzeugen
        ↓
8. lokal testen
        ↓
9. auf otterpi deployen
        ↓
10. neue OFB-Version aktiv
```

Dieser Prozess soll später möglichst reproduzierbar und einfach werden.

---

# 20. Versionierung

Veröffentlichungen sollen versioniert werden können.

Beispiel:

```text
OFB v0.1
OFB v0.2
OFB v0.3
OFB v1.0
OFB v1.1
```

Zusätzlich soll ein Datenstand angegeben werden können.

---

# 21. Architekturziel

Die langfristige Architektur soll folgende Eigenschaften besitzen:

- Ahnenblatt bleibt Master
- klare Trennung zwischen Master und Publikation
- reproduzierbare Exporte
- kontrollierter Datenschutz
- read-only öffentliche Anwendung
- wiederverwendbare Präsentationslogik
- getrennte Public-/Private-Datenbestände
- geringe Schreiblast auf dem otterpi
- möglichst geringe Komplexität
- Erweiterbarkeit für 2D und 3D

---

# 22. Vorläufige Architekturübersicht

```text
                         AHNENBLATT
                       Master-System
                            │
                 ┌──────────┴──────────┐
                 │                     │
                 ▼                     ▼
            PUBLIC EXPORT          PRIVATE EXPORT
                 │                     │
                 ▼                     ▼
          Public Datenmodell      Private Datenmodell
                 │                     │
                 └──────────┬──────────┘
                            │
                            ▼
                 Präsentationsengine
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
            Suche         Personen       Familien
                            │
                   ┌────────┴────────┐
                   ▼                 ▼
                  2D                3D
                            │
                            ▼
                         otterpi
```

Diese Darstellung beschreibt das Zielbild, nicht den bereits implementierten Zustand.

---

# 23. Architekturstatus

| Bereich | Status |
|---|---|
| Ahnenblatt als Master | Leitentscheidung |
| Read-only-Publikation | Leitentscheidung |
| Public/Private-Trennung | Leitentscheidung |
| kontrollierter Export | Leitentscheidung |
| eigener Konverter | bevorzugte Richtung |
| eigenes Publikationsformat | sehr wahrscheinlich sinnvoll |
| GEDCOM | zu untersuchen |
| XML/GedML | zu untersuchen |
| Topola | bevorzugter 2D-Kandidat |
| Treemich | 3D-Kandidat |
| eigener 3D-Viewer | langfristige Option |
| vollständig statische Publikation | bevorzugte Richtung, noch nicht endgültig |
| Datenbank | noch offen |
| konkrete Webtechnologie | offen |
| konkrete Serverstruktur | offen |

---

# 24. Grundsatz für die weitere Entwicklung

Die Architektur soll nicht aus der Theorie heraus festgelegt werden.

Der nächste wichtige Schritt ist deshalb:

```text
realer Ahnenblatt-Datenbestand
             │
      ┌──────┴──────┐
      ▼             ▼
   GEDCOM          XML
      │             │
      └──────┬──────┘
             ▼
       Vergleich
             │
             ▼
     Datenmodell ableiten
             │
             ▼
     Architektur festlegen
```

Damit basiert die spätere Architektur auf realen Daten und nicht auf Annahmen.

---

## 25. Formatentscheidung + Importer (Phase 0 abgeschlossen)

### 25.1 Primäres Importformat

**GEDCOM 5.5.1** ist das primäre Importformat für OtterPi-OFB.

Gründe:
- Viewer-Kompatibilität (Topola, Treemich, Family Plot unterstützen dokumentiert nur GEDCOM 5.5.1)
- Inhalte sind identisch mit GEDCOM 7.0 (547 Personen, 148 Familien, 166 Paten, 3927 Referenzen – alle geprüft)
- Kein zusätzlicher Parser für GEDCOM 7.0 nötig
- Geringere Komplexität für ein kleines, wartbares Projekt

### GEDCOM 7.0

GEDCOM 7.0 wird **nicht** als primäres Importformat verwendet. Es bleibt eine spätere Erweiterungsoption, falls ein konkreter Nutzen entsteht.

### Pipeline

```
Ahnenblatt
    ↓
GEDCOM 5.5.1 (Import)
    ↓
Internes Datenmodell (formatneutral)
    ↓
Datenschutzfilter
    ↓
JSON / HTML / Viewer-Export (5.5.1)
```

### 25.2 Besondere Beachtung beim Import

1. **Patenverknüpfungen** müssen als eigenständige Beziehungen gespeichert werden
2. **@VOID@** als Platzhalter für leere Quellen behandeln
3. **Namensvarianten** vollständig übernehmen
4. **Quellen** mit Titel, Seiten, Qualität und Transkriptionen übernehmen
5. **TODO-Einträge** und Forschungsnotizen als interne Daten speichern
6. **Ortskoordinaten** für spätere Kartenansichten übernehmen

### 25.3 Umgang mit unbekannten Rollen

Der Importer muss unbekannte oder abweichende Rollenangaben:
1. Im Original speichern (Rohdaten)
2. In einem Importbericht auflisten
3. Nur dann als Patenbeziehung klassifizieren, wenn die Zuordnung eindeutig ist
4. Andernfalls als generische Assoziation erhalten

Damit bleiben auch zukünftige Export-Varianten oder neue Bezeichnungen nachvollziehbar.

## 26. Datenmodell (Phase 1 - Models abgeschlossen)

### Status

Das Datenmodell in `src/models/` ist **abgeschlossen** und mit 83 Unit-Tests validiert (laut letztem Testlauf).

### Architekturregeln des Datenmodells

1. **Formatneutralität:** Das Modell ist unabhängig von GEDCOM 5.5.1, GEDCOM 7.0 oder XML.
2. **Flexible Familienrollen:** Familien haben eine `partners`-Liste statt fester `husband`/`wife`-Felder.
3. **Ereigniszentrierung:** Geburt/Tod sind Ereignisse, keine direkten Personenfelder.
4. **Verlustfreie Datumswerte:** `original` wird immer bewahrt; strukturierte Werte sind optional.
5. **Quellenzuordnung:** `SourceCitation` verweist auf konkrete Ziele (`target_type`, `target_id`).
6. **Bidirektionale Validierung:** `validate_all()` prüft alle Referenzen in beide Richtungen.
7. **Fehler/Warnung-Trennung:** `ValidationResult` unterscheidet harte Fehler von Hinweisen.
8. **Koordinaten:** `S`/`W` = negativ, `N`/`E` = positiv.

### Importvertrag

Der Importvertrag für GEDCOM 5.5.1 ist fachlich geprüft. Siehe `docs/IMPORTVERTRAG.md`.

### Nächster Schritt

Implementierung des GEDCOM-5.5.1-Importers gemäß Importvertrag. Zuerst muss die tatsächliche GEDCOM-Struktur (`_ASSO`, `PLAC`, `_LOC`) analysiert werden.

## 27. GEDCOM-Datei-Analyse (Phase 1 - Strukturen bestätigt)

Die echte GEDCOM-Datei `Ortsfamilienbuch_Hopfgarten_initial_v551.ged` wurde vollständig analysiert.

### Bestätigte Strukturen

1. **`_ASSO`:** Alle 166 stehen unter `CHR`, alle mit `RELA Godparent`. `ADDR`/`NOTE`/`RELI` sind Geschwister, nicht Kinder.
2. **`PLAC` → `_LOC`:** Alle 907 `PLAC`-Knoten haben direkte `_LOC`-Referenz. Kein Namensvergleich nötig!
3. **Leere `SOUR`:** 237 Knoten ohne Quellen-ID. Keine künstliche Quelle erzeugen!
4. **`_LOC`-Felder:** `_POST`, `_GOV`, `_STAE`, `_CTRY` (mit Unterstrich!)
5. **`_GODP`:** 39 Freitexte, keine automatische Personenzuordnung

### Konsequenzen für den Importer

- `PLAC` → `_LOC` direkt auflösen (über ID, nicht über Namen)
- `_ASSO`-Kontext aus übergeordnetem `CHR` bestimmen
- Leere `SOUR` in `RawData` sichern, nicht als Quelle interpretieren
- `_LOC`-Feldnamen mit Unterstrich verwenden

## 28. GEDCOM-Importer (Phase 2 - Abgeschlossen)

### Implementierte Komponenten

1. **`src/importers/gedcom_parser.py`** - Parser für GEDCOM 5.5.1 und 7.0
2. **`src/importers/gedcom551_importer.py`** - Importer für GEDCOM 5.5.1
3. **`tools/import_gedcom_report.py`** - Importbericht-Skript

### Importphasen

1. Orte importieren (`_LOC` → `Place`)
2. Quellen importieren (`SOUR` → `Source`)
3. Personen importieren (`INDI` → `Person`)
4. Familien importieren (`FAM` → `Family`)
5. Ereignisse importieren (BIRT, CHR, DEAT, BURI, MARR)
6. Beziehungen importieren (`_ASSO`, `_GODP`)
7. Quellenzuordnungen importieren (`SOUR` → `SourceCitation`)
8. Validierung (`validate_all()`)

### Ereigniszuordnung

Die Zuordnung von Ereignissen zu GEDCOM-Knoten erfolgt über `id(event_node)`:
- Eindeutig pro Knoten
- Keine Verwechslung bei mehreren Ereignissen desselben Typs
- Zuordnung für `_ASSO`, `_GODP` und Quellenzuordnungen

### Importbericht

Der Importbericht (`ImportReport`) enthält:
- Quelldatei, Format, Dauer
- Alle Zählungen
- SOUR-Knoten ohne Quellen-ID
- Unbekannte Tags
- Parser- und Validierungsmeldungen
- Gesamtstatus (ERFOLGREICH / MIT WARNUNGEN / FEHLER)
