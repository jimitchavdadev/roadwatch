#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BE_PID=""
FE_PID=""

cleanup() {
  [ -n "$FE_PID" ] && kill "$FE_PID" >/dev/null 2>&1 || true
  [ -n "$BE_PID" ] && kill "$BE_PID" >/dev/null 2>&1 || true
}
trap cleanup EXIT

cd "$ROOT_DIR/backend"
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 14102 >/tmp/roadwatch-be.log 2>&1 &
BE_PID=$!

for _ in $(seq 1 30); do
  if curl -sf http://127.0.0.1:14102/api/v1/health >/dev/null; then
    break
  fi
  sleep 1
done

cd "$ROOT_DIR/frontend"
npx vite preview --port 13102 --host 127.0.0.1 >/tmp/roadwatch-fe.log 2>&1 &
FE_PID=$!

for _ in $(seq 1 30); do
  if curl -sf http://127.0.0.1:13102 >/dev/null; then
    break
  fi
  sleep 1
done

npx playwright test
