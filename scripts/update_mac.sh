#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."

BRANCH="ultron/integrated-architecture"
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: esta carpeta no es un repositorio Git."
  exit 1
fi
if [ -n "$(git status --porcelain)" ]; then
  echo "ERROR: hay cambios locales sin guardar."
  echo "Haz una copia/commit de tus cambios antes de actualizar. No se ha modificado nada."
  git status --short
  exit 1
fi

git fetch origin "$BRANCH"
git switch -C "$BRANCH" "origin/$BRANCH"
git pull --ff-only origin "$BRANCH"

if [ ! -x ".venv/bin/python" ]; then
  echo "No existe .venv; creando el entorno con el instalador."
  bash scripts/install_mac.sh
else
  .venv/bin/python -m pip install -r requirements.txt
fi

if [ "${ULTRON_INSTALL_VOICE:-0}" = "1" ]; then
  .venv/bin/python -m pip install -r requirements-voice.txt
fi

echo
echo "Actualización terminada. Tu .env y el entorno virtual existente se han conservado."
echo "Inicia ULTRON con: bash scripts/start_ultron.sh"
