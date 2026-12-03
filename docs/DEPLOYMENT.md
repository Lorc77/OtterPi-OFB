# Deployment — OtterPi-OFB

**Ziel:** Öffentliche App + Admin auf dem otterpi.

---

## 1. Überblick

### Architektur

````text
otterpi
├── nginx
│   └── hopfgarten.makki.route64.de → /var/www/hopfgarten/ (statisch)
├── otterpi-ofb-admin (systemd, uvicorn)
│   └── http://otterpi:8001 (LAN-only, Admin-UI + API)
└── /opt/otterpi-ofb/
    ├── src/              (Pipeline + Admin)
    ├── web/              (öffentliche App)
    ├── admin-web/        (Admin-UI)
    ├── build/releases/   (JSON-Releases)
    └── data/             (GEDCOM, falls hochgeladen)
````

### Dateien

| Pfad | Inhalt |
|---|---|
| `/opt/otterpi-ofb/` | Repo (Code, Build, Releases) |
| `/var/www/hopfgarten/` | Öffentliche App (nginx root) |
| `/var/www/hopfgarten/data` | Symlink → aktives Release |
| `/etc/nginx/sites-available/hopfgarten` | nginx-Site |
| `/etc/systemd/system/otterpi-ofb-admin.service` | Admin-Service |

### Services

| Service | Was | Port |
|---|---|---|
| **nginx** | öffentliche App (statisch) | 80/443 |
| **otterpi-ofb-admin** | FastAPI (Admin-UI + API) | 8001 (LAN) |

---

## 2. Voraussetzungen

### Node.js 24

````bash
/opt/node-v24.22.1/bin/node --version   # v24.22.1
/opt/node-v24.22.1/bin/npm --version    # 11.19.1
````

### Python 3.11+

````bash
python3 --version   # 3.13.5
````

### git, nginx, certbot

````bash
git --version
nginx -v
certbot --version
````

---

## 3. Erster Deploy (Schritt für Schritt)

### 3.1 Repo klonen

````bash
sudo mkdir -p /opt/otterpi-ofb
sudo chown makki:makki /opt/otterpi-ofb
git clone --filter=blob:none --sparse https://github.com/Lorc77/OtterPi-OFB.git /opt/otterpi-ofb
cd /opt/otterpi-ofb
git sparse-checkout set --no-cone '/src/' '/web/' '/admin-web/' '/pyproject.toml' '/deploy.sh'
````

### 3.2 venv anlegen + installieren

````bash
python3 -m venv .venv
.venv/bin/pip install -e ".[admin]"
````

**Erklärung:** Installiert die Pipeline + Admin-Dependencies (FastAPI, uvicorn).

### 3.3 Admin-Service (systemd)

**`/etc/systemd/system/otterpi-ofb-admin.service`:**

````ini
[Unit]
Description=OtterPi OFB Admin
After=network.target

[Service]
Type=simple
User=makki
Group=makki
WorkingDirectory=/opt/otterpi-ofb
Environment="PATH=/opt/otterpi-ofb/.venv/bin:/usr/local/bin:/usr/bin:/bin"
ExecStart=/opt/otterpi-ofb/.venv/bin/python -m uvicorn admin.main:app --host 0.0.0.0 --port 8001
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
````

**Aktivieren:**

````bash
sudo systemctl daemon-reload
sudo systemctl enable --now otterpi-ofb-admin
sudo systemctl status otterpi-ofb-admin
````

**Prüfen:** `http://otterpi:8001/docs` (LAN).

### 3.4 Öffentliche App + Admin-UI bauen

````bash
cd /opt/otterpi-ofb/web
/opt/node-v24.22.1/bin/npm ci
/opt/node-v24.22.1/bin/npm run build

cd /opt/otterpi-ofb/admin-web
/opt/node-v24.22.1/bin/npm ci
/opt/node-v24.22.1/bin/npm run build
````

**Erklärung:** Erzeugt `web/dist/` (öffentliche App) und `admin-web/dist/` (Admin-UI). Das Backend liefert `admin-web/dist/` unter `http://otterpi:8001/` aus.

### 3.5 nginx-Root anlegen

````bash
sudo mkdir -p /var/www/hopfgarten
sudo chown makki:makki /var/www/hopfgarten
sudo rsync -a --delete web/dist/ /var/www/hopfgarten/
````

### 3.6 nginx-Site

**`/etc/nginx/sites-available/hopfgarten`:**

````nginx
server {
    listen 80;
    listen [::]:80;
    server_name hopfgarten.makki.route64.de;

    root /var/www/hopfgarten;
    index index.html;

    location / {
        try_files \$uri \$uri/ /index.html;
    }
}
````

**Aktivieren:**

````bash
sudo ln -s /etc/nginx/sites-available/hopfgarten /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
````

### 3.7 Zertifikat (Certbot)

**Voraussetzung:** DNS-Eintrag `hopfgarten.makki.route64.de` → otterpi (A/AAAA).

````bash
sudo certbot --nginx -d hopfgarten.makki.route64.de
````

**Prüfen:** `https://hopfgarten.makki.route64.de/` (App, noch ohne Daten).

### 3.8 Daten (erster Import)

1. **Admin** öffnen: `http://otterpi:8001/` (LAN).
2. **Tab „Import"**: GEDCOM-Pfad eingeben (oder Datei hochladen).
3. **Tab „Datenschutz"**: Filter konfigurieren (optional).
4. **Tab „Export"**: „Exportieren" → ein Release entsteht (`build/releases/<timestamp>/`).
5. **Tab „Releases"**: das neue Release „Aktivieren".

