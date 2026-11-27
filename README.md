# Digitales Ortsfamilienbuch auf dem otterpi

## Projektstatus

**Status:** Implementierung (Datenpipeline abgeschlossen, Web-Schicht begonnen, v0.4.0)

Dieses Repository dokumentiert die bisher entwickelten Überlegungen für ein digitales Ortsfamilienbuch (OFB), das langfristig auf einem Raspberry Pi („otterpi“) selbstgehostet und öffentlich als read-only Anwendung bereitgestellt werden soll.

Das Projekt befindet sich in der **Implementierungsphase**. Die Datenpipeline ist abgeschlossen: GEDCOM-Parser, Importer, stabile IDs (DEC-025), Datenschutzfilter (DEC-021–024), JSON-Exporter (DEC-027) und Trauzeugen (DEC-028) sind implementiert und getestet (196/196 Tests bestanden). Die **Web-Schicht** (Svelte 5, DEC-029) ist begonnen: Suche, Personenseite und Familienseite funktionieren.

Die Datenanalyse der echten GEDCOM-Datei ist abgeschlossen. Die konkrete Softwarearchitektur basiert auf den dokumentierten Erkenntnissen.

**Aktueller Stand:** siehe `docs/STATUS.md`
**Entscheidungen:** siehe `docs/DECISIONS.md`
**Changelog:** siehe `docs/CHANGELOG.md`

---

## 1. Grundidee

Das geplante System soll kein klassisches öffentlich editierbares Genealogieportal werden.

Stattdessen soll ein digitales historisches Ortsfamilienbuch entstehen, das Besuchern ermöglicht, genealogische Zusammenhänge komfortabel zu erforschen.

Im Mittelpunkt stehen:

- Personen
- Familien
- Verwandtschaftsbeziehungen
- Orte
- Zeiträume
- Quellen
- genealogische Visualisierungen
- historische Zusammenhänge

Die öffentliche Anwendung soll grundsätzlich **read-only** sein.

Besucher sollen Daten ansehen und erkunden können, aber keine genealogischen Daten verändern.

---

## 2. Zentrale Leitidee

Das wichtigste bisher formulierte Architekturprinzip lautet:

> **Ahnenblatt ist die Wahrheit. Der otterpi ist die Präsentationsplattform.**

Ahnenblatt bleibt das redaktionelle und genealogische Master-System.

Die öffentliche Anwendung soll keine zweite genealogische Datenbank werden, die parallel zu Ahnenblatt gepflegt werden muss.

Der Datenfluss soll grundsätzlich in diese Richtung gehen:

```text
Ahnenblatt
    │
    │ Export
    ▼
Datenaufbereitung
    │
    │ Datenschutz / Auswahl / Konvertierung
    ▼
öffentlicher Datenbestand
    │
    ▼
OFB-Webanwendung
    │
    ├── Suche
    ├── Personen
    ├── Familien
    ├── Orte
    ├── Zeit
    ├── Quellen
    ├── 2D
    └── 3D
```

Die umgekehrte Richtung – Änderungen aus der Webanwendung zurück nach Ahnenblatt – ist nicht Bestandteil des bisherigen Konzeptes.

---

## 3. Geplanter Datenbestand

Als Größenordnung wird derzeit mit ungefähr

- **15.000 Personen**
- über ungefähr **400 Jahre**

gerechnet.

Damit handelt es sich nicht mehr nur um einen einzelnen persönlichen Stammbaum.

Das Projekt ist eher als genealogisches Netzwerk eines Ortes beziehungsweise einer Ortsgemeinschaft zu verstehen.

Eine Person kann beispielsweise Beziehungen besitzen zu:

```text
Person
├── Eltern
├── Geschwister
├── Ehepartner
├── Kinder
├── Schwiegereltern
├── Schwager / Schwägerinnen
├── Neffen / Nichten
└── weiteren verwandten Familien
```

Daraus ergibt sich die Notwendigkeit, neben klassischen Stammbäumen auch andere Formen der Exploration zu betrachten.

