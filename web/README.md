# OFB-Web-Schicht

Die öffentliche Web-Oberfläche des Ortsfamilienbuchs. Gebaut mit **Svelte 5** + **Vite**.

## Voraussetzungen

- **Node.js 24 (LTS)** — [nodejs.org](https://nodejs.org)
- **npm** (kommt mit Node.js)
- **VSCode** + Extension **„Svelte for VS Code"**

Prüfen:
```powershell
node --version   # v24.x.x
npm --version    # 11.x.x
```

## Erste Einrichtung

```powershell
cd web
npm install
```

**Erklärung:** Lädt die Dependencies (Svelte, Vite) in `web/node_modules/`.

## Dev-Server starten

### Nur lokal (Standard)

```powershell
cd web
npm run dev
```

- **Erreichbar:** `http://localhost:5173/`
- **Nur vom Windows-Rechner** (bindet an `127.0.0.1`).

### Im LAN (Handy, Tablet)

```powershell
cd web
npm run dev -- --host
```

- **Erreichbar:** `http://<deine-ip>:5173/` (z. B. `http://192.168.178.20:5173/`)
- **Von anderen Geräten im WLAN** (bindet an `0.0.0.0`).

**Hot Reload:** Änderungen an `.svelte`-Dateien werden sofort im Browser aktualisiert.

**Beenden:** `Strg+C` im Terminal.

## JSON-Daten neu generieren

Die Web-Schicht lädt JSON aus `web/public/data/`. Diese Dateien werden vom **Python-Exporter** erzeugt.

**Im Repo-Root** (nicht in `web/`):

```powershell
python -c "
import sys
sys.path.insert(0, 'src')
from pathlib import Path
from importers import Gedcom551Importer
from filters import PrivacyFilter, PrivacyFilterConfig
from exporters import JsonExporter, JsonExportConfig

importer = Gedcom551Importer()
ofb, report = importer.import_file('data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged')
config = PrivacyFilterConfig(reference_year=2026)
filter_result = PrivacyFilter(config).apply(ofb)
exporter = JsonExporter(JsonExportConfig())
exporter.export(ofb, filter_result, Path('web/public/data'))
print('Fertig.')
"
```

**Erklärung:** Importiert die GEDCOM-Datei, wendet den Datenschutzfilter an und schreibt die JSON-Dateien nach `web/public/data/`.

**Wichtig:** Nach Änderungen am Exporter (z. B. neue Felder) die JSON neu generieren.

## Projektstruktur

```text
web/
  ├── index.html            (HTML-Shell)
  ├── package.json          (Dependencies, Scripts)
  ├── vite.config.js        (Vite-Konfiguration)
  ├── public/
  │   ├── favicon.svg
  │   └── data/             (generierte JSON-Daten, nicht committen)
  └── src/
      ├── App.svelte        (Shell: Header, Router, Footer)
      ├── main.js           (Einstiegspunkt)
      ├── app.css           (Styles)
      ├── lib/
      │   ├── data.js       (JSON-Loader)
      │   └── router.js     (Client-Router)
      └── views/
          ├── Home.svelte   (Suche)
          ├── Person.svelte (Personenseite)
          ├── Family.svelte (Familienseite)
          └── NotFound.svelte
```

## Daten-Loader (`src/lib/data.js`)

| Funktion | Lädt |
|---|---|
| `loadIndex()` | `index.json` (Suchindex) |
| `loadGraph()` | `graph.json` (Netzwerk) |
| `loadPerson(uid)` | `persons/<shard>/<uid>.json` |
| `loadFamily(id)` | `families/<id>.json` |
| `loadPlaces()` | `places.json` |
| `loadSources()` | `sources.json` |
| `loadSourceFreetext()` | `source_freetext.json` |

## Routing (`src/lib/router.js`)

| URL | View |
|---|---|
| `/` | `Home.svelte` (Willkommen, Suche, A–Z) |
| `/names/<letter>` | `Names.svelte` (Familiennamen unter einem Buchstaben) |
| `/name/<surname>` | `Surname.svelte` (Personen mit einem Familiennamen) |
| `/person/<uid>` | `Person.svelte` |
| `/family/<id>` | `Family.svelte` |
| `/explore/<uid>` | `Explore.svelte` (Stammbaum) |
| `/sources` | `Sources.svelte` |
| `/places` | `Places.svelte` |
| (andere) | `NotFound.svelte` |

**Client-Router:** `navigate(path)` ändert die URL ohne Neuladen.

## Svelte 5 — die wichtigsten Runes

- **`$state(...)`** — reaktiver Zustand. Ändert sich der Wert, aktualisiert sich die UI.
- **`$props()`** — Props (Parameter von der Elternkomponente).
- **`$effect(() => {...})`** — Nebeneffekt. Läuft, wenn sich die gelesenen Abhängigkeiten ändern.
- **`$derived(...)`** / **`$derived.by(...)`** — abgeleiteter Wert (berechnet aus anderen).

**Beispiel:**
```svelte
<script>
  let count = \$state(0);              // reaktiv
  let doubled = \$derived(count * 2);  // abgeleitet
</script>

<button onclick={() => count++}>{count} / {doubled}</button>
```

## Header-Suche (`?q=`)

Auf allen Seiten **außer der Startseite** gibt es ein Suchfeld im Header.

**Ablauf:**
1. Du tippst im Header (z. B. auf einer Personenseite).
2. Submit → `/?q=...` (Startseite mit Query).
3. Die Startseite liest `?q=` und füllt das On-the-fly-Feld.

**Warum `?q=`?** Es ist der „Bote", der die Suchanfrage vom Header zur Startseite trägt.

## Datenfluss / Sharding

Die Personendateien liegen **geshardet** (verteilt auf 256 Unterordner):

```text
persons/<shard>/<uid>.json
```

- **Shard** = erste 2 Zeichen der UID (z. B. `37E0D2A3…` → `37/`).
- `loadPerson(uid)` berechnet den Shard automatisch.

**Warum Sharding?** 15.000+ Dateien in einem Ordner sind unhandlich (Backup, Listing). 256 Unterordner sind handlicher.

## Build (für Produktion)

```powershell
cd web
npm run build
```

**Erklärung:** Erzeugt die statischen Dateien in `web/dist/`.

**Inhalt von `dist/`:**
- `index.html` (Shell)
- `assets/` (kompilierte JS/CSS)
- `data/` (JSON, kopiert aus `public/data/`)
- `favicon.svg`

## Deployment (otterpi)

1. **Build** (`npm run build`).
2. **`web/dist/`** auf den otterpi kopieren (z. B. `/var/www/ofb/`).
3. **nginx-Site** (`ofb.makki.route64.de` → `/var/www/ofb/`).

**Details:** siehe `docs/WEB.md`.

## Troubleshooting

### Handy erreicht den Server nicht

- **Gleiches WLAN?** (nicht Gast-WLAN, nicht mobile Daten)
- **Firewall**: Node.js auf **Private** erlauben.
- **Netzwerkprofil**: `Get-NetConnectionProfile` → `NetworkCategory` sollte `Private` sein.
- **`--host`** verwendet? (`npm run dev -- --host`)

### Port 5173 belegt

Vite nimmt automatisch den nächsten freien Port (z. B. 5174). Die URL im Terminal prüfen.

### `node` nicht gefunden

Node.js nicht installiert oder nicht im PATH. Node.js installieren, VSCode neu starten.

### Type-Fehler (JSDoc)

Der Type-Checker meckert bei fehlenden Typen. **JSDoc ergänzen** (nicht `checkJs: false`):
```javascript
/**
 * @param {string} uid
 */
export async function loadPerson(uid) { ... }
```

## Wichtige Hinweise

- **`web/public/data/`** ist **generiert** (nicht committen, in `.gitignore`).
- **`web/node_modules/`** ist **generiert** (nicht committen).
- **`web/dist/`** ist **generiert** (nicht committen).
- **Type-Checking**: aktiv (JSDoc). Fehler sauber beheben.