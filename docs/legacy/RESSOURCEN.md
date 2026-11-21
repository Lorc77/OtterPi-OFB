> **Historisch:** Stand v0.1.0 (20.11.2026). Wird nicht mehr aktualisiert.
> Aktueller Stand: siehe `../STATUS.md` und `../DECISIONS.md`.

# Ressourcen und technische Kandidaten

## Zweck

Dieses Dokument sammelt die betrachteten Werkzeuge, Projekte und Technologien.

Die Aufnahme in diese Liste bedeutet nicht automatisch eine Empfehlung oder eine endgültige Entscheidung. Einige Entscheidungen sind jedoch bereits getroffen (z.B. GEDCOM 5.5.1 als primäres Importformat).

---

# 1. Ahnenblatt

## Rolle

**Master-System / genealogische Redaktion**

Ahnenblatt ist die Quelle der genealogischen Daten.

Die Webanwendung soll nicht versuchen, Ahnenblatt als redaktionelles System zu ersetzen.

## Relevante Funktionen

Für das Projekt besonders interessant:

- GEDCOM-Export
- XML / GedML
- CSV
- HTML
- Quellenverwaltung
- Ortsverwaltung
- Aufgaben
- Adressen
- Datenschutzfunktionen

## Architekturrolle

```text
AHNENBLATT
    │
    │ Export
    ▼
Publikationspipeline
```

---

# 2. Topola

## Rolle

**2D-Genealogie-Visualisierung**

## Aktuelle Einschätzung

**Hauptkandidat**

Vorläufige Bewertung:

**9/10**

## Interessante Eigenschaften

- GEDCOM-Unterstützung
- browserbasierte Darstellung
- genealogische Ansichten
- Zoom
- Pan
- Detailinformationen
- verschiedene Stammbaumdarstellungen
- Viewer-orientierter Ansatz

## Geplante Rolle

```text
OFB
 │
 └── Stammbaum
        │
        ▼
      Topola
```

## Offene Fragen

- Integration
- Styling
- Performance
- komplexe OFB-Strukturen
- Verhalten bei größeren Datenbeständen
- mobile Nutzung

---

# 3. Treemich

## Rolle

**3D-Genealogie / Familiennetz**

## Aktuelle Einschätzung

**Interessanter experimenteller Kandidat**

Vorläufige Bewertung:

**ca. 7/10**

## Warum interessant?

Die räumliche Darstellung komplexer Familienbeziehungen passt konzeptionell gut zum Projekt.

## Offene Fragen

- Reifegrad
- Performance
- große Datenbestände
- Bedienbarkeit
- Integration
- tatsächliche Darstellung komplexer OFB-Strukturen

---

# 4. Gramps Web

## Rolle

**Referenz / alternative Genealogie-Webanwendung**

Gramps Web ist wesentlich umfangreicher als für das reine OFB-Publikationskonzept erforderlich.

Interessante Eigenschaften:

- Personen
- Familien
- Quellen
- Medien
- Orte
- Ereignisse
- Karten
- genealogische Ansichten
- Benutzerverwaltung
- Bearbeitung
- Import / Export
- Synchronisation

## Bewertung für das OFB-Konzept

Vorläufig:

**ca. 6,5/10**

Nicht weil Gramps Web grundsätzlich schlecht geeignet wäre, sondern weil es stärker in Richtung vollständige Genealogieplattform geht.

Unser Konzept möchte dagegen primär eine read-only Publikationsplattform.

---

# 5. Gramps Web-Export

## Rolle

**Referenz für statische Genealogie-Publikation**

Interessant ist insbesondere der Gedanke, einen genealogischen Webauftritt vollständig zu erzeugen und anschließend als normale Webinhalte bereitzustellen.

Das bestätigt die Grundidee:

> Für eine öffentliche read-only Genealogie kann eine statische Veröffentlichung sehr attraktiv sein.

---

# 6. Clanview

## Rolle

