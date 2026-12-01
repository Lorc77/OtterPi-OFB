#!/bin/bash
set -e

cd /opt/otterpi-ofb

# 1. Repo aktualisieren
git pull

# 2. Python-Abhängigkeiten (venv)
.venv/bin/pip install -e ".[admin]"

# 3. Build öffentliche App (Node.js 24)
cd web
/opt/node-v24.22.1/bin/npm ci
/opt/node-v24.22.1/bin/npm run build
cd ..

# 4. Build Admin-UI (Node.js 24)
cd admin-web
/opt/node-v24.22.1/bin/npm ci
/opt/node-v24.22.1/bin/npm run build
cd ..

# 5. Deploy öffentliche App (ohne data/ — die Daten bleiben)
sudo rsync -a --delete --exclude data/ web/dist/ /var/www/hopfgarten/

# 6. Admin neu starten (liefert admin-web/dist/ aus)
sudo systemctl restart otterpi-ofb-admin

# 7. Health-Check (Admin)
sleep 2
if command -v curl > /dev/null && ! curl -fsS http://127.0.0.1:8001/api/health > /dev/null; then
    echo "FEHLER: Admin antwortet nicht auf /api/health"
    sudo systemctl status otterpi-ofb-admin --no-pager
    exit 1
fi

echo "Deploy fertig."