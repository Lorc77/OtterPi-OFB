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
  │   │   └── router.js     (Client-Router)
  │   └── views/
  │       ├── Home.svelte   (Suche)
  │       ├── Person.svelte (Personenseite)
  │       ├── Family.svelte (Familienseite)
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

---

## 3. Admin (FastAPI)

### Backend: FastAPI

- **Python** (nutzt die bestehende Pipeline: Importer, Filter, Exporter).
- **FastAPI** (modern, async, Typ-Hints, Auto-Doku).
- **uvicorn** (ASGI-Server).

### Funktionen

| Funktion | Backend-Aufruf |
|---|---|
| **Import** | `Gedcom551Importer.import_file()` |
| **Live-Vorschau** | `PrivacyFilter.apply()` → Zahlen + Gründe |
| **Export** | `JsonExporter.export()` |
| **Release-Verwaltung** | Datei-Operationen (Symlink, Rollback) |

### Architektur (nach BLAST-Muster)

```text
/opt/otterpi-ofb-admin/app/
  ├── src/
  │   └── ofb_admin/
  │       └── main.py         (FastAPI-App)
  ├── .venv/                  (venv)
  └── pyproject.toml

systemd: otterpi-ofb-admin.service
  ├── User=ofb (oder makki)
  ├── WorkingDirectory=/opt/otterpi-ofb-admin/app/src
  ├── EnvironmentFile=/etc/otterpi-ofb-admin/admin.env
  └── ExecStart=.../python -m uvicorn ofb_admin.main:app --host 127.0.0.1 --port 8001
```

**Port 8001** (8000 = BLAST).

### Zugriff

- **Jetzt (LAN-only)**: uvicorn auf `0.0.0.0:8001` (oder LAN-IP), Zugriff `http://otterpi:8001`.
- **Später (extern)**: nginx-Site `ofb-admin.makki.route64.de` → `proxy_pass 127.0.0.1:8001` + Auth.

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