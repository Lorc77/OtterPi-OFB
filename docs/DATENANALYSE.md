# Datenanalyse – Exportformate von Ahnenblatt

## Status

Dieses Dokument beschreibt die bisherigen Ergebnisse der Analyse der Exportformate von Ahnenblatt.

**Exportformate im Vergleich:**
- GEDCOM 5.5.1
- GEDCOM 7.0
- Ahnenblatt-XML (GedML)

**Referenzdateien:**
- `data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged` (GEDCOM 5.5.1)
- `data/Ortsfamilienbuch_Hopfgarten_initial_v7.ged` (GEDCOM 7.0)
- XML-Export wurde analysiert, aber als Importformat zurückgestellt

**Ahnenblatt-Version:** 5.01

---

## 1. Vergleich der Exportformate

### 1.1 Dateigrößen

| Format | Dateigröße |
|---|---|
| GEDCOM 5.5.1 | 380 KB |
| GEDCOM 7.0 | 409 KB |
| Ahnenblatt-XML | 409 KB |

### 1.2 Datensatz-Zählung

Die tatsächlich vorliegenden Dateien enthalten:

| Element | GEDCOM 5.5.1 | GEDCOM 7.0 | Ahnenblatt-XML |
|---|---|---|---|
| Personen | 547 | 547 | 547 |
| Familien | 148 | 148 | 148 (strukturell anders) |
| Quellen-Datensätze | 21 | 21 | 115 (nur Verweise) |
| Ortsdatensätze | 23 | 23 | nicht direkt vergleichbar |

### 1.3 Ergebnis der Stichproben-Analyse (12 Testfälle)

Es wurden zwölf repräsentative Datensätze manuell verglichen:

| Kandidat | Name | Ergebnis |
|---|---|---|
| I19 | Baltzer SCHREPFER | Gleich |
| I8 | Hans jun. WALTER | Auffällig (@VOID@) |
| I29 | Hanß APOLEY | Gleich / Umwandlung |
| F82 | Familie MÜLLER/SAUL | Gleich |
| I28 | Ernst Nicolaus AGRICOLA | Gleich / Umwandlung |
| I7 | Nicolaus GELLNER | Umwandlung (Pate) |
| I116 | Christina GELLNER | Umwandlung (Pate) |
| I20 | Johan Nicolaus SCHREPFER | Umwandlung (TODO, Pate) |
| I5 | Hanß MÜLLER | Gleich / Umwandlung |
| L1 | Hopfgarten/Thüringen | Gleich |
| I1 | Catharina SCHELL | Gleich |
| F1 | Familie BECK | Gleich / Umwandlung |

**Kernergebnis:** Die genealogischen Inhalte sind in GEDCOM 5.5.1 und GEDCOM 7.0 weitgehend identisch. Unterschiede betreffen Syntax, Kennungen, Patenmodellierung und leere Quellenverweise.

### 1.4. Ergebnisse der automatisierten Prüfung

### 1.4.1 Grunddaten-Vergleich

- 547 Personen, 148 Familien, 19 Quellen, 23 Orte in beiden Formaten
- Alle IDs stimmen überein

### 1.4.2 Patenanalyse

- 166 strukturierte Patenverknüpfungen in beiden Formaten
- 166 übereinstimmende Verknüpfungen (Person -> Pate -> Ereignis)
- Keine Duplikate, keine ungültigen Zielpersonen
- 39 _GODP-Freitexte, inhaltlich identisch
- 35 Freitexte ohne strukturierte Verknüpfung (separate Auswertung)

### 1.4.3 Referenzprüfung

- 3927 Referenzen in beiden Formaten
- Alle Referenzen gültig
- Keine Gegenreferenz-Warnungen
- Einziger Unterschied: `_ASSO` (5.5.1) vs. `ASSO` (7.0)

### 1.4.4 Status

- ✅ Grunddaten-Vergleich: bestanden
- ✅ Patenanalyse: bestanden
- ✅ Referenzprüfung: bestanden
- ⏳ _GODP-Freitexte: separate Auswertung offen

---

## 2. XML-Export: Bewertung

Der Ahnenblatt-XML-Export wurde analysiert und für den produktiven Import **zurückgestellt**.

### Gründe:

1. **Quellenrepräsentation problematisch:**
   - Alle 115 SourceRec-Datensätze enthalten nur Verweise wie `@S4@` als Titel
   - Eigentliche Quelleninformationen (Titel, Seiten, Qualität) fehlen

2. **Ortskoordinaten fehlen:**
   - Keine Latitude-, Longitude- oder Map-Elemente gefunden

3. **Namensvarianten nicht gleichwertig:**
   - In den untersuchten Fällen nicht strukturiert vorhanden

4. **Auffällige Verknüpfungen:**
   - `BasedOn`-Referenzen zeigen teilweise auf nicht passende Ereignisse

