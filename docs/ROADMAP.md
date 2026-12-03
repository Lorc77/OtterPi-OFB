# Roadmap

## Grundsatz

Diese Roadmap beschreibt eine sinnvolle mögliche Entwicklungsreihenfolge.

Sie ist kein unveränderlicher Projektplan.

Insbesondere soll nicht vorzeitig Software entwickelt werden, bevor die Datenstruktur und die tatsächlichen Anforderungen ausreichend verstanden sind.

---

## Phase 0 – Datenanalyse

**Status:** Abgeschlossen

### Erledigt:
- ✅ GEDCOM 5.5.1 und GEDCOM 7.0 exportiert
- ✅ XML-Export analysiert und zurückgestellt
- ✅ 12 repräsentative Datensätze manuell verglichen
- ✅ GEDCOM 5.5.1 als primäres Importformat entschieden
- ✅ Automatisierter Vergleich aller Datensätze
- ✅ Vollständige Prüfung der Patenverknüpfungen
- ✅ Referenzprüfung (Personen, Familien, Quellen, Orte)
- ✅ Importregeln definiert
- ✅ Vollständige Analyse der echten Datei (OCCU, ADDR, AGE, DATA, _MARNM, _RUFNAME, _STAT/_MARR/_FREL, _TODO)

**Priorität: sehr hoch**

Die Datenanalyse ist abgeschlossen. Die Implementierung hat begonnen.

---

## Phase 1 – Datenpipeline

**Priorität: sehr hoch**

**Status:**
- ✅ Formatentscheidung getroffen (GEDCOM 5.5.1)
- ✅ Datenmodell definiert (`src/models/`)
- ✅ GEDCOM-Datei vollständig analysiert (Strukturen bestätigt)
- ✅ Importvertrag aktualisiert (basierend auf echter Datei)
- ✅ GEDCOM-Parser (Phase 1) implementiert und getestet
- ✅ GEDCOM-Importer (Phase 2) implementiert und getestet
- ✅ Importbericht implementiert (`tools/import_gedcom_report.py`)
- ✅ 4 echte Bugs gefixt (ADDR, OCCU, DATA, AGE)
- ✅ Stabile IDs (`Person.uid`, DEC-025) implementiert
- ✅ Datenschutzfilter (DEC-021–024) implementiert
- ✅ JSON-Exporter (DEC-027) implementiert
- ✅ Trauzeugen (DEC-028) implementiert
- ✅ 215/215 Tests bestanden

### Formatentscheidung
- **GEDCOM 5.5.1** als primäres Importformat
- **GEDCOM 7.0** als spätere Erweiterungsoption
- **XML/GedML** zurückgestellt

### Nächste Schritte
- [x] Internes Datenmodell definieren (`src/models/`)
- [x] GEDCOM-5.5.1-Importer implementieren
- [x] Mit 547 Personen und 148 Familien testen
- [x] Paten (166), _GODP-Freitexte (39), Quellen und Orte prüfen
- [x] Stabile IDs (`Person.uid`, DEC-025) implementieren
- [x] Datenschutzfilter (DEC-021–024) implementieren
- [x] JSON-Exporter (DEC-027) implementieren
- [x] Trauzeugen (DEC-028) implementieren

## Erweiterte Anforderungen (basierend auf Datenanalyse):

- **Patenverknüpfungen** aus GEDCOM 5.5.1 und GEDCOM 7.0 erkennen
- In ein einheitliches internes Beziehungsmodell überführen
- Zielpersonenreferenzen validieren
- Strukturierte Verknüpfungen von Freitextangaben (`_GODP`) unterscheiden (Freitextangaben zu Paten werden unverändert übernommen. Eine automatische Zuordnung zu einer Person erfolgt nur, wenn sie eindeutig und nachvollziehbar ist. Nicht eindeutig zuordenbare Angaben bleiben als Freitext erhalten.)
- Importbericht für unbekannte Rollen, ungültige Verweise und mögliche Duplikate erzeugen
- Originale Rollenangabe für spätere Überprüfung bewahren

## Ergebnis
- Ein reproduzierbarer Prozess, der aus einem Ahnenblatt-Export einen kontrollierten Publikationsbestand erzeugen kann.

---

# Phase 2 – OFB-Weboberfläche

**Priorität: sehr hoch**

