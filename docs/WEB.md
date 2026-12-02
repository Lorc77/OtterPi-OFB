# Web-Schicht — Architektur

**Stand:** v0.4.0 (Web-Schicht begonnen)
**Gilt für:** öffentliche Web-Oberfläche + Admin

---

## 1. Überblick

Die Web-Schicht besteht aus **zwei Teilen**:

```text
otterpi
├── nginx
│   ├── öffentliche statische Site (read-only)
│   └── Admin-UI (statisch, LAN-only)
├── Python Admin-Backend (FastAPI)
│   ├── Import (GEDCOM → OFBData)
│   ├── Datenschutzfilter (Live-Vorschau)
│   ├── Export (JSON)
│   └── Release-Verwaltung (Rollback)
└── Release-Verzeichnisse (public-data)
```

- **Öffentlich**: statische Svelte-App (read-only).
- **Admin**: FastAPI-Backend + Svelte-UI (LAN-only, später extern mit Login).

---

## 2. Öffentliche Web-Schicht (Svelte)

### Framework: Svelte 5 + Vite

- **Svelte** ist ein **Compiler** (kein Runtime-Framework im Browser).
- Kompiliert zu **Vanilla JavaScript** (~2–3 KB Runtime).
- **Kein otterpi-Overhead** (nur statische Dateien).

### Warum Svelte?

- **Reaktiv** (Formulare, Live-Vorschau, Suche).
- **Klein** (kein Virtual DOM, kompiliert weg).
- **Ergonomisch** (Komponenten, Runes).
- **Ein Stack** für Public + Admin.

### Struktur

```text
web/
  ├── index.html            (Shell)
  ├── src/
  │   ├── App.svelte        (Header, Router, Footer)
  │   ├── main.js           (Einstiegspunkt)
  │   ├── app.css           (Styles)
  │   ├── lib/
  │   │   ├── data.js       (JSON-Loader)
  │   │   ├── router.js     (Client-Router)
  │   │   ├── labels.js     (Labels, formatDate, formatAge)
  │   │   ├── persons.js    (Personen-Map: sex, birth_year, death_year)
  │   │   └── Icon.svelte   (Icon-Komponente)
  │   └── views/
  │       ├── Home.svelte   (Willkommen, Suche, A–Z)
  │       ├── Names.svelte  (Familiennamen unter einem Buchstaben)
  │       ├── Surname.svelte (Personen mit einem Familiennamen)
  │       ├── Person.svelte (Personenseite)
  │       ├── Family.svelte (Familienseite)
  │       ├── Explore.svelte (Shell: Modus-Auswahl, Slider)
  │       ├── TreeView.svelte (Stammbaum: Hourglass, D3)
  │       ├── Sources.svelte
  │       ├── Places.svelte
  │       └── NotFound.svelte
  └── public/
      └── data/             (generierte JSON-Daten)
```

### Datenfluss

```text
Ahnenblatt (Master)
    ↓ GEDCOM-Export
Python-Importer (src/importers/)
    ↓ OFBData
Datenschutzfilter (src/filters/)
    ↓ FilterResult
JSON-Exporter (src/exporters/)
    ↓ JSON (web/public/data/)
Svelte-App (web/)
    ↓ fetch
Browser
```

**Wichtig:** Die JSON-Daten werden **beim Build** (oder manuell) generiert. Sie sind **nicht** Teil des Repos (generiert).

### Icon-System

Zentrale Komponente `web/src/lib/Icon.svelte`:

- **Lucide** (MIT, Inline-SVG) für Person, Geschlecht, Taufe, Begräbnis, Beruf, Wohnort, Quelle, Ort, Datum.
- **Custom-SVGs** im Lucide-Stil für Heirat (Doppelringe), unverheiratet (getrennte Ringe), Geburt (Stern + Sparkle), Tod (lateinisches Kreuz, stroke 2.5).

Verwendung: `<Icon name="birth" /> Geburt`

Icons erben `currentColor` (Akzentfarbe in Überschriften, Textfarbe im Fließtext).

### Geschlechtsfarben

Namen werden nach Geschlecht gefärbt:

- **männlich:** hellblau (`#4a90d9`)
- **weiblich:** rosa (`#d97a9e`)
- **unbekannt:** normale Textfarbe

Die Geschlechts-Map wird aus `graph.json` geladen (`web/src/lib/sexes.js`), einmalig in `App.svelte`.

---

## 3. Admin (FastAPI)

### Struktur: Teil der Haupt-Pipeline

Der Admin ist **Teil der Haupt-Pipeline** (`src/admin/`), **kein** separates Projekt:

````text
src/
  ├── models/
  ├── importers/
  ├── filters/
  ├── exporters/
  └── admin/              ← FastAPI-Backend
      ├── main.py
      ├── config.py
      ├── state.py
      ├── api/
      │   ├── import_.py
      │   ├── preview.py
      │   ├── export.py
      │   ├── releases.py
      │   ├── config.py
      │   └── health.py
      └── services/
          └── releases.py
````

**Vorteil:** Eine venv, kein Path-Hack (der Admin importiert die Pipeline direkt).

### Admin-UI (`admin-web/`)

Separates Svelte-Projekt (LAN-only, getrennt von der öffentlichen App):

````text
admin-web/
  ├── src/
  │   ├── App.svelte        (Shell mit 5 Tabs)
  │   ├── lib/
  │   │   ├── api.js        (API-Client)
  │   │   └── filterConfig.js (gemeinsame Filter-Konfiguration)
  │   └── views/
  │       ├── Import.svelte
  │       ├── Privacy.svelte
  │       ├── Export.svelte
  │       ├── Releases.svelte
  │       └── System.svelte
  └── ...
