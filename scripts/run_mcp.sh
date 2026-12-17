#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
[ -d .venv ] || { echo "Ejecuta antes bash scripts/install_mac.sh"; exit 1; }
set -a
[ ! -f .env ] || source .env
set +a
source .venv/bin/activate
exec python -m ultron.mcp_server