**Status:** Implementiert (Svelte 5, DEC-029). Suche, Personenseite, Familienseite, Quellen-/Ortsverzeichnis, Startseite mit A–Z, Karten, Icons, Quellen, Notizen, Geschlechtsfarben. Admin (FastAPI + Svelte-UI, DEC-030/032) implementiert. Deployment auf dem otter läuft.

Die erste funktionierende Webanwendung soll zunächst die Kernfunktionen bereitstellen.

## Funktionen

- Startseite
- Personensuche
- Personenregister
- Personenseite
- Familienansicht
- Navigation zwischen Personen
- grundlegende Quellenanzeige

Noch ohne zwingende 3D-Funktion.

## Suche

- **Token-basiert (AND)**, nicht Substring. Findet „Gertrud Schröpfer" auch bei getrennten Namensvarianten.
- **Strukturierte Suche** (später): `surname_variants`, `sex`, `birth_place_id`, `death_place_id`.

## SEO

Vor Baubeginn zu entscheiden:
- **SPA** (Client rendert aus JSON) — SEO schwach.
- **Vorgerendertes HTML** — SEO gut, aber 15.000 HTML-Dateien zusätzlich.
- **Hybrid** — HTML für SEO + JSON für Interaktivität.

Die Entscheidung beeinflusst die Dateistruktur (HTML vs. nur JSON).

---

# Phase 3 – 2D-Visualisierung

**Priorität: hoch**

Topola als Hauptkandidat untersuchen und integrieren.

## Stammbaum + Patenbaum in einer Ansicht

**Ja.** Beide Kantenarten in einem Graphen:

````text
Blutslinie:    Eltern ──→ Kind        (durchgezogene Linie)
Patenschaft:   Kind   ──→ Pate        (gestrichelte Linie)
````

Das ist ein **Multi-Layer-Graph** (oder multiplexes Netzwerk). Beide Beziehungen sind bereits im Modell (`Relation` mit `type=PARENT`/`GODPARENT`).

## Patenbaum durchklickbar wie ein Stammbaum

**Ja.** Aber: Ein Patenbaum ist **kein Baum** im mathematischen Sinne, sondern ein **Graph**:

- Ein Pate kann mehrere Patenkinder haben
- Ein Kind kann mehrere Paten haben
- Paten können wieder Paten haben

Also: Man braucht eine **Graph-Visualisierung**, keine Baum-Visualisierung.

## Trauzeugennetzwerk (dritte soziale Ebene)

**Ziel:** Neben Familie und Paten eine dritte soziale Ebene im Ort sichtbar machen.

**Voraussetzung:** Die Originaldaten müssen Trauzeugen hergeben (aktuell um 1650 noch nicht, später vielleicht).

**Modell:** Trauzeugen sind eine **Familie-Person-** oder **Familie-Familie-Beziehung** (nicht Person-Person wie Paten). Das erfordert eine Modell-Erweiterung (`Relation` mit `family_id` o. ä.) und eine Importer-Anpassung.

**Export:** Das generische `relations`-Array (mit `type`) ist bereits vorbereitet — `type: "witness"` kann später ergänzt werden.

## Umsetzung

| Tool | Stammbaum | Patenbaum | Multi-Layer |
|---|---|---|---|
| **Topola** | ✅ | ❌ | ❌ |
| **Treemich** | ✅ | ✅ (3D) | ✅ (3D) |
| **D3.js** | ✅ | ✅ | ✅ |
| **Cytoscape.js** | ✅ | ✅ | ✅ |
| **vis.js** | ✅ | ✅ | ✅ |

## Meine Empfehlung

**Topola für den klassischen Stammbaum** (2D, bewährt).

**Eigene Visualisierung für den Patenbaum** (D3.js oder Cytoscape.js). Beide können:

- Graphen darstellen
- Durchklickbar sein
- Multi-Layer (Blutslinie + Patenschaft)
- 2D (und mit Three.js auch 3D)

## Tests

````text
500 Personen
    ↓
2.000 Personen
    ↓
5.000 Personen
    ↓
15.000 Personen
````

Dabei nicht nur Geschwindigkeit testen, sondern auch reale OFB-Strukturen.

---

# Phase 4 – 3D-Visualisierung

**Priorität: mittel**

Treemich zunächst als experimentellen Kandidaten untersuchen.

## Wenn geeignet

Integration in die OFB-Anwendung.

