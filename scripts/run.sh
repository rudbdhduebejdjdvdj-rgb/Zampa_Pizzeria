#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[ -d .venv ] || { echo "Ejecuta antes bash scripts/install_mac.sh"; exit 1; }
set -a
[ ! -f .env ] || source .env
set +a
source .venv/bin/activate
echo "Panel ULTRON: http://127.0.0.1:${ULTRON_PORT:-8000}"
exec uvicorn ultron.app:app --host "${ULTRON_HOST:-127.0.0.1}" --port "${ULTRON_PORT:-8000}"
