#!/usr/bin/env bash
set -euo pipefail

cd /opt/fivalhub

echo "==> Pulling latest main branch..."
git fetch origin main
git checkout main
git pull --ff-only origin main

echo "==> Building and restarting production containers..."
docker compose -f docker-compose.prod.yml up -d --build --remove-orphans

echo "==> Waiting for health checks..."
sleep 5
docker compose -f docker-compose.prod.yml ps

echo "==> Pruning dangling Docker images..."
docker image prune -f

echo "==> Deploy complete!"
