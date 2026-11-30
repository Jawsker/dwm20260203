#!/usr/bin/env bash
# Instala lo necesario para ejecutar la validación de la Unidad 3 dentro del Codespace (una sola vez por Codespace).
#   bash "Unidad 2/evaluacion2/validacion/preparar.sh"
set -euo pipefail
python3 -m pip install --quiet --user "playwright==1.63.0" "httpx>=0.27"
python3 -m playwright install --with-deps chromium
echo
echo "Listo. Ahora ejecuta la validación:"
echo "  cd \"$(cd "$(dirname "$0")/.." && pwd)\" && python3 validacion/ejecutar.py --ejecutor \"Matías Palma\" --restaurar"
