#!/usr/bin/env bash
# Guarda en el repositorio los resultados de una ejecución (sin modificarlos) y los sube a GitHub.
#   bash "Unidad 2/evaluacion2/validacion/guardar.sh" RUN01
set -euo pipefail
RUN="${1:?Indica la ejecución, por ejemplo: RUN01}"
cd "$(dirname "$0")"
[ -d "ejecuciones/$RUN" ] || { echo "No existe validacion/ejecuciones/$RUN" >&2; exit 1; }
# Control de protección: ninguna evidencia puede contener valores de sesión o contraseñas de prueba.
if grep -rqE "lr_session=|Demo-[A-Za-z0-9_-]{6,}" "ejecuciones/$RUN"; then
  echo "ALTO: se encontró un valor sensible en las evidencias de $RUN. No se sube nada." >&2; exit 1
fi
git add "ejecuciones/$RUN"
git commit -m "Unidad 3: resultados de la ejecución $RUN (sin modificar)"
git pull --rebase --quiet
git push
echo "$RUN guardada y subida."
