#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -x ".venv/bin/python" ]; then
  echo "No encuentro .venv. Ejecuta primero: bash scripts/install_mac.sh"
  exit 1
fi

if ! curl -fsS --max-time 2 http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "Ollama no responde en http://127.0.0.1:11434."
  echo "Abre Ollama en el Mac y vuelve a ejecutar este comando."
  exit 1
fi

echo "ULTRON iniciando en http://127.0.0.1:8000"
echo "Para detenerlo: Ctrl+C"
exec bash scripts/run.sh