## Wenn nicht geeignet

Weitere Kandidaten untersuchen.

## Wenn keine Lösung ausreicht

Eigener 3D-Viewer als langfristiges separates Entwicklungsprojekt.

---

# Phase 5 – Erweiterte Exploration

**Priorität: mittel**

Nach Stabilisierung der Kernfunktionen.

Mögliche Erweiterungen:

- Familiennamenregister
- Ortsregister (mit den erweiterten Ortsdaten: Koordinaten, PLZ, Bundesland, Land, GOV)
- Zeitachse
- Quellenbrowser
- Karten
- historische Ereignisse
- komplexere Filter
- strukturierte Suche (`surname_variants`, `sex`, `place`)
- Englische Übersetzung (i18n)
- Statistiken
- **Inseln + Paten/Trauzeugen-Netzwerke** (DEC-040): Familien/Inseln als Wolken, Paten/Trauzeugen als togglebare Kanten

---

# Phase 6 – Abstraktion zur Presentation Engine

**Priorität: langfristig**

Wenn die OFB-Anwendung stabil ist, soll geprüft werden, welche Teile tatsächlich allgemeingültig sind.

Ziel:

````text
Genealogy Presentation Engine
             │
       ┌─────┴─────┐
       ▼           ▼
      OFB        Familie
    PUBLIC      PRIVATE
````

Nicht vorher künstlich abstrahieren.

Die Abstraktion soll aus dem tatsächlich entwickelten System entstehen.

---

# Phase 7 – Privater Familienstammbaum

**Priorität: langfristig**

Erst nach ausreichender Stabilität der gemeinsamen technischen Grundlage.

## Ziel

````text
Ahnenblatt
    ↓
Private Exportpipeline
    ↓
Private Daten
    ↓
Presentation Engine
    ↓
geschütztes Familienportal
````

## Mögliche zusätzliche Funktionen

- vollständige Quellen
- Fotos
- Dokumente
- Briefe
- Scans
- Familiengeschichten
- interne Notizen
- Informationen zu lebenden Personen
- digitales Familienarchiv

---

# Prioritäten

## 🟢 Muss

1. Ahnenblatt als Master
2. kontrollierter Public Export
3. zuverlässige Datenpipeline
4. Personensuche
5. Personenseiten
6. Familiennavigation
7. 2D-Visualisierung
8. stabile read-only Veröffentlichung

## 🟡 Sehr sinnvoll

9. Familiennamenregister
10. Ortsregister
11. Quellen
12. Zeitachse
13. 3D-Visualisierung
14. Medien

## 🔵 Später

15. Karten
16. komplexe Filter
17. historische Ereignisse
18. Statistiken
19. PWA / mobile Optimierung
20. externe Mirror- oder CDN-Lösung

---

# Mögliche Meilensteine

## M0 – Konzept

Konzept und bisherige Überlegungen dokumentiert.

## M1 – Exportanalyse

GEDCOM und XML anhand echter Daten verglichen. ✅ Abgeschlossen.

## M2 – Datenmodell

Erstes belastbares Publikationsmodell definiert. ✅ Abgeschlossen (186/186 Tests gesamt).

## M3 – Datenpipeline

Ahnenblatt → Public Data reproduzierbar. ✅ Abgeschlossen (Parser, Importer, stabile IDs, Datenschutzfilter, JSON-Exporter).

## M4 – OFB Alpha

Erste eigene Weboberfläche.

## M5 – OFB Beta

2D-Visualisierung integriert.

## M6 – OFB 1.0

Erste öffentliche Veröffentlichung.

## M7 – 3D

3D-Exploration experimentell integriert.

## M8 – Presentation Engine

Gemeinsame technische Grundlage abstrahiert.

## M9 – Private Genealogie

Privater Familienstammbaum auf derselben technischen Basis.

---

# Wichtig

Die Roadmap darf nicht dazu führen, dass technische Entscheidungen zu früh getroffen werden.

Der Weg war:

````text
REALER AHNENBLATT-EXPORT
          │
     ┌────┴────┐
     ▼         ▼
  GEDCOM      XML
     │         │
     └────┬────┘
          ▼
      VERGLEICH
          │
          ▼
    DATENMODELL
          │
          ▼
     ARCHITEKTUR
          │
          ▼
    IMPLEMENTIERUNG
````

Die Implementierung hat begonnen.
