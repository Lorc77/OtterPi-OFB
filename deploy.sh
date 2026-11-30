#!/bin/bash
set -e

cd /opt/otterpi-ofb

# 1. Repo aktualisieren
git pull

# 2. Build (Node.js 24)
cd web
/opt/node-v24.22.1/bin/npm install
/opt/node-v24.22.1/bin/npm run build

# 3. Deploy (ohne data/ — die Daten bleiben)
sudo rsync -a --delete --exclude data/ dist/ /var/www/hopfgarten/

# 4. Admin neu starten
sudo systemctl restart otterpi-ofb-admin

echo "Deploy fertig."