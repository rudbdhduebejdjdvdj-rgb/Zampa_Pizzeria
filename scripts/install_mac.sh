#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."

# Reuse the existing environment. Do not silently replace it.
if [ -x ".venv/bin/python" ]; then
  PYTHON=".venv/bin/python"
else
  if command -v python3.12 >/dev/null 2>&1; then PYTHON_BIN="python3.12"
  elif command -v python3.13 >/dev/null 2>&1; then PYTHON_BIN="python3.13"
  elif command -v python3.11 >/dev/null 2>&1; then PYTHON_BIN="python3.11"
  else
    echo "ERROR: ULTRON necesita Python 3.11–3.13. Instala Python 3.12 y repite."
    exit 1
  fi
  "$PYTHON_BIN" -m venv .venv
  PYTHON=".venv/bin/python"
fi

"$PYTHON" - <<'PY'
import sys
if not ((3, 11) <= sys.version_info[:2] < (3, 14)):
    raise SystemExit(f"Python {sys.version.split()[0]} no compatible. Usa Python 3.12.")
print("Python compatible:", sys.version.split()[0])
PY

"$PYTHON" -m pip install --upgrade pip
"$PYTHON" -m pip install -r requirements.txt
if [ "${ULTRON_INSTALL_VOICE:-0}" = "1" ]; then
  "$PYTHON" -m pip install -r requirements-voice.txt
fi
[ -f .env ] || cp .env.example .env
echo "ULTRON preparado. Ollama/Qwen no se reinstalan."
echo "Inicia con: bash scripts/start_ultron.sh"
