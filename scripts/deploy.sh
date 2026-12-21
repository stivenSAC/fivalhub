#!/usr/bin/env bash
set -euo pipefail

LOCK_FILE="/var/lock/fivalhub-deploy.lock"
exec 200>"$LOCK_FILE"
if ! flock -w 300 200; then
  echo "ERROR: Another deployment is already running (lock timeout)."
  exit 1
fi

cd /opt/fivalhub

echo "==> [1/4] Fetching latest main branch..."
git fetch origin main
git checkout main
git reset --hard origin/main
chmod +x scripts/deploy.sh
echo "Deploying commit: $(git log -1 --oneline)"

echo "==> [2/4] Building and starting production containers..."
docker compose -f docker-compose.prod.yml up -d --build --wait --wait-timeout 300 --remove-orphans

echo "==> [3/4] Verifying local HTTPS healthcheck through Caddy..."
for i in 1 2 3 4 5; do
  if curl -skf --resolve fivalhub.io:443:127.0.0.1 https://fivalhub.io/api/v1/health/ | grep -q '"status":"ok"'; then
    echo "Healthcheck OK!"
    break
  fi
  if [ "$i" -eq 5 ]; then
    echo "ERROR: Local healthcheck failed after 5 attempts!"
    docker compose -f docker-compose.prod.yml ps
    docker compose -f docker-compose.prod.yml logs --tail=30 backend caddy
    exit 1
  fi
  sleep 3
done

echo "==> [4/4] Cleaning up dangling Docker images..."
docker image prune -f >/dev/null
docker compose -f docker-compose.prod.yml ps

echo "==> Deploy complete!"