### Status:
- XML wird **archiviert** und nicht aktiv weiterverfolgt
- Kann später als Referenz für Einzelfälle herangezogen werden

---

## 3. GEDCOM 5.5.1 vs. GEDCOM 7.0

### 3.1 Unterschiede in der Syntax

| Merkmal | GEDCOM 5.5.1 | GEDCOM 7.0 |
|---|---|---|
| Personen-ID | `RIN AB:I1` | `EXID AB:I1` + `TYPE https://gedcom.io/terms/v7/RIN#AHN` |
| UID | `_UID ...` | `UID ...` |
| Leere Quelle | `2 SOUR` | `2 SOUR @VOID@` + leere PAGE |
| Pate | `_ASSO @I17@` + `RELA Godparent` | `ASSO @I17@` + `ROLE OTHER` + `PHRASE Godparent` |
| TODO-Priorität | `PRTY 5` | `_PRTY 5` |
| TODO-Beschreibung | `DESC ...` | `_DESC ...` |

### 3.2 Inhaltliche Unterschiede

In den untersuchten Stichproben wurden **keine relevanten inhaltlichen Verluste** festgestellt.

---

## 4. Patenverknüpfungen

### 4.1 Bedeutung für OtterPi-OFB

Patenverknüpfungen sind ein **zentrales Feature**:
- Darstellung eines **Patennetzwerks** zusätzlich zum Familiennetzwerk
- Sichtbarmachung von **sozialen Beziehungen** ohne Blutsverwandtschaft
- Historische Netzwerke im Ort erkennbar machen

### 4.2 Modellierung in den Exportformaten

| Aspekt | GEDCOM 5.5.1 | GEDCOM 7.0 |
|---|---|---|
| Strukturierte Verknüpfung | `_ASSO` + `RELA Godparent` | `ASSO` + `ROLE OTHER` + `PHRASE Godparent` |
| Freitext | `_GODP` | `_GODP` |

### 4.3 Anforderungen an den Importer

| ID | Anforderung | Priorität |
|---|---|---|
| PAT-01 | Patenverknüpfungen aus beiden GEDCOM-Versionen erkennen | Muss |
| PAT-02 | Beide Schreibweisen in denselben internen Beziehungstyp `godparent` überführen | Muss |
| PAT-03 | Verknüpfte Personen-IDs prüfen und ungültige Referenzen protokollieren | Muss |
| PAT-04 | Zuordnung zum Taufeintrag bzw. Ereignis erhalten | Muss |
| PAT-05 | `_GODP`-Freitext vollständig und zusätzlich speichern | Muss |
| PAT-06 | Originale Rollenangabe und Originaldaten für spätere Überprüfung bewahren | Muss |
| PAT-07 | Fehlende oder unbekannte Rollenangaben im Importbericht kennzeichnen | Muss |
| PAT-08 | Doppelte Verknüpfungen erkennen, ohne Originalinformationen zu verwerfen | Muss |
| PAT-09 | Aus den normalisierten Beziehungen ein eigenständiges Paten-Netzwerk erzeugen können | Muss |
| PAT-10 | Anzahl und Inhalt der Patenbeziehungen beider Exporte automatisiert vergleichen | Muss |

### 4.4 Internes Datenmodell (Vorschlag)

```json
{
  "type": "godparent",
  "person": "I7",
  "related_person": "I17",
  "event": "christening",
  "source_format": "GEDCOM 7.0",
  "source_reference": "@S4@",
  "page": "S. 72, #1 links",
  "role_original": "Godparent",
  "role_normalized": "godparent",
  "freetext": "..."
}
```

---

## 5. Nächste Schritte

1. **Automatisierten Vergleich** von GEDCOM 5.5.1 und GEDCOM 7.0 durchführen
2. **Alle Patenverknüpfungen** in beiden Dateien extrahieren und vergleichen
3. **Alle Referenzen** auf Personen, Familien, Quellen und Orte prüfen
4. **Importregeln** für GEDCOM 7.0 definieren
5. **Internes Datenmodell** finalisieren
6. **Importer** entwickeln

---

## 6. Formatentscheidung

### Festlegung

**GEDCOM 5.5.1** wird als primäres Importformat verwendet.

**GEDCOM 7.0** bleibt eine spätere Erweiterungsoption.

### Begründung

1. Viewer-Kompatibilität (Topola, Treemich, Family Plot unterstützen GEDCOM 5.5.1)
2. Inhalte sind identisch (alle Prüfungen bestanden)
3. Geringere Komplexität – ein Parser statt zwei
4. Ahnenblatt unterstützt GEDCOM 7.0 beim Import derzeit nicht

### Konsequenz für die Architektur

- Parser wird nur für GEDCOM 5.5.1 implementiert
- Internes Datenmodell bleibt formatneutral
- GEDCOM-7.0-Import kann später ohne Modelländerung ergänzt werden