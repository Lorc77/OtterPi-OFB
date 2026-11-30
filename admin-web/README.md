# OFB Admin-UI

Die Admin-Oberfläche des Ortsfamilienbuchs. Gebaut mit **Svelte 5** + **Vite**.

## Voraussetzungen

- **Node.js 24 (LTS)** — [nodejs.org](https://nodejs.org)
- **npm** (kommt mit Node.js)
- **VSCode** + Extension **„Svelte for VS Code"**

## Erste Einrichtung

```powershell
cd admin-web
npm install
```

## Dev-Server starten

```powershell
cd admin-web
npm run dev -- --port 5174
```

**Erreichbarkeit:** `http://localhost:5174/`

**Wichtig:** Port **5174** (nicht 5173 — das ist die öffentliche App).

## Backend

Die Admin-UI ruft das **FastAPI-Backend** auf (`http://localhost:8001`).

**Backend starten** (im Repo-Root):

```powershell
uvicorn admin.main:app --reload --port 8001
```

**CORS:** Das Backend erlaubt `http://localhost:5174` (für die Entwicklung).

## Tabs

| Tab | Funktion |
|---|---|
| **Import** | GEDCOM importieren, Bericht anzeigen |
| **Datenschutz** | Filter konfigurieren, Live-Vorschau |
| **Export** | JSON exportieren (neues Release) |
| **Releases** | Releases auflisten, aktivieren (Rollback) |
| **System** | Health-Check (Disk, Import, Releases) |

## Projektstruktur

```text
admin-web/
  ├── index.html
  ├── package.json
  ├── vite.config.js
  ├── public/
  │   └── favicon.svg
  └── src/
      ├── App.svelte        (Shell mit Tabs)
      ├── main.js
      ├── app.css
      ├── lib/
      │   ├── api.js        (API-Client)
      │   └── filterConfig.js (gemeinsame Filter-Konfiguration)
      └── views/
          ├── Import.svelte
          ├── Privacy.svelte
          ├── Export.svelte
          ├── Releases.svelte
          └── System.svelte
```

## Build (für Produktion)

```powershell
cd admin-web
npm run build
```

**Erklärung:** Erzeugt die statischen Dateien in `admin-web/dist/`.

**Deployment:** Das FastAPI-Backend liefert `admin-web/dist/` aus (gleiche Origin, kein CORS).

## Wichtige Hinweise

- **`admin-web/node_modules/`** ist generiert (nicht committen).
- **`admin-web/dist/`** ist generiert (nicht committen).
- **Type-Checking**: aktiv (JSDoc). Fehler sauber beheben.