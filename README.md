# Digitales Ortsfamilienbuch auf dem otterpi

## Projektstatus

**Status:** Konzept / Architekturplanung

Dieses Repository dokumentiert die bisher entwickelten Überlegungen für ein digitales Ortsfamilienbuch (OFB), das langfristig auf einem Raspberry Pi („otterpi“) selbstgehostet und öffentlich als read-only Anwendung bereitgestellt werden soll.

Das Projekt befindet sich ausdrücklich **noch vor der eigentlichen Implementierungsphase**.

Ziel dieses Repositories ist zunächst die saubere Dokumentation dessen, was bisher erdacht, diskutiert und teilweise durch die Betrachtung bestehender Werkzeuge erprobt wurde.

Die konkrete Softwarearchitektur soll erst auf Basis der dokumentierten Erkenntnisse und der noch ausstehenden technischen Untersuchungen festgelegt werden.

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

Es ist derzeit noch keine endgültige Entscheidung getroffen, welches Exportformat die Grundlage der Datenpipeline werden soll.

Ahnenblatt unterstützt unter anderem:

- GEDCOM
- XML / GEDCOM 6.0 / GedML
- CSV
- HTML

Deshalb soll zunächst empirisch untersucht werden, welche Informationen aus einem realen OFB-Datenbestand tatsächlich in den jeweiligen Formaten erhalten bleiben.

Geplanter Vergleich:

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

Erst danach soll die endgültige Datenpipeline konzipiert werden.

---

## 11. Eigenes Publikationsformat

Unabhängig vom letztlich gewählten Ahnenblatt-Exportformat erscheint ein eigenes internes Publikationsmodell sinnvoll.

Beispielsweise könnten daraus später entstehen:

```text
persons
families
places
sources
events
```

oder ein anderes, später noch zu bestimmendes Datenmodell.

Der Zweck wäre insbesondere:

- Datenschutz
- klare Schnittstellen
- effiziente Suche
- schnelle Navigation
- kleine Datenpakete
- Unabhängigkeit von einem konkreten Visualisierer

Auch diese Struktur ist **noch keine endgültige Architekturentscheidung**.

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

Die Entwicklung soll nicht mit einer großen Webanwendung beginnen.

Der sinnvollste erste technische Schritt ist die Analyse eines echten Ahnenblatt-OFB-Exports.

Dabei soll insbesondere untersucht werden:

- GEDCOM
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

Erst danach soll die eigentliche Datenarchitektur festgelegt werden.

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

Dieses Repository dokumentiert zunächst:

- die bisherigen Ideen
- die fachlichen Anforderungen
- die bisherigen Architekturüberlegungen
- betrachtete Technologien
- bekannte Risiken
- offene Fragen
- mögliche Entwicklungsphasen

Die konkrete Implementierungsarchitektur wird erst nach der Datenanalyse festgelegt.

---

## 17. Dokumentation

- unter /docs/ im Repo

| Datei | Inhalt |
|---|---|
| `README.md` | Einstieg und Projektüberblick |
| `KONZEPT.md` | Fachliches und technisches Gesamtkonzept |
| `ARCHITEKTUR.md` | Architekturüberlegungen und Entscheidungsstatus |
| `POC.md` | bisherige Tests, Erkenntnisse und technische Prüfungen |
| `ROADMAP.md` | mögliche Entwicklungsphasen |
| `RESSOURCEN.md` | relevante Werkzeuge, Projekte und Referenzen |
| `DATENANALYSE.md` | Datenanalyse (aktualisiert mit gemessenen Werten) |
| `IMPORTVERTRAG.md` | Verbindlicher Importvertrag (aktualisiert) |
| `MODELLBESCHREIBUNG.md` | Detaillierte Beschreibung des Datenmodells |
| `ENTWICKLUNGSSTATUS.md` | Aktueller Entwicklungsstand |

## Aktueller Projektstatus

**Stand:** Models fertig (83 Tests bestanden), GEDCOM-Datei vollständig analysiert, Importvertrag aktualisiert

Die GEDCOM-Datei `Ortsfamilienbuch_Hopfgarten_initial_v551.ged` wurde vollständig analysiert. Alle Strukturen sind bestätigt:
- 547 Personen, 148 Familien, 19 Quellen, 23 Orte
- 166 strukturierte Patenverknüpfungen
- 39 _GODP-Freitexte
- 907 PLAC-Knoten mit direkter _LOC-Referenz
- 237 leere SOUR-Referenzen

Der Importvertrag wurde basierend auf diesen Erkenntnissen aktualisiert. Als nächster Schritt wird der GEDCOM-Importer implementiert.

Das Datenmodell in `src/models/` ist abgeschlossen und mit 83 Unit-Tests validiert (laut letztem Testlauf). Der Importvertrag für GEDCOM 5.5.1 ist definiert und fachlich geprüft.

| Dokument | Inhalt |
|----------|--------|
| `docs/IMPORTVERTRAG.md` | Verbindlicher Importvertrag für GEDCOM 5.5.1 |
| `docs/MODELLBESCHREIBUNG.md` | Detaillierte Beschreibung des Datenmodells |
| `docs/ENTWICKLUNGSSTATUS.md` | Aktueller Entwicklungsstand und nächste Schritte |

## Aktueller Stand der Datenanalyse

- **GEDCOM 7.0:** Bevorzugter Importkandidat, noch nicht abschließend validiert
- **GEDCOM 5.5.1:** Vergleichs- und Kontrollformat
- **XML/GedML:** Analysiert und vorerst zurückgestellt
- **Nächster Meilenstein:** Automatisierter Format- und Referenzvergleich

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
