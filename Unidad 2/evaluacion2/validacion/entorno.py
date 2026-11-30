"""Adaptadores del entorno donde corre la validación.

* DockerEntorno: el sistema real con docker compose (Codespaces o cualquier PC con Docker). Es el entorno de las
  ejecuciones oficiales: MongoDB, Vault y RabbitMQ reales, un contenedor por servicio.
* LocalEntorno: procesos locales con base en memoria (scripts/dev_local.py). Sirve solo para depurar el ejecutor;
  sus resultados NO se usan como evidencia de la Unidad 3 (no hay MongoDB ni Vault reales).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent


def _leer_env(path: Path) -> dict:
    out = {}
    if path.exists():
        for linea in path.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.lstrip().startswith("#"):
                k, v = linea.split("=", 1)
                out[k.strip()] = v.strip()
    return out


class DockerEntorno:
    nombre = "docker"

    def __init__(self, front: str = "http://localhost:8080"):
        self.front = front.rstrip("/")
        env = _leer_env(ROOT / "deploy" / ".env")
        base = env.get("LR_API_BASE", "http://localhost:8000")
        # «same-origin» (Codespaces): el contenedor del sitio reenvía /api/ al gateway; si no, el gateway en su puerto.
        self.api = self.front if base == "same-origin" else "http://localhost:8000"
        self.seed_password = env.get("LR_SEED_PASSWORD") or os.environ.get("LR_SEED_PASSWORD")
        if not self.seed_password:
            raise SystemExit("No encuentro LR_SEED_PASSWORD en deploy/.env. ¿Ejecutaste scripts/codespaces.sh?")
        self.compose = ["docker", "compose", "-f", "deploy/docker-compose.yml"]
        if (ROOT / "deploy" / "docker-compose.codespaces.yml").exists() and os.environ.get("CODESPACE_NAME"):
            self.compose += ["-f", "deploy/docker-compose.codespaces.yml"]

    # ---------------------------------------------------------------- utilidades
    def _run(self, *args, timeout=120, check=True) -> subprocess.CompletedProcess:
        return subprocess.run([*self.compose, *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=check)

    def descripcion(self) -> dict:
        ps = self._run("ps", "-a", "--format", "json", check=False).stdout.strip()
        filas = []
        try:
            filas = json.loads(ps) if ps.startswith("[") else [json.loads(l) for l in ps.splitlines() if l.strip()]
        except ValueError:
            pass
        servicios = [f"{d.get('Service')}: {d.get('State')} {d.get('Health') or ''}".strip() for d in filas]
        imgs = self._run("images", "--format", "json", check=False).stdout
        try:
            lst = json.loads(imgs) if imgs.strip().startswith("[") else [json.loads(l) for l in imgs.splitlines() if l.strip().startswith("{")]
        except ValueError:
            lst = []
        imagenes = sorted({f"{d.get('Repository')}:{d.get('Tag')}" for d in lst})
        docker = subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"], capture_output=True, text=True).stdout.strip()
        return {"tipo": "Docker Compose (componentes reales)", "codespace": os.environ.get("CODESPACE_NAME"),
                "docker": docker, "servicios": servicios, "imagenes": imagenes}

    # ---------------------------------------------------------------- logs y datos
    def logs(self, servicios: list[str], cid: str) -> list[dict]:
        out = self._run("logs", "--no-log-prefix", "--no-color", *servicios, check=False).stdout
        filas = []
        for linea in out.splitlines():
            i = linea.find("{")
            if i < 0:
                continue
            try:
                d = json.loads(linea[i:])
            except ValueError:
                continue
            if cid and d.get("cid") == cid:
                filas.append(d)
        return sorted(filas, key=lambda d: d.get("ts", ""))

    def logs_recientes(self, servicio: str, texto: str, n: int = 3) -> list[dict]:
        out = self._run("logs", "--no-log-prefix", "--no-color", "--tail", "400", servicio, check=False).stdout
        filas = []
        for linea in out.splitlines():
            i = linea.find("{")
            if i >= 0 and texto in linea:
                try:
                    filas.append(json.loads(linea[i:]))
                except ValueError:
                    pass
        return filas[-n:]

    def db(self, expr: str):
        """Evalúa una expresión de mongosh dentro del contenedor mongo y devuelve el resultado (EJSON relajado)."""
        js = f"print(EJSON.stringify(({expr}), {{relaxed: true}}))"
        r = self._run("exec", "-T", "mongo", "sh", "-c",
                      'mongosh --quiet -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --eval "$1"', "sh", js,
                      check=False, timeout=60)
        if r.returncode != 0:
            raise RuntimeError(f"mongosh falló: {r.stderr.strip()[:300]}")
        texto = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "null"
        return json.loads(texto)

    db_disponible = True

    # ---------------------------------------------------------------- fallos controlados
    def detener(self, servicio: str):
        self._run("stop", servicio, timeout=120)

    def iniciar(self, servicio: str):
        self._run("start", servicio, timeout=120)

    def vencer_sesiones(self, user_id: str) -> str:
        n = self.db(f"db.getSiblingDB('auth').sessions.updateMany({{user_id: '{user_id}'}}, "
                    f"{{$set: {{last_seen: new Date(0)}}}}).modifiedCount")
        return f"auth.sessions: last_seen = 1970-01-01 en {n} sesión(es) de {user_id} (simula inactividad > 30 min)"

    def llamada_interna_falsa(self) -> tuple[int, dict]:
        code = ("import httpx,json;r=httpx.post('http://orders:9100/internal/orders',json={},"
                "headers={'X-Edge-Caller':'gateway','X-Edge-Key':'clave-falsa'});print(r.status_code);print(r.text)")
        r = self._run("exec", "-T", "gateway", "python", "-c", code, check=False)
        lineas = r.stdout.strip().splitlines()
        return int(lineas[0]), json.loads(lineas[1])

    def restaurar(self):
        """Estado inicial controlado: borra volúmenes (MongoDB y tokens) y vuelve a levantar con datos ficticios."""
        self._run("down", "-v", timeout=300)
        script = ROOT / "scripts" / "codespaces.sh"
        if os.environ.get("CODESPACE_NAME") and script.exists():
            subprocess.run(["bash", str(script)], cwd=ROOT.parent.parent, check=True, timeout=1200)
        else:
            self._run("up", "--build", "-d", timeout=1200)
        fin = time.time() + 180
        while time.time() < fin:  # el sistema está listo cuando el catálogo responde por la misma ruta que usa el sitio
            try:
                if httpx.get(f"{self.api}/api/v1/products?limit=1", timeout=5).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(3)
        raise SystemExit("El sistema no quedó listo 3 minutos después de restaurar.")

    def cerrar(self):
        pass


class LocalEntorno:
    """Solo para depurar el ejecutor sin Docker. No produce evidencia válida de la Unidad 3."""
    nombre = "local"
    db_disponible = False

    def __init__(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from dev_local import Stack  # noqa: E402
        extra = {"LR_COOKIE_SECURE": os.environ["LR_COOKIE_SECURE"]} if os.environ.get("LR_COOKIE_SECURE") else {}
        self.stack = Stack(overrides={"LR_RATE_LOGIN": "500", "LR_RATE_WRITE": "500", **extra}).start()
        self.seed_password = self.stack.seed_password
        self.api = self.stack.base
        self.front = "http://127.0.0.1:8080"
        self.php = subprocess.Popen(["php", "-S", "127.0.0.1:8080", "-t", str(ROOT / "frontend")],
                                    env={**os.environ, "LR_API_BASE": self.api},
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0)

    def descripcion(self) -> dict:
        return {"tipo": "LOCAL de depuración (base en memoria, secretos por entorno) — no es evidencia de la Unidad 3"}

    def logs(self, servicios, cid):
        filas = []
        for s in servicios:
            p = ROOT / ".local-logs" / f"{s}.log"
            if p.exists():
                for linea in p.read_text(encoding="utf-8", errors="replace").splitlines():
                    i = linea.find("{")
                    if i >= 0:
                        try:
                            d = json.loads(linea[i:])
                        except ValueError:
                            continue
                        if d.get("cid") == cid:
                            filas.append(d)
        return sorted(filas, key=lambda d: d.get("ts", ""))

    def logs_recientes(self, servicio, texto, n=3):
        p = ROOT / ".local-logs" / f"{servicio}.log"
        filas = []
        if p.exists():
            for linea in p.read_text(encoding="utf-8", errors="replace").splitlines():
                i = linea.find("{")
                if i >= 0 and texto in linea:
                    try:
                        filas.append(json.loads(linea[i:]))
                    except ValueError:
                        pass
        return filas[-n:]

    def db(self, expr):
        raise RuntimeError("Sin acceso directo a la base en el entorno local")

    def detener(self, servicio):
        self.stack.stop_service(servicio)

    def iniciar(self, servicio):
        self.stack.start_service(servicio)

    def vencer_sesiones(self, user_id):
        self.stack.stop_service("auth")
        self.stack.start_service("auth")
        return "auth reiniciado (sesiones en memoria perdidas) — equivalente local, no idéntico a la expiración por inactividad"

    def llamada_interna_falsa(self):
        r = httpx.post("http://127.0.0.1:9100/internal/orders", json={},
                       headers={"X-Edge-Caller": "gateway", "X-Edge-Key": "clave-falsa"}, timeout=10)
        return r.status_code, r.json()

    def restaurar(self):
        pass

    def cerrar(self):
        self.php.terminate()
        self.stack.stop()
