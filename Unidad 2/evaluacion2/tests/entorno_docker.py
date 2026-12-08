"""Modo «docker» de las pruebas: el mismo conjunto de pruebas contra el sistema REAL levantado con docker compose
(MongoDB, Vault y RabbitMQ reales, un contenedor por servicio, borde HTTPS con Caddy).

Se activa con LR_PRUEBAS_ENTORNO=docker (scripts/validar_real.sh lo hace). Ofrece la misma interfaz que el Stack
local (base, seed_password, webhook_secret, stop_service, start_service…), así las pruebas no cambian de lógica:
solo cambia contra qué corren. Los secretos se leen desde Vault (no se inventan): si el sistema no los tiene, la
prueba falla, que es justamente lo que se quiere verificar.
"""
from __future__ import annotations

import json
import os
import ssl
import subprocess
import tempfile
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
INTERNOS = {9000: "inventory", 9100: "orders", 9200: "clients", 8100: "auth", 9300: "payments", 8090: "graphql"}
APP = ["gateway", "auth", "clients", "inventory", "orders", "payments", "graphql"]


def leer_env(path: Path) -> dict:
    out = {}
    if path.exists():
        for linea in path.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.lstrip().startswith("#"):
                k, v = linea.split("=", 1)
                out[k.strip()] = v.strip()
    return out


