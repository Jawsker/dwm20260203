#!/usr/bin/env python3
"""Ejecutor de la validación de la Unidad 3: corre las pruebas del protocolo DESDE EL FRONTEND contra el sistema
real y deja un registro de ejecución (RUNxx) con evidencias numeradas.

Uso (en el Codespace, con los contenedores arriba):
    python3 validacion/ejecutar.py --ejecutor "Matías Palma" --restaurar
Opciones:
    --restaurar        reinicia el sistema desde cero (borra la base y vuelve a sembrar datos ficticios) antes de ejecutar
    --pruebas P03,P04  ejecuta solo esas pruebas (por defecto, todas)
    --local            depuración sin Docker (NO produce evidencia válida)

Cada ejecución crea validacion/ejecuciones/RUNxx/ con:
    ejecucion.json     contexto (fecha/hora con zona, ejecutor, versión, entorno, navegador, viewports) y resultados
    evidencias/        E-xx: capturas .png, solicitudes/respuestas depuradas .json, logs por correlación .txt, consultas a MongoDB .json
Los resultados se registran tal como se observan (aprobada/fallida/bloqueada/no ejecutada); nada se corrige a mano.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from entorno import DockerEntorno, LocalEntorno  # noqa: E402
from protocolo import PROTOCOLO_VERSION, PRUEBAS, VISTAS  # noqa: E402

TZ = ZoneInfo("America/Santiago")
SENSIBLES = re.compile(r"^(pass(word)?|pwd|token|access_token|secret|signature|cookie|authorization|x-edge-key|x-provider-signature)$", re.I)
ORDEN = ["P01", "P03", "P04", "P08", "P12", "P11", "P09", "P05", "P06", "P07", "P13", "P14", "P16", "P15", "P02", "P10", "P17"]
ANA, BETO = "ana@ejemplo.cl", "beto@ejemplo.cl"
STAFF, AUDITOR = "tienda@libreyrico.test", "auditoria@libreyrico.test"


class Fallo(Exception):
    """El sistema no cumplió lo esperado (prueba FALLIDA)."""


class Bloqueo(Exception):
    """No se pudo preparar la prueba (prueba BLOQUEADA): no se concluye sobre el criterio."""


def ahora() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def depurar(obj):
    """Quita contraseñas, tokens, cookies y firmas antes de guardar una evidencia."""
    if isinstance(obj, dict):
        return {k: ("[DEPURADO]" if SENSIBLES.search(str(k)) else depurar(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [depurar(x) for x in obj]
    return obj


# ============================================================================== registro de evidencias
class Run:
    def __init__(self, args, env):
        base = HERE / "ejecuciones"
        base.mkdir(exist_ok=True)
        prev = sorted(int(p.name[3:]) for p in base.glob("RUN[0-9][0-9]") if p.is_dir())
        self.num = (prev[-1] + 1) if prev else 1
        self.id = f"RUN{self.num:02d}" + ("-LOCAL" if env.nombre == "local" else "")
        self.dir = base / self.id
        (self.dir / "evidencias").mkdir(parents=True, exist_ok=True)
        self.env = env
        self.resultados = []
        self.contadores = {}
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        sucio = bool(subprocess.run(["git", "status", "--porcelain", "--", ".", ":!validacion/ejecuciones", ":!docs/evidencia"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip())
        self.meta = {"id": self.id, "protocolo": PROTOCOLO_VERSION, "inicio": ahora(), "zona_horaria": "America/Santiago",
                     "ejecutor": args.ejecutor, "commit": commit + ("-modificado" if sucio else ""),
                     "entorno": env.descripcion(), "restaurado_desde_cero": bool(args.restaurar),
                     "vistas": {k: v for k, v in VISTAS.items()}, "valido_como_evidencia": env.nombre == "docker"}

    def evidencia(self, prueba: str, vista: str, tipo: str, descripcion: str, contenido=None, page=None) -> str:
        clave = f"{prueba}{vista}"
        self.contadores[clave] = self.contadores.get(clave, 0) + 1
        eid = f"{self.id}-{clave}-E{self.contadores[clave]:02d}"
        if tipo == "captura":
            ruta = self.dir / "evidencias" / f"{eid}.png"
            page.screenshot(path=str(ruta), full_page=True)
        else:
            ext = "txt" if tipo == "log" else "json"
            ruta = self.dir / "evidencias" / f"{eid}.{ext}"
            if tipo == "log":
                ruta.write_text("\n".join(f"{d.get('ts','')}  {d.get('service',''):<9} cid={d.get('cid','')}  "
                                          f"{d.get('level','')[:1]}  {d.get('msg','')}" for d in contenido) + "\n", encoding="utf-8")
            else:
                ruta.write_text(json.dumps(depurar(contenido), indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        self.actual["evidencias"].append({"id": eid, "tipo": tipo, "descripcion": descripcion,
                                          "archivo": str(ruta.relative_to(HERE))})
        return eid

    def guardar(self):
        self.meta["fin"] = ahora()
        self.meta["resultados"] = self.resultados
        (self.dir / "ejecucion.json").write_text(json.dumps(self.meta, indent=2, ensure_ascii=False), encoding="utf-8")


# ============================================================================== red del navegador
class Red:
    """Registra las solicitudes a /api/v1 hechas por la página (para vincular acción → solicitud → correlación)."""

    def __init__(self, page):
        self.items = []
        page.on("requestfinished", self._fin)
        page.on("requestfailed", lambda req: self.items.append(
            {"metodo": req.method, "ruta": self._ruta(req.url), "estado": "fallida (red)", "error": req.failure}) if "/api/v1/" in req.url else None)

    @staticmethod
    def _ruta(url):
        i = url.find("/api/v1/")
        return url[i:] if i >= 0 else url

    def _fin(self, req):
        if "/api/v1/" not in req.url:
            return
        try:
            resp = req.response()
        except Exception:
            resp = None
        if resp is None:
            return
        try:
            cuerpo_req = json.loads(req.post_data) if req.post_data else None
        except ValueError:
            cuerpo_req = req.post_data
        try:
            cuerpo_resp = resp.json()
        except Exception:
            cuerpo_resp = None
        h = resp.headers
        self.items.append({"metodo": req.method, "ruta": self._ruta(req.url), "estado": resp.status,
                           "correlacion": h.get("x-correlation-id"),
                           "idempotency_key": req.headers.get("idempotency-key"),
                           "solicitud": cuerpo_req, "respuesta": cuerpo_resp,
                           "set_cookie": "presente (valor depurado)" if "set-cookie" in h else None})

    def buscar(self, metodo, patron):
        return [x for x in self.items if x["metodo"] == metodo and re.search(patron, x["ruta"])]

    def ultimo(self, metodo, patron):
        r = self.buscar(metodo, patron)
        return r[-1] if r else None


# ============================================================================== contexto de pruebas
class Contexto:
    def __init__(self, run: Run, browser, env):
        self.run, self.browser, self.env = run, browser, env
        self.compartido = {}
        self.contextos = []

    def navegador(self, vista: str):
        conf = VISTAS[vista]
        if conf["emulacion"]:
            ctx = self.browser.new_context(**self.pw.devices[conf["emulacion"]], locale="es-CL", timezone_id="America/Santiago")
        else:
            ctx = self.browser.new_context(viewport=conf["viewport"], locale="es-CL", timezone_id="America/Santiago")
        dist = os.environ.get("BOOTSTRAP_DIST")
        if dist:  # solo depuración local sin Internet
            def cdn(route):
                u = route.request.url
                if u.endswith("bootstrap.min.css"):
                    route.fulfill(path=dist + "/css/bootstrap.min.css", content_type="text/css")
                elif u.endswith("bootstrap.bundle.min.js"):
                    route.fulfill(path=dist + "/js/bootstrap.bundle.min.js", content_type="application/javascript")
                else:
                    route.abort()
            ctx.route("**/cdn.jsdelivr.net/**", cdn)
            ctx.route("**/fonts.g*/**", lambda r: r.abort())
        self.contextos.append(ctx)
        page = ctx.new_page()
        page.set_default_timeout(20000)
        return ctx, page, Red(page)

    def entrar(self, page, correo: str, destino: str = "mis-pedidos.php"):
        """Inicia sesión desde la interfaz (modal de acceso que abre la pantalla protegida)."""
        page.goto(f"{self.env.front}/{destino}")
        page.wait_for_selector("#accesoModal.show")
        page.fill("#loginEmail", correo)
        page.fill("#loginPwd", self.env.seed_password)
        page.click("#panelLogin button[type=submit]")
        page.wait_for_selector("#accesoModal", state="hidden")
        page.wait_for_function("() => window.LR && LR.session && LR.session.user")

    def api(self, ctx, metodo, ruta, cuerpo=None):
        """Llamada a la API desde la página del contexto, con su sesión (para preparar y verificar; no reemplaza la
        acción en la interfaz). Se hace con fetch dentro del navegador para usar exactamente la misma cookie."""
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if not page.url.startswith("http"):
            page.goto(f"{self.env.front}/index.php")
        r = page.evaluate("""async ([url, metodo, cuerpo]) => {
            const op = {method: metodo, credentials: 'include', headers: {}};
            if (cuerpo !== null) { op.headers['Content-Type'] = 'application/json'; op.body = JSON.stringify(cuerpo); }
            const resp = await fetch(url, op);
            let body = null; try { body = await resp.json(); } catch (e) {}
            return {status: resp.status, body, cid: resp.headers.get('x-correlation-id')};
        }""", [f"{self.env.api}/api/v1{ruta}", metodo, cuerpo])
        return r["status"], r["body"], r["cid"]

    def db(self, expr):
        if not self.env.db_disponible:
            return None
        return self.env.db(expr)

    def esperar_api_ok(self, ctx, ruta="/products?limit=1", segundos=90):
        fin = time.time() + segundos
        while time.time() < fin:
            st, _, _ = self.api(ctx, "GET", ruta)
            if st == 200:
                return True
            time.sleep(2)
        return False

    def cerrar_contextos(self):
        for c in self.contextos:
            try:
                c.close()
            except Exception:
                pass
        self.contextos = []


def exigir(cond, msg):
    if not cond:
        raise Fallo(msg)


def digitos(texto: str) -> int:
    d = re.sub(r"\D", "", texto or "")
    return int(d) if d else -1


# ============================================================================== pruebas
def p01(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    page.goto(f"{c.env.front}/productos.php")
    page.wait_for_selector("#catalogoGrid .lr-card")
    tarjetas = page.eval_on_selector_all("#catalogoGrid .lr-card", "els => els.map(e => ({nombre: e.querySelector('h5').textContent, precio: e.querySelector('.lr-price').textContent, cat: e.dataset.categoria}))")
    ev("captura", "Catálogo cargado", page=page)
    st, api, cid = c.api(ctx, "GET", "/products?limit=100")
    ev("json", f"GET /api/v1/products (correlación {cid})", {"estado": st, "respuesta": api})
    esperado = sorted((p["nombre"], p["precio"]) for p in api["items"])
    visto = sorted((t["nombre"], digitos(t["precio"])) for t in tarjetas)
    ev("json", "Comparación pantalla vs API (nombre, precio)", {"pantalla": visto, "api": esperado})
    exigir(len(tarjetas) == 12 and visto == esperado, f"pantalla {len(tarjetas)} tarjetas; coincidencia={visto == esperado}")
    page.click("[data-filtro='panes']")
    cats = page.eval_on_selector_all("#catalogoGrid .lr-card", "els => els.map(e => e.dataset.categoria)")
    ev("captura", "Filtro «Panes» aplicado", page=page)
    n_api = sum(1 for p in api["items"] if p["categoria"] == "panes")
    exigir(cats and set(cats) == {"panes"} and len(cats) == n_api, f"filtro: {len(cats)} tarjetas {set(cats)}; API panes={n_api}")
    return f"12 tarjetas iguales a la API; filtro Panes muestra {len(cats)} de {n_api} panes."


def p02(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.env.detener("inventory")
    try:
        page.goto(f"{c.env.front}/productos.php")
        page.wait_for_selector("#catalogoEstado button:has-text('Reintentar')", timeout=30000)
        n_tarjetas = page.locator("#catalogoGrid .lr-card").count()
        ev("captura", "Catálogo con inventory detenido", page=page)
        fallo = red.ultimo("GET", r"/products")
        ev("json", "Solicitud del catálogo durante la caída", fallo)
        if fallo and fallo.get("correlacion"):
            ev("log", "Log del gateway para esa solicitud", c.env.logs(["gateway"], fallo["correlacion"]))
        exigir(n_tarjetas == 0 and fallo and fallo["estado"] in (502, 503, 504),
               f"tarjetas={n_tarjetas}; estado={fallo and fallo['estado']}")
    finally:
        c.env.iniciar("inventory")
    if not c.esperar_api_ok(ctx):
        raise Bloqueo("inventory no volvió a responder en 90 s")
    page.click("#catalogoEstado button:has-text('Reintentar')")
    page.wait_for_selector("#catalogoGrid .lr-card")
    n = page.locator("#catalogoGrid .lr-card").count()
    ev("captura", "Catálogo recuperado tras «Reintentar»", page=page)
    exigir(n == 12, f"tras reintentar hay {n} tarjetas")
    return f"Error {fallo['estado']} con mensaje y «Reintentar»; tras reiniciar inventory, 12 tarjetas."


def _armar_y_confirmar(c, page, items: dict):
    page.goto(f"{c.env.front}/productos.php")
    page.wait_for_selector("#catalogoGrid .lr-card")
    for pid, n in items.items():
        for _ in range(n):
            page.click(f"[data-agregar='{pid}']")
    page.click("#btnConfirmar")


def p03(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    antes = c.db("db.getSiblingDB('orders').orders.countDocuments({user_id: 'u_ana'})")
    _armar_y_confirmar(c, page, {"p01": 2, "p05": 1})
    page.wait_for_url("**/pago.php*")
    page.wait_for_selector("#pagoContenido:not(.d-none)")
    ev("captura", "Pantalla de pago tras confirmar", page=page)
    sol = red.ultimo("POST", r"/api/v1/orders$")
    exigir(sol is not None, "no se registró POST /api/v1/orders")
    ev("json", "POST /api/v1/orders: solicitud y respuesta", sol)
    items_env = (sol["solicitud"] or {}).get("items", [])
    solo_ids = all(set(i) == {"product_id", "qty"} for i in items_env) and set(sol["solicitud"]) <= {"items", "notes"}
    st, cat, _ = c.api(ctx, "GET", "/products?limit=100")
    precio = {p["id"]: p["precio"] for p in cat["items"]}
    total_esperado = precio["p01"] * 2 + precio["p05"]
    orden = sol["respuesta"] or {}
    c.compartido[f"pedido_{v}"] = orden.get("id")
    c.compartido[f"total_{v}"] = orden.get("total")
    cid = sol["correlacion"]
    logs = c.env.logs(["gateway", "auth", "orders", "inventory"], cid)
    ev("log", f"Logs de gateway, auth, orders e inventory con correlación {cid}", logs)
    servicios = sorted({d["service"] for d in logs})
    doc = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{orden.get('id')}'}}, {{status: 1, total: 1, user_id: 1, items: 1}})")
    res = c.db(f"db.getSiblingDB('inventory').reservations.findOne({{_id: '{orden.get('id')}'}})")
    despues = c.db("db.getSiblingDB('orders').orders.countDocuments({user_id: 'u_ana'})")
    if c.env.db_disponible:
        ev("json", "MongoDB: pedido, reserva y conteo de pedidos de u_ana", {"pedido": doc, "reserva": res, "conteo_antes": antes, "conteo_despues": despues})
    exigir(solo_ids, f"la solicitud incluye campos distintos de product_id/qty: {sol['solicitud']}")
    exigir(sol["estado"] == 201 and orden.get("total") == total_esperado, f"estado {sol['estado']}; total {orden.get('total')} vs esperado {total_esperado}")
    exigir(servicios == ["auth", "gateway", "inventory", "orders"], f"servicios con la correlación: {servicios}")
    if c.env.db_disponible:
        exigir(doc and doc["total"] == total_esperado and doc["status"] == "awaiting_payment" and doc["user_id"] == "u_ana",
               f"documento en la base: {doc}")
        exigir(res and res.get("status") == "active", f"reserva: {res}")
        exigir(despues == antes + 1, f"pedidos de u_ana {antes} → {despues}")
    c.compartido[f"pagina_pago_{v}"] = (ctx, page, red)
    c.compartido[f"ref_{v}"] = re.search(r"ref=([^&]+)", page.url).group(1)
    return (f"Pedido {orden.get('id')} 201, total {total_esperado} = Σ precios API; solicitud solo con ids y cantidades; "
            f"correlación {cid} en {', '.join(servicios)}" + ("; base: awaiting_payment y reserva activa." if c.env.db_disponible else "."))


def p04(c: Contexto, v: str, ev):
    if f"pagina_pago_{v}" not in c.compartido:
        raise Bloqueo("depende de P03 en la misma vista, que no dejó un pedido")
    ctx, page, red = c.compartido[f"pagina_pago_{v}"]
    oid = c.compartido[f"pedido_{v}"]
    page.click("#btnAprobar")
    page.wait_for_selector("#pagoResultado .alert-success", timeout=30000)
    badge = page.inner_text("#pagoBadge")
    ev("captura", "Pago aprobado", page=page)
    dec = red.ultimo("POST", r"sandbox-decision")
    ev("json", "POST sandbox-decision: solicitud y respuesta", dec)
    if dec and dec.get("correlacion"):
        ev("log", "Logs de payments y orders para la confirmación", c.env.logs(["gateway", "payments", "orders", "inventory"], dec["correlacion"]))
    doc = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{oid}'}}, {{status: 1, total: 1, payment: 1}})")
    if c.env.db_disponible:
        ev("json", "MongoDB: pedido tras el pago", doc)
    page.reload()
    page.wait_for_selector("#pagoContenido:not(.d-none)")
    tras_recarga = page.inner_text("#pagoBadge")
    ev("captura", "Pago tras recargar la página", page=page)
    ctx2, page2, _ = c.navegador(v)
    c.entrar(page2, ANA)
    page2.wait_for_selector(f"[data-pedido='{oid}']")
    texto = page2.inner_text(f"[data-pedido='{oid}']")
    ev("captura", "Mis pedidos en una sesión nueva", page=page2)
    exigir("Pagado" in badge, f"insignia tras aprobar: {badge}")
    if c.env.db_disponible:
        exigir(doc and doc["status"] == "paid", f"base: {doc}")
    exigir("Pagado" in tras_recarga and "Pagado" in texto, f"recarga: {tras_recarga}; sesión nueva: {texto[:80]}")
    return f"«Pagado» en pantalla, tras recargar y en sesión nueva" + ("; base status=paid." if c.env.db_disponible else ".")


def p05(c: Contexto, v: str, ev):
    sctx, spage, _ = c.navegador(v)
    c.entrar(spage, STAFF, "admin.php")
    st, inv, _ = c.api(sctx, "GET", "/admin/products?limit=100")
    if st != 200:
        raise Bloqueo(f"no se pudo leer el inventario como personal ({st})")
    p9 = next(p for p in inv["items"] if p["id"] == "p09")
    original = p9["stock"]
    st, _, _ = c.api(sctx, "PUT", "/admin/products/p09/stock", {"stock": p9.get("reservado", 0) + 1})
    if st != 200:
        raise Bloqueo(f"no se pudo fijar el stock de preparación ({st})")
    try:
        ctx, page, red = c.navegador(v)
        c.entrar(page, ANA)
        antes = c.db("db.getSiblingDB('orders').orders.countDocuments({status: {$ne: 'rejected'}})")
        _armar_y_confirmar(c, page, {"p09": 2})
        page.wait_for_selector("text=No alcanza el stock")
        ev("captura", "Mensaje de stock insuficiente", page=page)
        sol = red.ultimo("POST", r"/api/v1/orders$")
        ev("json", "POST /api/v1/orders rechazado", sol)
        despues = c.db("db.getSiblingDB('orders').orders.countDocuments({status: {$ne: 'rejected'}})")
        st, inv2, _ = c.api(sctx, "GET", "/admin/products?limit=100")
        p9b = next(p for p in inv2["items"] if p["id"] == "p09")
        ev("json", "Estado de p09 y conteo de pedidos", {"p09_antes": p9, "p09_despues": p9b, "pedidos_antes": antes, "pedidos_despues": despues})
        exigir(sol and sol["estado"] == 409 and (sol["respuesta"] or {}).get("error", {}).get("code") == "insufficient_stock",
               f"respuesta: {sol and sol['estado']}")
        exigir(p9b["reservado"] == p9.get("reservado", 0), f"reservado cambió: {p9.get('reservado')} → {p9b['reservado']}")
        if c.env.db_disponible:
            exigir(despues == antes, f"pedidos {antes} → {despues}")
    finally:
        c.api(sctx, "PUT", "/admin/products/p09/stock", {"stock": original})
    return "409 insufficient_stock con mensaje en pantalla; sin pedido activo nuevo (solo queda el registro «rejected» de la saga) ni reserva; stock restaurado."


def p06(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    antes = c.db("db.getSiblingDB('orders').orders.countDocuments({user_id: 'u_ana'})")
    estado = {"cortes": 0, "primera": None, "claves": []}

    def interceptar(route):
        req = route.request
        if req.method == "POST":
            estado["claves"].append(req.headers.get("idempotency-key"))
            if estado["cortes"] == 0:
                estado["cortes"] += 1
                resp = route.fetch()               # el servidor SÍ procesa la solicitud…
                estado["primera"] = resp.json()
                route.abort("connectionreset")     # …pero la respuesta no llega al navegador
                return
        route.continue_()

    page.route("**/api/v1/orders", interceptar)
    _armar_y_confirmar(c, page, {"p02": 1})
    page.wait_for_selector("text=No pudimos confirmar tu pedido")
    ev("captura", "Primer intento: respuesta perdida", page=page)
    page.click("#btnConfirmar")
    page.wait_for_url("**/pago.php*")
    oid = re.search(r"order=([^&]+)", page.url).group(1)
    ev("captura", "Segundo intento: pantalla de pago", page=page)
    despues = c.db("db.getSiblingDB('orders').orders.countDocuments({user_id: 'u_ana'})")
    ev("json", "Claves de idempotencia, pedido del primer intento (respuesta que no llegó) y del segundo",
       {"idempotency_keys": estado["claves"], "pedido_primer_intento": estado["primera"], "pedido_segundo_intento": oid,
        "conteo_antes": antes, "conteo_despues": despues})
    exigir(len(estado["claves"]) == 2 and estado["claves"][0] == estado["claves"][1], f"claves: {estado['claves']}")
    exigir(estado["primera"] and estado["primera"].get("id") == oid, f"{estado['primera'] and estado['primera'].get('id')} vs {oid}")
    if c.env.db_disponible:
        exigir(despues == antes + 1, f"pedidos de u_ana {antes} → {despues}")
    return f"Mismo pedido {oid} en ambos intentos con la misma Idempotency-Key" + ("; un solo pedido nuevo en la base." if c.env.db_disponible else ".")


def p07(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    _armar_y_confirmar(c, page, {"p03": 1})
    page.wait_for_url("**/pago.php*")
    page.wait_for_selector("#pagoContenido:not(.d-none)")
    oid = re.search(r"order=([^&]+)", page.url).group(1)
    page.click("#btnRechazar")
    page.wait_for_selector("text=El pago fue rechazado", timeout=30000)
    ev("captura", "Pago rechazado", page=page)
    ev("json", "POST sandbox-decision (reject)", red.ultimo("POST", r"sandbox-decision"))
    doc = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{oid}'}}, {{status: 1, payment: 1}})")
    st, api, _ = c.api(ctx, "GET", f"/orders/{oid}")
    ev("json", "Pedido tras el rechazo (API autorizada y MongoDB)", {"api": api, "mongo": doc})
    exigir(api and api["status"] == "awaiting_payment" and api["payment"]["status"] == "failed", f"API: {api}")
    if c.env.db_disponible:
        exigir(doc and doc["status"] == "awaiting_payment" and doc["payment"]["status"] == "failed", f"base: {doc}")
    return f"Aviso de rechazo; pedido {oid} sigue awaiting_payment con pago failed."


def p08(c: Contexto, v: str, ev):
    oid = c.compartido.get(f"pedido_{v}")
    if not oid:
        raise Bloqueo("depende de P03 en la misma vista")
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    page.wait_for_selector(f"[data-pedido='{oid}']")
    texto = page.inner_text(f"[data-pedido='{oid}']")
    ev("captura", "Mis pedidos", page=page)
    gql = red.buscar("POST", r"/api/v1/graphql$")
    ev("json", "Solicitudes GraphQL de la pantalla", gql)
    if gql and gql[-1].get("correlacion"):
        ev("log", "Log de graphql, orders e inventory para la consulta", c.env.logs(["graphql", "orders", "inventory"], gql[-1]["correlacion"]))
    directas = [x["ruta"] for x in red.items if re.search(r"/api/v1/(orders|products)", x["ruta"])]
    doc = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{oid}'}}, {{status: 1, total: 1}})")
    if c.env.db_disponible:
        ev("json", "MongoDB: pedido mostrado", doc)
    exigir(len(gql) == 1 and not directas, f"graphql={len(gql)}; llamadas directas={directas}")
    exigir(str(c.compartido[f"total_{v}"]) in re.sub(r"\D", "", texto) and "Pagado" in texto, f"tarjeta: {texto[:120]}")
    if c.env.db_disponible:
        exigir(doc["status"] == "paid" and doc["total"] == c.compartido[f"total_{v}"], f"base: {doc}")
    return f"Una consulta GraphQL; el pedido {oid} se muestra «Pagado» con el total de la base."


def p09(c: Contexto, v: str, ev):
    oid = c.compartido.get("pedido_E")
    ctx, page, red = c.navegador(v)
    page.goto(f"{c.env.front}/mis-pedidos.php")
    page.wait_for_selector("#accesoModal.show")
    ev("captura", "Mis pedidos sin sesión", page=page)
    aviso = page.inner_text("body")
    st, body, cid = c.api(ctx, "GET", f"/orders/{oid or 'LR-00000000'}")
    ev("json", f"GET /api/v1/orders/{{id}} sin sesión (correlación {cid})", {"estado": st, "respuesta": body})
    exigir("Inicia sesión" in aviso, f"aviso: {aviso[:120]}")
    exigir(st == 401 and "total" not in json.dumps(body or {}), f"API {st}: {body}")
    return "Modal de acceso y aviso; API 401 sin datos del pedido."


def p10(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    page.goto(f"{c.env.front}/productos.php")
    page.wait_for_selector("#catalogoGrid .lr-card")
    page.click("[data-agregar='p04']")
    antes = c.db("db.getSiblingDB('orders').orders.countDocuments({user_id: 'u_ana'})")
    nota = c.env.vencer_sesiones("u_ana")
    ev("json", "Preparación: sesión vencida", {"accion": nota})
    page.click("#btnConfirmar")
    page.wait_for_selector("#accesoModal.show, #pedidoEstado .alert-danger, #pedidoEstado .alert-warning", timeout=20000)
    page.wait_for_timeout(800)
    modal = page.locator("#accesoModal.show").count() > 0
    ev("captura", "Interfaz tras confirmar con la sesión vencida", page=page)
    sol = red.ultimo("POST", r"/api/v1/orders$")
    ev("json", "POST /api/v1/orders con sesión vencida", sol)
    if sol and sol.get("correlacion"):
        ev("log", "Log de gateway y auth para esa solicitud", c.env.logs(["gateway", "auth"], sol["correlacion"]))
    despues = c.db("db.getSiblingDB('orders').orders.countDocuments({user_id: 'u_ana'})")
    if c.env.db_disponible:
        ev("json", "Conteo de pedidos de u_ana", {"antes": antes, "despues": despues})
    exigir(sol and sol["estado"] == 401, f"estado de la API: {sol and sol['estado']}")
    if c.env.db_disponible:
        exigir(despues == antes, f"pedidos {antes} → {despues}")
    exigir(modal, "la API respondió 401, pero la interfaz no abrió el acceso (solo mostró un mensaje de error)")
    return "401; la interfaz abre el acceso; sin pedido nuevo."


def p11(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, BETO)
    page.wait_for_function("() => document.querySelector('#perfTelefono').value.length > 0")
    original = page.input_value("#perfTelefono")
    base0 = c.db("db.getSiblingDB('clients').clients.findOne({_id: 'u_beto'}, {telefono: 1})")
    page.fill("#perfTelefono", "abc")
    page.click("#formPerfil button[type=submit]")
    page.wait_for_selector("#perfMsg .text-danger")
    ev("captura", "Teléfono inválido rechazado", page=page)
    base1 = c.db("db.getSiblingDB('clients').clients.findOne({_id: 'u_beto'}, {telefono: 1})")
    nuevo = "+56 9 5555 000" + ("1" if v == "E" else "2")
    page.fill("#perfTelefono", nuevo)
    page.click("#formPerfil button[type=submit]")
    page.wait_for_selector("#perfMsg .text-success")
    page.reload()
    page.wait_for_function("() => document.querySelector('#perfTelefono').value.length > 0")
    tras = page.input_value("#perfTelefono")
    ev("captura", "Teléfono válido tras recargar", page=page)
    base2 = c.db("db.getSiblingDB('clients').clients.findOne({_id: 'u_beto'}, {telefono: 1})")
    ev("json", "Solicitudes PUT /clients/me", red.buscar("PUT", r"/clients/me"))
    if c.env.db_disponible:
        ev("json", "MongoDB clients u_beto: antes, tras inválido, tras válido", {"antes": base0, "tras_invalido": base1, "tras_valido": base2})
    c.api(ctx, "PUT", "/clients/me", {"telefono": original})
    put = red.buscar("PUT", r"/clients/me")
    exigir(put and put[0]["estado"] == 400, f"dato inválido: {put and put[0]['estado']}")
    exigir(tras == nuevo, f"tras recargar: {tras}")
    if c.env.db_disponible:
        exigir(base1 == base0 and base2["telefono"] == nuevo, f"base: {base0} / {base1} / {base2}")
    return f"Inválido → 400 con mensaje y base sin cambio; válido → {nuevo} persiste tras recargar; restaurado."


def p12(c: Contexto, v: str, ev):
    oid = c.compartido.get(f"pedido_{v}")
    if not oid:
        raise Bloqueo("depende de P03 en la misma vista")
    antes = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{oid}'}}, {{status: 1, total: 1, updated_at: 1}})")
    ctx, page, red = c.navegador(v)
    c.entrar(page, BETO)
    page.goto(f"{c.env.front}/pago.php?order={oid}&ref={c.compartido.get(f'ref_{v}', '')}")
    page.wait_for_selector("text=No encontramos ese pedido")
    texto = page.inner_text("body")
    ev("captura", "Beto abre el pedido de Ana", page=page)
    st, body, cid = c.api(ctx, "GET", f"/orders/{oid}")
    ev("json", f"GET /api/v1/orders/{oid} como Beto (correlación {cid})", {"estado": st, "respuesta": body})
    despues = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{oid}'}}, {{status: 1, total: 1, updated_at: 1}})")
    if c.env.db_disponible:
        ev("json", "MongoDB: pedido de Ana antes y después", {"antes": antes, "despues": despues})
    total = str(c.compartido.get(f"total_{v}"))
    exigir(st == 404 and "items" not in json.dumps(body or {}), f"API {st}: {body}")
    exigir("Pan de molde" not in texto and total not in re.sub(r"\D", "", texto), "la pantalla muestra datos del pedido ajeno")
    if c.env.db_disponible:
        exigir(antes == despues, "el pedido cambió")
    return "«No encontramos ese pedido» sin datos; API 404; pedido de Ana sin cambios."


def p13(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    page.goto(f"{c.env.front}/admin.php")
    page.wait_for_selector("#adminEstado .alert-warning")
    contenido_visible = page.is_visible("#adminContenido")
    ev("captura", "Cliente en el panel", page=page)
    st, body, cid = c.api(ctx, "GET", "/admin/products")
    logs = c.env.logs(["gateway"], cid)
    ev("json", f"GET /api/v1/admin/products como cliente (correlación {cid})", {"estado": st, "respuesta": body})
    ev("log", "Log del gateway para esa solicitud", logs)
    actx, apage, _ = c.navegador(v)
    c.entrar(apage, AUDITOR, "admin.php")
    apage.wait_for_selector("#tablaPedidos tbody tr[data-pedido]")
    tabla = apage.inner_text("#tablaPedidos")
    botones = apage.locator("#tablaPedidos button").count()
    ev("captura", "Auditoría en el panel", page=apage)
    exigir(not contenido_visible and st == 403, f"contenido visible={contenido_visible}; API {st}")
    exigir(any("DENEGADA" in d.get("msg", "") for d in logs), "el log del gateway no registra la denegación")
    exigir("Ana" not in tabla and "+56" not in tabla and botones == 0, f"auditoría ve nombres/teléfonos o {botones} botones")
    return "Cliente: aviso y 403 con denegación en el gateway; auditoría sin datos personales ni acciones."


def p14(c: Contexto, v: str, ev):
    oid = c.compartido.get(f"pedido_{v}")
    if not oid:
        raise Bloqueo("depende de P03/P04 en la misma vista")
    sctx, spage, sred = c.navegador(v)
    c.entrar(spage, STAFF, "admin.php")
    fila = f"#tablaPedidos tr[data-pedido='{oid}']"
    spage.wait_for_selector(fila)
    texto_fila = spage.inner_text(fila)
    spage.click(f"{fila} button:has-text('Iniciar preparación')")
    spage.wait_for_selector(f"{fila} :text('En preparación')")
    ev("captura", "Personal inicia la preparación", page=spage)
    sol = sred.ultimo("POST", r"/admin/orders/.+/status")
    ev("json", "POST /api/v1/admin/orders/{id}/status", sol)
    if sol and sol.get("correlacion"):
        ev("log", "Logs de gateway y orders", c.env.logs(["gateway", "auth", "orders"], sol["correlacion"]))
    doc = c.db(f"db.getSiblingDB('orders').orders.findOne({{_id: '{oid}'}}, {{status: 1, history: 1}})")
    if c.env.db_disponible:
        ev("json", "MongoDB: estado e historial", doc)
    ctx, page, _ = c.navegador(v)
    c.entrar(page, ANA)
    page.wait_for_selector(f"[data-pedido='{oid}']")
    texto = page.inner_text(f"[data-pedido='{oid}']")
    ev("captura", "La clienta ve el nuevo estado", page=page)
    exigir("Ana" in texto_fila, f"fila del panel: {texto_fila[:100]}")
    exigir(sol and sol["estado"] == 200, f"API {sol and sol['estado']}")
    if c.env.db_disponible:
        exigir(doc["status"] == "preparing" and doc["history"][-1]["status"] == "preparing", f"base: {doc and doc['status']}")
    exigir("En preparación" in texto, f"clienta ve: {texto[:100]}")
    return "Panel con nombre de la clienta; status=preparing con historial; la clienta ve «En preparación»."


def p15(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    c.env.detener("inventory")
    try:
        page.reload()
        page.wait_for_selector("text=Algunos datos no pudieron cargarse", timeout=30000)
        n = page.locator("[data-pedido]").count()
        texto = page.inner_text("#listaPedidos")
        ev("captura", "Mis pedidos con inventory detenido", page=page)
        gql = red.ultimo("POST", r"/api/v1/graphql$")
        ev("json", "Respuesta GraphQL con error parcial", gql)
        if gql and gql.get("correlacion"):
            ev("log", "Log de graphql para la consulta", c.env.logs(["graphql", "gateway"], gql["correlacion"]))
        exigir(n > 0 and "$" in texto, f"pedidos visibles: {n}")
        exigir(gql and (gql["respuesta"] or {}).get("errors"), "GraphQL no informó el error de la dependencia")
    finally:
        c.env.iniciar("inventory")
    if not c.esperar_api_ok(ctx):
        raise Bloqueo("inventory no volvió a responder en 90 s")
    page.reload()
    page.wait_for_selector("[data-pedido]")
    page.wait_for_timeout(1000)
    aviso = page.locator("text=Algunos datos no pudieron cargarse").count()
    ev("captura", "Mis pedidos con inventory recuperado", page=page)
    exigir(aviso == 0, "el aviso de datos incompletos sigue tras la recuperación")
    return f"{n} pedidos visibles con aviso de datos incompletos; tras reiniciar inventory, sin aviso."


def p16(c: Contexto, v: str, ev):
    ctx, page, red = c.navegador(v)
    c.entrar(page, ANA)
    alias = "query { " + " ".join(f"a{i}: yo {{ id }}" for i in range(6)) + " }"
    largo = "query { pedidos(primeros: 1) { " + " ".join(["total"] * 700) + " } }"
    resultados = {}
    for nombre, q in (("alias", alias), ("tokens", largo)):
        resultados[nombre] = page.evaluate("q => LR.api.graphql(q).then(r => ({ok: true, r}), e => ({ok: false, status: e.status, code: e.code, message: e.message}))", q)
    ev("json", "Consultas que exceden los límites y sus respuestas", {"consultas": {"alias": alias, "tokens": largo[:200] + "…"}, "respuestas": resultados})
    for nombre, r in resultados.items():
        exigir(not r["ok"] or not (r["r"].get("data")), f"{nombre}: la consulta no fue rechazada ({r})")
    return "Consultas con 6 alias y con exceso de tokens rechazadas sin datos."


def p17(c: Contexto, v: str, ev):
    st, body = c.env.llamada_interna_falsa()
    cid = (body.get("error") or {}).get("correlation_id")
    ev("json", "Llamada directa a orders con clave de servicio falsa", {"estado": st, "respuesta": body})
    logs = c.env.logs(["orders"], cid) if cid else []
    ev("log", "Log de orders para esa llamada", logs)
    import httpx
    w = httpx.post(f"{c.env.api}/api/v1/webhooks/payments", content=b'{"event_id":"evt_falso","type":"payment.succeeded","provider_ref":"x","amount":1}',
                   headers={"Content-Type": "application/json", "X-Provider-Signature": "t=1,v1=firma-falsa"}, timeout=15)
    ev("json", "Webhook con firma inválida", {"estado": w.status_code, "respuesta": w.json()})
    exigir(st == 401 and any("RECHAZADA" in d.get("msg", "") for d in logs), f"clave falsa: {st}; logs={len(logs)}")
    exigir(w.status_code == 401, f"webhook: {w.status_code}")
    return "Clave falsa → 401 con «RECHAZADA» en el log de orders; webhook con firma falsa → 401."


FUNCIONES = {"P01": p01, "P02": p02, "P03": p03, "P04": p04, "P05": p05, "P06": p06, "P07": p07, "P08": p08, "P09": p09,
             "P10": p10, "P11": p11, "P12": p12, "P13": p13, "P14": p14, "P15": p15, "P16": p16, "P17": p17}


# ============================================================================== principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ejecutor", required=True)
    ap.add_argument("--restaurar", action="store_true")
    ap.add_argument("--pruebas")
    ap.add_argument("--local", action="store_true")
    args = ap.parse_args()

    env = LocalEntorno() if args.local else DockerEntorno()
    if args.restaurar:
        print("Restaurando el estado inicial (base vacía + datos ficticios)…", flush=True)
        env.restaurar()
        env = DockerEntorno() if not args.local else env
    run = Run(args, env)
    elegidas = [p.strip() for p in args.pruebas.split(",")] if args.pruebas else ORDEN
    print(f"{run.id} · commit {run.meta['commit']} · entorno {env.nombre} · {run.meta['inicio']}", flush=True)

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            run.meta["navegador"] = f"Chromium {browser.version} (Playwright, sin interfaz gráfica)"
            c = Contexto(run, browser, env)
            c.pw = pw
            for pid in ORDEN:
                if pid not in elegidas:
                    continue
                p = PRUEBAS[pid]
                for v in (p["vistas"] if p["vistas"] != "-" else "-"):
                    ejec = {"prueba": pid, "vista": v, "nombre_vista": VISTAS[v]["nombre"] if v in VISTAS else "sin interfaz",
                            "viewport": VISTAS[v]["viewport"] if v in VISTAS else None,
                            "emulacion": VISTAS[v]["emulacion"] if v in VISTAS else None,
                            "criterios": p["ca"], "inicio": ahora(), "evidencias": []}
                    run.actual = ejec
                    t0 = time.time()

                    def ev(tipo, descripcion, contenido=None, page=None, _pid=pid, _v=v):
                        return run.evidencia(_pid, _v, tipo, descripcion, contenido, page)
                    try:
                        ejec["observado"] = FUNCIONES[pid](c, v, ev)
                        ejec["estado"] = "aprobada"
                    except Fallo as e:
                        ejec["estado"], ejec["observado"] = "fallida", str(e)
                    except Bloqueo as e:
                        ejec["estado"], ejec["observado"] = "bloqueada", str(e)
                    except Exception as e:  # error inesperado del sistema o de la prueba: se registra, no se oculta
                        ejec["estado"] = "fallida"
                        ejec["observado"] = f"Error durante la ejecución: {type(e).__name__}: {str(e)[:300]}"
                        ejec["traza"] = traceback.format_exc()[-1500:]
                        for ctx in list(c.contextos):
                            try:
                                for pg in ctx.pages:
                                    ev("captura", "Pantalla al momento del error", page=pg)
                                    break
                                break
                            except Exception:
                                pass
                    ejec["duracion_s"] = round(time.time() - t0, 1)
                    ejec["fin"] = ahora()
                    run.resultados.append(ejec)
                    marca = {"aprobada": "✔", "fallida": "✘", "bloqueada": "■"}[ejec["estado"]]
                    print(f"  {marca} {pid}{v if v != '-' else ''} {p['titulo']}: {ejec['estado']} — {ejec['observado'][:160]}", flush=True)
                # Cerrar los navegadores de esta prueba, salvo las páginas de pago de P03 que P04 continúa.
                conservar = {id(x[0]) for k, x in c.compartido.items() if k.startswith("pagina_pago_")} if pid == "P03" else set()
                for ctx in list(c.contextos):
                    if id(ctx) not in conservar:
                        try:
                            ctx.close()
                        except Exception:
                            pass
                c.contextos = [x for x in c.contextos if id(x) in conservar]
                if pid != "P03":
                    c.compartido = {k: val for k, val in c.compartido.items() if not k.startswith("pagina_pago_")}
            browser.close()
    finally:
        for pid in [p for p in ORDEN if p in elegidas]:
            for v in (PRUEBAS[pid]["vistas"] if PRUEBAS[pid]["vistas"] != "-" else "-"):
                if not any(r["prueba"] == pid and r["vista"] == v for r in run.resultados):
                    run.resultados.append({"prueba": pid, "vista": v, "estado": "no ejecutada",
                                           "observado": "La ejecución se interrumpió antes de esta prueba.", "evidencias": []})
        run.guardar()
        env.cerrar()
    cont = {}
    for r in run.resultados:
        cont[r["estado"]] = cont.get(r["estado"], 0) + 1
    print(f"\n{run.id}: " + ", ".join(f"{k} {v}" for k, v in cont.items()))
    print(f"Resultados y evidencias en {run.dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