**3D-Referenz**

Interessant wegen der Ausrichtung auf eine read-only 3D-GEDCOM-Publikation.

## Nachteile

Für unser Ziel relevant:

- externer Dienst
- nicht die gewünschte Selfhost-Architektur

## Vorläufige Bewertung

**ca. 7/10 als Referenz**

---

# 7. Progeny 3D Family Tree

## Rolle

**3D-Benchmark**

Interessant für:

- räumliche Darstellung von Generationen
- Geschwister
- Partner
- Partnerfamilien

Für die eigene technische Architektur eher Referenz als direkte Grundlage.

## Vorläufige Bewertung

**ca. 7/10**

---

# 8. Blood Lines

## Rolle

**3D-Referenz**

Technisch beziehungsweise konzeptionell interessant.

Für den geplanten Bestand von ungefähr 15.000 Personen derzeit jedoch nicht als geeignete Hauptlösung eingeschätzt.

## Vorläufige Bewertung

**ca. 4/10 für dieses Projekt**

---

# 9. Eigener 3D-Viewer

## Rolle

**langfristige Option**

Mögliche technische Grundlage:

```text
Publikationsdaten
       │
       ▼
Graphmodell
       │
       ▼
Layout-Algorithmus
       │
       ▼
WebGL / Three.js
       │
       ▼
3D-Viewer
```

## Status

Noch nicht für eine frühe Entwicklungsphase vorgesehen.

Zunächst sollen vorhandene Lösungen getestet werden.

---

# 10. nginx

## Rolle

**möglicher Webserver für die öffentliche Veröffentlichung**

Gedankliches Ziel:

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
statische OFB-Anwendung
```

Die konkrete Serverkonfiguration ist noch offen.

---

# 11. Raspberry Pi / otterpi

## Rolle

**Selfhost-Publikationsplattform**

Der otterpi soll langfristig die öffentliche Anwendung bereitstellen.

Besonders attraktiv ist:

- geringe laufende Datenmenge
- geringe Schreiblast
- statische Veröffentlichung möglich
- vollständige Kontrolle
- Selfhosting
- lokale Infrastruktur

---

# 12. WebGL / Three.js

## Rolle

**mögliche Grundlage für einen eigenen 3D-Viewer**

Noch keine Entscheidung.

Interessant erst dann, wenn bestehende 3D-Lösungen die Anforderungen nicht ausreichend erfüllen.

---

# 13. Technologieauswahl

Es soll bewusst vermieden werden, Technologien ausschließlich aufgrund ihrer Popularität auszuwählen.

Die Auswahl soll aus den tatsächlichen Anforderungen entstehen:

```text
reale Daten
    ↓
Anforderungen
    ↓
Tests
    ↓
Vergleich
    ↓
Technologieentscheidung
```

---

# 14. Vorläufige Kandidaten-Matrix

| Kandidat | Zweck | Vorläufige Einschätzung | Rolle |
|---|---|---:|---|
| Ahnenblatt | Master | zentrale Grundlage | gesetzt |
| Topola | 2D | 9/10 | Hauptkandidat |
| Gramps Web | komplette Webapp | 6,5/10 | Referenz |
| Gramps Web-Export | statische Publikation | interessant | Referenz |
| Treemich | 3D | 7/10 | testen |
| Clanview | 3D | 7/10 | Referenz |
| Progeny 3D | 3D | 7/10 | Benchmark |
| Blood Lines | 3D | 4/10 | eher ungeeignet |
| eigener 3D-Viewer | 3D | langfristige Option | später |

---

# 15. Wichtigste Ressourcenfrage

Die wichtigste Frage lautete nicht:

> „Welche Software installieren wir?“

Sondern:

> „Welche Informationen liefert Ahnenblatt tatsächlich in den verfügbaren Exportformaten?“

Die Exportanalyse ist abgeschlossen. GEDCOM 5.5.1 ist als primäres Importformat entschieden.