class DockerStack:
    modo = "docker"

    def __init__(self):
        env = leer_env(ROOT / "deploy" / ".env")
        self.seed_password = env.get("LR_SEED_PASSWORD")
        if not self.seed_password:
            raise RuntimeError("Falta deploy/.env (ejecuta scripts/validar_real.sh)")
        self.stomp_user, self.stomp_password = env.get("STOMP_USER"), env.get("STOMP_PASSWORD")
        self.base = os.environ.get("LR_PRUEBAS_BASE", "https://localhost:8443")
        self.origin = self.base
        self.archivos = ["-f", "deploy/docker-compose.yml", "-f", "deploy/docker-compose.pruebas.yml"]
        self._extra: dict[str, Path] = {}
        ca = os.environ.get("LR_PRUEBAS_CA") or str(ROOT / "validacion" / ".caddy-root.crt")
        self.ca = ca if Path(ca).exists() else None
        self.verify = ssl.create_default_context(cafile=self.ca) if self.ca else True
        self.refrescar_secretos()

    # ------------------------------------------------------------------ docker compose
    def compose(self, *args, extra: Path | None = None, timeout=300, check=True) -> subprocess.CompletedProcess:
        cmd = ["docker", "compose", *self.archivos] + (["-f", str(extra)] if extra else []) + list(args)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        if check and r.returncode != 0:
            raise RuntimeError(f"{' '.join(args)} falló: {r.stderr.strip()[-600:]}")
        return r

    def _estado(self, servicio: str) -> tuple[str, str]:
        out = self.compose("ps", "-a", "--format", "json", servicio, check=False).stdout.strip()
        try:
            filas = json.loads(out) if out.startswith("[") else [json.loads(l) for l in out.splitlines() if l.strip()]
        except ValueError:
            return "", ""
        return (filas[0].get("State", ""), filas[0].get("Health", "")) if filas else ("", "")

    def esperar_sano(self, servicio: str, timeout: float = 120.0):
        fin = time.time() + timeout
        while time.time() < fin:
            estado, salud = self._estado(servicio)
            if estado == "running" and salud in ("", "healthy"):
                return
            time.sleep(1.5)
        raise RuntimeError(f"{servicio} no quedó sano en {timeout:.0f} s ({self._estado(servicio)})")

    def esperar_api(self, timeout: float = 180.0):
        fin = time.time() + timeout
        while time.time() < fin:
            try:
                if httpx.get(f"{self.base}/api/v1/products?limit=1", verify=self.verify, timeout=5).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(2)
        raise RuntimeError("El sistema no respondió por el borde HTTPS")

    # ------------------------------------------------------------------ interfaz común con el Stack local
    def stop_service(self, name: str) -> None:
        self.compose("stop", name)

    def start_service(self, name: str, timeout: float = 120.0, env: dict | None = None) -> None:
        if env:  # reinicio con parámetros distintos: contenedor nuevo con un archivo de ajuste temporal
            f = Path(tempfile.mkstemp(prefix=f"lr-{name}-", suffix=".yml")[1])
            f.write_text("services:\n  " + name + ":\n    environment:\n" +
                         "".join(f'      {k}: "{v}"\n' for k, v in env.items()), encoding="utf-8")
            self._extra[name] = f
            self.compose("up", "-d", "--no-deps", "--force-recreate", name, extra=f)
        elif name in self._extra:  # volver a la configuración de pruebas sin el ajuste temporal
            self._extra.pop(name).unlink(missing_ok=True)
            self.compose("up", "-d", "--no-deps", "--force-recreate", name)
        else:
            self.compose("start", name)
        self.esperar_sano(name, timeout)

    def reiniciar(self, name: str) -> None:
        self.compose("restart", name)
        self.esperar_sano(name)

    def bajar_y_subir(self) -> None:
        """docker compose down (SIN -v: los volúmenes con los datos quedan) y up. Vault en modo desarrollo pierde sus
        secretos: el contenedor bootstrap los vuelve a crear, así que se leen de nuevo."""
        self.compose("down", timeout=300)
        self.compose("up", "-d", timeout=900)
        for s in APP:
            self.esperar_sano(s, 240)
        self.esperar_api()
        self.refrescar_secretos()

    def stop(self) -> None:
        for f in self._extra.values():
            f.unlink(missing_ok=True)

    # ------------------------------------------------------------------ secretos (desde Vault real)
    def _vault(self, refs: list[str]) -> dict:
        script = "; ".join(
            f'printf "%s\\t" "{r}"; vault kv get -address=http://127.0.0.1:8200 -format=json secret/lr/{r} | tr -d "\\n"; echo'
            for r in refs)
        r = self.compose("exec", "-T", "vault", "sh", "-c", f'export VAULT_TOKEN="$VAULT_DEV_ROOT_TOKEN_ID"; {script}', timeout=120)
        out = {}
        for linea in r.stdout.splitlines():
            if "\t" in linea:
                ref, js = linea.split("\t", 1)
                out[ref] = json.loads(js)["data"]["data"]
        return out

    def refrescar_secretos(self) -> None:
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        from topology import EDGES
        refs = ["payments/webhook"] + [f"edge/{a}__{b}" for a, b in EDGES]
        datos = self._vault(refs)
        self.webhook_secret = datos["payments/webhook"]["secret"]
        self.edge_keys = {r.split("/", 1)[1]: d["key"] for r, d in datos.items() if r.startswith("edge/")}

    # ------------------------------------------------------------------ utilidades para pruebas específicas
    def interno(self, metodo: str, puerto: int, ruta: str, headers: dict | None = None) -> tuple[int, dict | None]:
        """Llamada directa a un servicio privado DESDE DENTRO de la red de Docker (desde el contenedor del gateway).
        Desde la máquina anfitriona esos puertos ni siquiera existen."""
        url = f"http://{INTERNOS[puerto]}:{puerto}{ruta}"
        code = ("import httpx,json,sys;a=json.loads(sys.argv[1]);"
                "r=httpx.request(a[0],a[1],json={},headers=a[2],timeout=5);"
                "print(r.status_code);print(r.text)")
        r = self.compose("exec", "-T", "gateway", "python", "-c", code, json.dumps([metodo, url, headers or {}]), check=False)
        lineas = r.stdout.strip().splitlines()
        if not lineas:
            raise RuntimeError(r.stderr[-400:])
        try:
            cuerpo = json.loads("\n".join(lineas[1:]))
        except ValueError:
            cuerpo = None
        return int(lineas[0]), cuerpo

    def todos_los_logs(self) -> str:
        return self.compose("logs", "--no-color", *APP, timeout=120).stdout

    def en_contenedor(self, servicio: str, codigo: str, timeout: float = 60) -> subprocess.CompletedProcess:
        return self.compose("exec", "-T", servicio, "python", "-c", codigo, timeout=timeout, check=False)

    def popen_en_contenedor(self, servicio: str, codigo: str) -> subprocess.Popen:
        cmd = ["docker", "compose", *self.archivos, "exec", "-T", servicio, "python", "-u", "-c", codigo]
        return subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
