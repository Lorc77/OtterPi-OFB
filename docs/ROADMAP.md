# Roadmap

## Grundsatz

Diese Roadmap beschreibt eine sinnvolle mögliche Entwicklungsreihenfolge.

Sie ist kein unveränderlicher Projektplan.

Insbesondere soll nicht vorzeitig Software entwickelt werden, bevor die Datenstruktur und die tatsächlichen Anforderungen ausreichend verstanden sind.

---

## Phase 0 – Datenanalyse

**Status:** Teilweise abgeschlossen

### Erledigt:
- ✅ GEDCOM 5.5.1 und GEDCOM 7.0 exportiert
- ✅ XML-Export analysiert und zurückgestellt
- ✅ 12 repräsentative Datensätze manuell verglichen
- ✅ GEDCOM 7.0 als bevorzugter Importkandidat identifiziert

### Offen:
- ⏳ Automatisierter Vergleich aller Datensätze
- ⏳ Vollständige Prüfung der Patenverknüpfungen
- ⏳ Referenzprüfung (Personen, Familien, Quellen, Orte)
- ⏳ Importregeln definieren

**Priorität: sehr hoch**

Noch keine große Webentwicklung.

## Ziele

Einen realen beziehungsweise repräsentativen Ahnenblatt-Bestand untersuchen.

## Untersuchungen

- GEDCOM-Export
- XML / GedML-Export
- Quellen
- Orte
- Ereignisse
- Familien
- Namensvarianten
- Medien
- Datenschutz
- lebende Personen
- komplexe Familienbeziehungen

## Ergebnis

Eine Vergleichsmatrix:

```text
Ahnenblatt
    │
    ├── GEDCOM
    │
    └── XML
          │
          ▼
      Vergleich
          │
          ▼
    Datenmodell ableiten
```

---

## Phase 1 – Datenpipeline

**Priorität: sehr hoch**

Ziel:
- Ahnenblatt-Export → Konverter → öffentliche Daten

**Status:**
- ✅ Formatentscheidung getroffen (GEDCOM 5.5.1)
- ✅ Datenmodell definiert (`src/models/`)
- ✅ 83 Unit-Tests bestanden (laut letztem Testlauf)
- ✅ Importvertrag fachlich geprüft
- ⏳ GEDCOM-Importer implementieren
- ⏳ Mit 547 Personen und 148 Familien testen
- ⏳ Paten (166), _GODP-Freitexte (39), Quellen und Orte prüfen
- ⏳ Datenschutzfilter entwickeln (notwendig vor öffentlicher Veröffentlichung)
- ⏳ JSON-Ausgabe erzeugen

### Formatentscheidung
- **GEDCOM 5.5.1** als primäres Importformat
- **GEDCOM 7.0** als spätere Erweiterungsoption
- **XML/GedML** zurückgestellt

### Nächste Schritte
- [ ] Internes Datenmodell definieren (`src/otterpi/models/`)
- [ ] GEDCOM-5.5.1-Importer implementieren
- [ ] Mit 547 Personen und 148 Familien testen
- [ ] Paten (166), _GODP-Freitexte (39), Quellen und Orte prüfen
- [ ] Datenschutzfilter entwickeln
- [ ] JSON-Ausgabe erzeugen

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

---

# Phase 3 – 2D-Visualisierung

**Priorität: hoch**

Topola als Hauptkandidat untersuchen und integrieren.

## Tests

```text
500 Personen
    ↓
2.000 Personen
    ↓
5.000 Personen
    ↓
15.000 Personen
```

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
- Ortsregister
- Zeitachse
- Quellenbrowser
- Karten
- historische Ereignisse
- komplexere Filter
- Statistiken

---

# Phase 6 – Abstraktion zur Presentation Engine

**Priorität: langfristig**

Wenn die OFB-Anwendung stabil ist, soll geprüft werden, welche Teile tatsächlich allgemeingültig sind.

Ziel:

```text
Genealogy Presentation Engine
             │
       ┌─────┴─────┐
       ▼           ▼
      OFB        Familie
    PUBLIC      PRIVATE
```

Nicht vorher künstlich abstrahieren.

Die Abstraktion soll aus dem tatsächlich entwickelten System entstehen.

---

# Phase 7 – Privater Familienstammbaum

**Priorität: langfristig**

Erst nach ausreichender Stabilität der gemeinsamen technischen Grundlage.

## Ziel

```text
Ahnenblatt
    ↓
Private Exportpipeline
    ↓
Private Daten
    ↓
Presentation Engine
    ↓
geschütztes Familienportal
```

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

GEDCOM und XML anhand echter Daten verglichen.

## M2 – Datenmodell

Erstes belastbares Publikationsmodell definiert.

## M3 – Datenpipeline

Ahnenblatt → Public Data reproduzierbar.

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

Der nächste konkrete Schritt bleibt deshalb:

```text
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
```

Erst danach beginnt die eigentliche Implementierung.
