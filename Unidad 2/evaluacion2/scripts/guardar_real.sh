#!/usr/bin/env bash
# Sube a GitHub, sin modificarlos, los resultados de scripts/validar_real.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
if grep -rqE "lr_session=[A-Za-z0-9_-]{10}|Demo-[A-Za-z0-9_-]{6,}" docs/evidencia/real validacion/ejecuciones 2>/dev/null; then
  echo "ALTO: hay un valor sensible en las evidencias. No se sube nada." >&2; exit 1
fi
git add docs/evidencia/real validacion/ejecuciones
git commit -m "Resultados de la validación sobre el sistema real ($(TZ=America/Santiago date +%F))"
git pull --rebase --quiet
git push
echo "Resultados subidos."