---

## 4. Öffentliche Anwendung

Die geplante öffentliche Anwendung soll sich eher wie ein digitales historisches Nachschlagewerk anfühlen als wie eine Genealogie-Administrationssoftware.

Mögliche Einstiegspunkte sind:

```text
┌─────────────────────────────────────────────┐
│                                             │
│       🏘 DIGITALES ORTSFAMILIENBUCH         │
│                                             │
│        Familiengeschichte über              │
│             mehrere Jahrhunderte            │
│                                             │
│   🔎 Person / Familie / Name suchen         │
│                                             │
│   Personen · Familien · Orte · Zeiträume    │
│                                             │
│   🌳 Stammbaum       🧬 Familiennetz        │
│                                             │
│   🔤 Namen    📍 Orte    📅 Zeit    📚 Quellen│
│                                             │
└─────────────────────────────────────────────┘
```

Die Oberfläche soll insbesondere die lokale Exploration eines genealogischen Ausschnitts unterstützen.

---

## 5. Person als zentraler Einstiegspunkt

Eine Personenseite wird voraussichtlich eines der wichtigsten Elemente der Anwendung.

Beispielsweise:

```text
Johann Müller
1842–1911

Geboren:
Musterort, 12.04.1842

Gestorben:
Musterort, 08.11.1911

Beruf:
...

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

Von dort können weitere Explorationen angeboten werden:

```text
[ Stammbaum ]
[ Familiennetz ]
[ Familie ]
[ Zeitlinie ]
[ Orte ]
[ Quellen ]
```

---

## 6. 2D-Visualisierung

Für klassische genealogische Darstellungen ist derzeit **Topola** der interessanteste Kandidat.

Die bisherige Einschätzung:

**Topola – Hauptkandidat für 2D**

Topola passt konzeptionell gut zum read-only Ansatz, weil es als Visualisierung beziehungsweise Viewer eingesetzt werden kann, ohne selbst zum genealogischen Master werden zu müssen.

Die konkrete Integration ist allerdings noch nicht endgültig entschieden.

---

## 7. 3D-Visualisierung

Eine 3D-Darstellung soll langfristig eine zusätzliche Möglichkeit zur Exploration komplexer Familienbeziehungen bieten.

Der aktuelle interessante Kandidat ist **Treemich**.

Die Bewertung ist ausdrücklich vorläufig.

Das Grundprinzip für eine 3D-Darstellung soll nicht sein:

```text
15.000 Personen
       ↓
alles gleichzeitig anzeigen
       ↓
unlesbares Netzwerk
```

Stattdessen:

```text
                 Ausgangsperson
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
        Eltern       Partner     Geschwister
          │            │            │
          ▼            ▼            ▼
     Großeltern      Kinder      Partnerfamilien
```

Der Benutzer soll den interessierenden Bereich erweitern können.

---

## 8. Ahnenblatt als Master

Ahnenblatt bleibt das zentrale redaktionelle System.

Der vollständige Datenbestand kann Informationen enthalten, die niemals öffentlich werden dürfen.

Beispielsweise:

```text
AHNENBLATT MASTER
│
├── historische Daten
├── lebende Personen
├── Forschungsnotizen
├── vollständige Quellen
├── ungeprüfte Forschungsergebnisse
├── interne Kennzeichnungen
├── private Medien
└── weitere interne Informationen
```

Aus diesem Master soll ein kontrollierter Publikationsbestand entstehen.

---

## 9. Public Export

Es soll ausdrücklich nicht einfach die komplette Ahnenblatt-Datei im Web bereitgestellt werden.

Stattdessen:

```text
AHNENBLATT MASTER
       │
       │ Auswahl / Datenschutz / Redaktion
       ▼
PUBLIC EXPORT
       │
       ▼
öffentliche Daten
       │
       ▼