````

### API-Endpunkte

| Endpunkt | Funktion |
|---|---|
| `POST /api/import` | GEDCOM importieren |
| `POST /api/preview` | Datenschutz-Vorschau |
| `POST /api/export` | JSON exportieren (neues Release) |
| `GET /api/releases` | Releases + aktives Release |
| `POST /api/releases/<name>/activate` | Rollback |
| `GET/PUT /api/config/max-releases` | max. Releases |
| `GET /api/health` | Health-Check |

### Tabs (Admin-UI)

| Tab | Funktion |
|---|---|
| **Import** | GEDCOM importieren, Bericht |
| **Datenschutz** | Filter konfigurieren, Vorschau |
| **Export** | JSON exportieren |
| **Releases** | Liste, Rollback |
| **System** | Health-Check |

### Starten (Entwicklung)

````powershell
# Backend (Repo-Root)
uvicorn admin.main:app --reload --port 8001

# Admin-UI (admin-web/)
cd admin-web
npm run dev -- --port 5174
````

**Port 8001** (Backend), **Port 5174** (UI).

### Deployment (otterpi)

- **Backend**: systemd-Service (`otterpi-ofb-admin.service`), uvicorn auf `0.0.0.0:8001` (LAN).
- **UI**: Das Backend liefert `admin-web/dist/` unter `/` aus (`StaticFiles`-Mount in `src/admin/main.py`, gleiche Origin, kein CORS).
- **API-Client**: `admin-web/src/lib/api.js` nutzt im Dev-Betrieb `http://localhost:8001`, in Produktion relative Pfade (`""`).
- **Zugriff**: LAN-only (`http://otterpi:8001/`, später extern mit Login via nginx-Reverse-Proxy).

**Sicherheit:** Das Admin-Backend hat **Schreibzugriff** (Release-Verzeichnisse). Es muss geschützt sein (LAN, Login).

---

## 4. SEO

### Aktueller Stand: SPA (Client-Rendering)

- Die Svelte-App rendert **client-seitig** aus JSON.
- **SEO schwach** (Suchmaschinen sehen nur die leere Shell).

### Ziel: C-fähig (später Hybrid)

- **Jetzt**: SPA (schnell sichtbar, einfach).
- **Später**: **Hybrid** (vorgerendertes HTML für SEO + JSON für Interaktivität).

### C-fähig designen

- **Daten und Rendering getrennt** (JSON unabhängig von der Darstellung).
- **JS reichert die DOM an** (statt neu zu bauen).
- **Kein Tight Coupling** an SPA.

**Dann** ist der Wechsel auf Hybrid **billig** (nur HTML-Generator ergänzen).

### Wann entscheiden?

- **Jetzt**: SPA (kein SEO).
- **Später** (wenn SEO wichtig wird): Hybrid.

---

## 5. Deployment

### Öffentlich (statisch)

```text
web/dist/  →  /var/www/ofb/  (nginx root)
```

**nginx-Site:**
```nginx
server {
    listen 443 ssl;
    server_name ofb.makki.route64.de;
    root /var/www/ofb;
    index index.html;
    location / {
        try_files \$uri \$uri/ /index.html;  # SPA-Fallback
    }
}
```

**SPA-Fallback:** `try_files ... /index.html` — unbekannte Routen (`/person/...`) werden an `index.html` gegeben (der Client-Router übernimmt).

### Admin (FastAPI)

```text
ofb-admin.makki.route64.de  →  proxy_pass 127.0.0.1:8001
```

**Später** (mit Auth).

### Release-Verwaltung (DEC-026)

```text
/var/www/ofb/
  ├── releases/
  │   ├── 2026-11-23_1200/
  │   ├── 2026-11-24_0900/
  │   └── ...
  └── current -> releases/2026-11-24_0900
```

- **Rollback**: Symlink umbiegen.
- **Letzte 5–10 Releases** behalten.

---

## 6. Offene Punkte / TODO

### Web-Schicht

- [ ] **Styling** (Grundgerüst: lesbar, mobil-freundlich).
- [ ] **Eltern/Partner/Kinder** direkt auf der Personenseite (statt nur Familien-Links).
- [ ] **Visuelle Familienboxen** (Stufe 2).
- [ ] **Netzwerke** (2D/3D, Paten, Trauzeugen).
- [ ] **SEO-Entscheidung** (SPA vs. Hybrid).
- [ ] **Englische Übersetzung** (i18n).

### Admin

- [ ] **FastAPI-Backend** (Import, Filter, Export, Releases).
- [ ] **Admin-UI** (Svelte: Formulare, Live-Vorschau, Release-Liste).
- [ ] **systemd-Service** (`otterpi-ofb-admin.service`).
- [ ] **Auth** (für externen Zugriff).

### Deployment

- [ ] **nginx-Site** (`ofb.makki.route64.de`).
- [ ] **Release-Verwaltung** (Symlink, Rollback).
- [ ] **Build-Pipeline** (JSON generieren + `npm run build` + deploy).

---

## 7. Verweise

- **Web-Entwickler-Guide:** `web/README.md`
- **Entscheidungen:** `docs/DECISIONS.md` (DEC-025, DEC-026, DEC-027, DEC-028)
- **Status:** `docs/STATUS.md`
- **Roadmap:** `docs/ROADMAP.md`