**Erklärung:** Der Admin legt den Symlink `/var/www/hopfgarten/data` → aktives Release an (atomar). Die öffentliche App lädt `/data/...` aus dem aktiven Release.

**Prüfen:** `https://hopfgarten.makki.route64.de/` (mit Daten).

---

## 4. Spätere Updates

### 4.1 Öffentliche App + Admin (Code)

````bash
cd /opt/otterpi-ofb
./deploy.sh
````

**Erklärung:** `git pull` + `pip install -e ".[admin]"` + Build von `web/` und `admin-web/` + Deploy der öffentlichen App + Admin neu starten. Die Daten (`/var/www/hopfgarten/data`) bleiben.

### 4.2 Nur Daten (neuer Export)

1. **Admin**: Import + Export → neues Release.
2. **Tab „Releases"**: das neue Release „Aktivieren".

**Erklärung:** Der Admin biegt den Symlink `/var/www/hopfgarten/data` atomar um. Die öffentliche App nutzt sofort das neue Release (kein Build nötig).

### 4.3 Rollback (Daten)

**Im Admin** (Tab „Releases"): „Aktivieren" klicken → Symlink `/var/www/hopfgarten/data` wird atomar umgebogen.

**Oder manuell:**

````bash
sudo ln -sfn /opt/otterpi-ofb/build/releases/<älteres-release> /var/www/hopfgarten/data
````

---

## 5. Troubleshooting

### Admin nicht erreichbar

````bash
sudo systemctl status otterpi-ofb-admin
sudo journalctl -u otterpi-ofb-admin -n 50
````

### Admin-UI zeigt 404

Prüfen, ob `admin-web/dist/` existiert und der Service neu gestartet wurde:

````bash
ls -la /opt/otterpi-ofb/admin-web/dist/
sudo systemctl restart otterpi-ofb-admin
````

### nginx-Fehler

````bash
sudo nginx -t
sudo tail -20 /var/log/nginx/error.log
````

### Symlink fehlt / falsch

````bash
ls -la /var/www/hopfgarten/data
````

### Berechtigungen (nginx liest Symlink)

````bash
sudo chmod -R o+rX /opt/otterpi-ofb/build/releases
````

**Erklärung:** nginx (`www-data`) muss das Release lesen können.

### Zertifikat erneuern

````bash
sudo certbot renew
````

---

## 6. Wichtige Hinweise

- **GEDCOM**: Die beiden Referenzdateien (`data/Ortsfamilienbuch_Hopfgarten_initial_v551.ged`, `..._v7.ged`) sind bewusst im Repo (Tests/Regression). Sie werden per `sparse-checkout` **nicht** auf den otter gepullt. Der Import erfolgt über den Admin (Datei hochladen oder Pfad angeben).
- **Daten** liegen in `build/releases/` (nicht im Repo).
- **Symlink** `/var/www/hopfgarten/data` → aktives Release. Wird vom Admin (Tab „Releases") verwaltet, nicht mehr manuell.
- **Admin** ist **LAN-only** (`http://otterpi:8001/`). Die UI wird vom FastAPI-Backend ausgeliefert.
- **Admin-UI** wird aus `admin-web/dist/` geliefert (generiert, nicht committen).
- **Deploy-Skript** (`deploy.sh`) aktualisiert Code (öffentliche App + Admin-UI), nicht Daten.
- **`OFB_PUBLIC_DATA_LINK`** (Env-Variable, Default `/var/www/hopfgarten/data`) legt fest, wohin der Release-Symlink zeigt.

---

## 7. Entwicklung (Windows)

Im Dev-Betrieb läuft der Admin lokal. Das „Aktivieren" im Admin funktioniert auch auf Windows:

- **Linux:** Symlink nach `/var/www/hopfgarten/data`.
- **Windows:** Kopie nach `web\public\data` (kein Admin nötig).

**Einmalig setzen** (vor `uvicorn`):

`$env:OFB_PUBLIC_DATA_LINK = "web\public\data"`

Dann kopiert der „Aktivieren"-Button das Release nach `web\public\data`, und der Vite-Dev-Server (`npm run dev` in `web/`) serviert es unter `/data/`.

---

## 8. Deinstallation

Komplette Deinstallation (Service, nginx-Site, Zertifikat optional, Web-Root, Repo):

````bash
cd /opt/otterpi-ofb
./uninstall.sh
````

**Was es macht:**
1. Bestätigung („ja").
2. Admin-Service stoppen, deaktivieren, entfernen.
3. nginx-Site entfernen, nginx neu laden.
4. Zertifikat löschen (optional, per Prompt).
5. Web-Root `/var/www/hopfgarten/` entfernen.
6. Repo `/opt/otterpi-ofb/` entfernen (inkl. venv, build, config).

**Nicht angetastet:** `/var/www/makki` (ACME-Webroot, von anderen Sites genutzt), andere nginx-Sites, andere Zertifikate.

---

## 9. Temporärer Login

Die öffentliche App ist derzeit per **HTTP Basic Auth** geschützt (Details in der nginx-Config auf dem otter). Im LAN ist sie ohne Passwort erreichbar. Der Schutz wird entfernt, sobald die Daten öffentlich sein sollen.