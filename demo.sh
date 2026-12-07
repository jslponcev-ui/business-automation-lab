#!/usr/bin/env bash
set -euo pipefail
docker compose up -d intake
docker compose run --rm n8n import:workflow --input=/fixtures/n8n-intake.json
docker compose run --rm n8n execute --id=BusinessIntake01
docker compose run --rm n8n execute --id=BusinessIntake01
docker compose exec -T intake python -c 'import sqlite3; db=sqlite3.connect("/data/intake.sqlite"); rows=db.execute("SELECT id,category FROM intake ORDER BY id").fetchall(); assert rows==[("DEMO-01","sales"),("DEMO-02","support")],rows; print("Verified persisted records:",rows)'
