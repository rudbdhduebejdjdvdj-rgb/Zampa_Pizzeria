#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."

BRANCH="ultron/integrated-architecture"
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "ERROR: esta carpeta no es un repositorio Git."
  exit 1
fi
STASHED=0
if [ -n "$(git status --porcelain)" ]; then
  echo "Guardando temporalmente los cambios locales antes de actualizar..."
  git stash push --include-untracked -m "ULTRON automatic backup before update"
  STASHED=1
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

if [ "$STASHED" = "1" ]; then
  if git stash pop; then
    echo "Cambios locales restaurados."
  else
    echo "AVISO: hubo conflictos al restaurar cambios. Tu copia sigue guardada en git stash."
    echo "No ejecutes git stash drop; revisa los conflictos antes."
    exit 1
  fi
fi

echo
echo "Actualización terminada. Tu .env y el entorno virtual existente se han conservado."
echo "Inicia ULTRON con: bash scripts/start_ultron.sh"