OFB-Webanwendung
```

Damit wird verhindert, dass interne Informationen versehentlich Teil der öffentlichen Publikation werden.

---

## 10. GEDCOM und XML / GedML

**GEDCOM 5.5.1** ist als primäres Importformat entschieden.

Ahnenblatt unterstützt unter anderem:

- GEDCOM
- XML / GEDCOM 6.0 / GedML
- CSV
- HTML

Die Analyse der echten GEDCOM-Datei hat gezeigt:

- GEDCOM 5.5.1 und GEDCOM 7.0 sind inhaltlich identisch (alle Prüfungen bestanden)
- XML/GedML wurde analysiert und vorerst zurückgestellt
- GEDCOM 5.5.1 ist das primäre Importformat (Viewer-Kompatibilität, geringere Komplexität)

Die Datenpipeline basiert auf GEDCOM 5.5.1.

---

## 11. Eigenes Publikationsformat

Das interne Publikationsmodell ist in `src/models/` implementiert und formatneutral.

Die zentralen Objekte sind:

```text
Person
Family
Event
Source
SourceCitation
Place
Relation
RawData
OFBData
```

Der Zweck ist:

- Datenschutz
- klare Schnittstellen
- effiziente Suche
- schnelle Navigation
- kleine Datenpakete
- Unabhängigkeit von einem konkreten Visualisierer

Das Modell ist abgeschlossen.

---

## 12. Private Erweiterung

Langfristig soll dieselbe technische Grundlage auch für den eigenen privaten Familienstammbaum verwendet werden können.

Dabei sollen zwei vollständig getrennte Datenbestände entstehen:

```text
                Genealogy Presentation Platform
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼
        🏘 Ortsfamilienbuch          👨‍👩‍👧 Familienstammbaum
             PUBLIC                       PRIVATE
                │                           │
          Ahnenblatt-Master           Ahnenblatt-Master
                │                           │
          Public Export              Private Export
                │                           │
                ▼                           ▼
          öffentliche App            geschützte App
```

Der private Familienstammbaum soll nicht die Entwicklung des OFB blockieren.

Er ist als spätere Erweiterung vorgesehen.

---

## 13. Read-only und Sicherheit

Die öffentliche Anwendung soll möglichst einfach und passiv sein.

Idealbild:

```text
Internet
   │
   ▼
HTTPS / nginx
   │
   ▼
statische Webanwendung
   │
   ▼
öffentliche Daten
```

Nicht vorgesehen sind zunächst:

- öffentliche Bearbeitung
- Benutzerregistrierung
- öffentliche Schreib-API
- CMS
- direkte Datenbankadministration
- Zugriff auf die Ahnenblatt-Masterdatei

Das reduziert Komplexität und Angriffsfläche.

---

## 14. Entwicklungsprinzip

Die Entwicklung beginnt nicht mit einer großen Webanwendung.

Der erste technische Schritt war die Analyse eines echten Ahnenblatt-OFB-Exports.

Dabei wurden untersucht:

- GEDCOM 5.5.1 und GEDCOM 7.0
- XML / GedML
- Personen
- Familien
- Quellen
- Orte
- Ereignisse
- Namensvarianten
- Medien
- Datenschutz
- komplexe Familienbeziehungen

Die Datenanalyse ist abgeschlossen. Die Datenarchitektur ist implementiert.

---

## 15. Langfristiges Zielbild

Das langfristige Ziel ist eine kleine, selbstgehostete **Genealogy Presentation Engine** für den otterpi.

Darauf könnten später mehrere getrennte Datenbestände aufsetzen:

```text
                         🦦 otterpi
                             │
                 Genealogy Presentation Engine
                             │
             ┌───────────────┴───────────────┐
             │                               │
             ▼                               ▼
          🏘 OFB                         👨‍👩‍👧 Familie
          PUBLIC                          PRIVATE
             │                               │
         Internet                        LAN / VPN
