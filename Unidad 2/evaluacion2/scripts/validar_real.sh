#!/usr/bin/env bash
# Validación completa sobre el sistema REAL (reentrega de la Evaluación 2 y base de la Unidad 3).
#
#   bash "Unidad 2/evaluacion2/scripts/validar_real.sh" "Matías Palma"
#
# Hace, en orden, y deja todo en docs/evidencia/real/:
#   1. Levanta desde cero el sistema con docker compose (MongoDB, Vault y RabbitMQ reales, borde HTTPS con Caddy).
#   2. Ejecuta TODAS las pruebas automáticas contra esos contenedores (LR_PRUEBAS_ENTORNO=docker), incluidas las de
#      TLS, persistencia (reinicio de MongoDB y down/up), Vault real y RabbitMQ real.
#   3. Repite la medición de carga contra el sistema real, por HTTPS.
#   4. Vuelve a la configuración normal y ejecuta los recorridos desde el navegador (escritorio y móvil) con evidencias.
# Los resultados se guardan tal como salen, aprueben o fallen. Para subirlos: bash scripts/guardar_real.sh
set -uo pipefail
cd "$(dirname "$0")/.."
EJECUTOR="${1:-Matías Palma}"
OUT=docs/evidencia/real
F=(-f deploy/docker-compose.yml -f deploy/docker-compose.pruebas.yml)
mkdir -p "$OUT"
paso() { printf '\n\033[1;35m== %s\033[0m\n' "$*"; }
ESTADO=0

paso "0. Dependencias"
[ -f deploy/.env ] || python3 scripts/init_env.py
python3 -m pip install --quiet --user -r apigateway/requirements.txt -r apigateway/requirements-dev.txt psutil 2>&1 | tail -2
python3 -c "import playwright" 2>/dev/null || bash validacion/preparar.sh

paso "1. Sistema real desde cero (configuración de pruebas)"
docker compose "${F[@]}" down -v --remove-orphans >/dev/null 2>&1
docker compose "${F[@]}" up --build -d || { echo "docker compose up falló"; exit 1; }
for i in $(seq 1 90); do
  docker compose "${F[@]}" cp tls:/data/caddy/pki/authorities/local/root.crt validacion/.caddy-root.crt >/dev/null 2>&1 && break
  sleep 2
done
[ -s validacion/.caddy-root.crt ] || { echo "No se obtuvo el certificado raíz del proxy TLS"; docker compose "${F[@]}" logs tls | tail -20; exit 1; }
python3 - <<'PY' || { echo "El sistema no respondió por HTTPS"; exit 1; }
import ssl, time, httpx
ctx = ssl.create_default_context(cafile="validacion/.caddy-root.crt")
for _ in range(90):
    try:
        if httpx.get("https://localhost:8443/api/v1/products?limit=1", verify=ctx, timeout=5).status_code == 200:
            raise SystemExit(0)
    except httpx.HTTPError:
        pass
    time.sleep(2)
raise SystemExit(1)
PY
{
  echo "Fecha: $(TZ=America/Santiago date --iso-8601=seconds)"
  echo "Ejecutor: $EJECUTOR"
  echo "Commit: $(git rev-parse --short HEAD)"
  echo "Codespace: ${CODESPACE_NAME:-no}"
  echo "Docker: $(docker version --format '{{.Server.Version}}') · Compose: $(docker compose version --short)"
  echo; docker compose "${F[@]}" ps -a --format 'table {{.Service}}\t{{.Image}}\t{{.State}}\t{{.Health}}'
} > "$OUT/entorno.txt"
cat "$OUT/entorno.txt"

paso "2. Pruebas automáticas contra el sistema real"
LR_PRUEBAS_ENTORNO=docker python3 -m pytest tests -v -p no:cacheprovider --junitxml="$OUT/junit.xml" 2>&1 | tee "$OUT/pytest-salida.txt"
[ "${PIPESTATUS[0]}" -eq 0 ] || ESTADO=1

paso "3. Medición de carga sobre el sistema real (por HTTPS)"
python3 scripts/carga.py --docker --segundos 12 --concurrencia 25 > "$OUT/carga-salida.txt" 2>&1 || ESTADO=1
tail -25 "$OUT/carga-real.md" 2>/dev/null || tail -20 "$OUT/carga-salida.txt"

paso "4. Recorridos desde el navegador sobre la configuración normal (validacion/ejecutar.py)"
docker compose "${F[@]}" down -v --remove-orphans >/dev/null 2>&1
python3 validacion/ejecutar.py --ejecutor "$EJECUTOR" --restaurar || ESTADO=1

paso "Resumen"
python3 - <<'PY'
import xml.etree.ElementTree as ET
r = ET.parse("docs/evidencia/real/junit.xml").getroot()
casos = list(r.iter("testcase"))
fall = [c for c in casos if c.find("failure") is not None or c.find("error") is not None]
saltadas = [c for c in casos if c.find("skipped") is not None]
print(f"Pruebas sobre el sistema real: {len(casos) - len(fall) - len(saltadas)} aprobadas, {len(fall)} fallidas, {len(saltadas)} omitidas")
for c in fall:
    print("  FALLA:", c.get("name"))
PY
echo
echo "Evidencias en $OUT y en validacion/ejecuciones/. Para subirlas a GitHub:  bash scripts/guardar_real.sh"
exit $ESTADO