```

Dabei bleiben die genealogischen Masterdaten außerhalb der Webanwendung.

---

## 16. Aktueller Projektstatus

Das Projekt ist **noch kein fertiges Softwareprojekt**.

Dieses Repository dokumentiert:

- die bisherigen Ideen
- die fachlichen Anforderungen
- die bisherigen Architekturüberlegungen
- betrachtete Technologien
- bekannte Risiken
- offene Fragen
- mögliche Entwicklungsphasen

Die Datenpipeline ist implementiert (Parser, Importer, stabile IDs, Datenschutzfilter, JSON-Exporter). Die Web-Schicht steht noch aus.

---

## 17. Dokumentation

- unter `/docs/` im Repo

### Aktuelle Dokumentation

| Datei | Inhalt |
|---|---|
| `README.md` | Einstieg und Projektüberblick |
| `docs/STATUS.md` | Aktueller Projektstatus |
| `docs/DECISIONS.md` | Architecture Decision Records |
| `docs/CHANGELOG.md` | Changelog |
| `docs/ROADMAP.md` | Entwicklungsphasen und Meilensteine |

### Historische Dokumentation (`docs/legacy/`)

| Datei | Inhalt |
|---|---|
| `docs/legacy/KONZEPT.md` | Fachliches und technisches Gesamtkonzept |
| `docs/legacy/ARCHITEKTUR.md` | Architekturüberlegungen und Entscheidungsstatus |
| `docs/legacy/POC.md` | bisherige Tests, Erkenntnisse und technische Prüfungen |
| `docs/legacy/RESSOURCEN.md` | relevante Werkzeuge, Projekte und Referenzen |
| `docs/legacy/DATENANALYSE.md` | Datenanalyse (gemessene Werte) |
| `docs/legacy/IMPORTVERTRAG.md` | Verbindlicher Importvertrag |
| `docs/legacy/MODELLBESCHREIBUNG.md` | Detaillierte Beschreibung des Datenmodells |
| `docs/legacy/ENTWICKLUNGSSTATUS.md` | Historischer Entwicklungsstand |
| `docs/legacy/IMPORT_IMPLEMENTIERUNG.md` | Importer-Details |
| `src/models/README.md` | Modell-Details (bleibt im Code) |

## Aktueller Projektstatus

**Stand:** v0.4.0 – Datenpipeline abgeschlossen, Web-Schicht begonnen! 196/196 Tests bestanden.

**Details:** siehe `docs/STATUS.md`

**Entscheidungen:** siehe `docs/DECISIONS.md`

**Changelog:** siehe `docs/CHANGELOG.md`

### Nächste Schritte

1. Web-Oberfläche (Personensuche, Personenseiten)
2. SEO-Entscheidung (SPA vs. vorgerendertes HTML)
3. 2D-Visualisierung (Topola)
4. Strukturierte Suche (`surname_variants`, `sex`, `place`)

## Aktueller Stand der Datenanalyse

- **GEDCOM 5.5.1:** Primäres Importformat (final entschieden)
- **GEDCOM 7.0:** Vergleichsformat, inhaltlich identisch mit 5.5.1
- **XML/GedML:** Analysiert und vorerst zurückgestellt
- **Datenanalyse:** Abgeschlossen (vollständige Analyse der echten Datei)

---

## 18. Leitgedanke

Das Projekt soll kein möglichst großes Genealogieportal werden.

Der gewünschte Charakter ist:

> **Digitales historisches Ortsfamilienbuch mit moderner Exploration.**

Ein Besucher soll beispielsweise denken:

```text
„Ich suche diese Person.“
        ↓
      findet sie

„Wie gehört diese Familie zusammen?“
        ↓
      Stammbaum

„Wie hängen die Familien untereinander zusammen?“
        ↓
      Familiennetz / 3D

„Wer lebte damals hier?“
        ↓
      Ort / Zeit

„Woher stammt diese Information?“
        ↓
      Quelle
```

Weniger Funktionen, dafür gute und verständliche Funktionen, sind dem bisherigen Konzept zufolge wichtiger als ein möglichst umfangreiches Genealogieportal.
