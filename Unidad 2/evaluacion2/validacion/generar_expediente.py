"""Genera el expediente de la Unidad 3 en docs/unidad3/ a partir de datos, no de transcripciones:

  validacion/protocolo.py              requisitos, flujos, criterios y pruebas (definidos antes de ejecutar)
  validacion/ejecuciones/RUN*/         resultados y evidencias del navegador (ejecutar.py)
  docs/evidencia/real/junit.xml        suite automática contra el sistema real (scripts/validar_real.sh)

Uso:  python3 validacion/generar_expediente.py
Los conteos, indicadores, rutas e IDs salen de esos archivos; el texto de análisis está aquí y se revisa a mano.
"""
import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import protocolo as P  # noqa: E402

OUT = ROOT / "docs" / "unidad3"
FINAL, BASE_RUN = "RUN03", "RUN01"
INTERMEDIAS = ["RUN02"]
VERSION_FINAL = "06294a2"   # commit limpio de RUN03 (incluye las correcciones INC-01, INC-05 e INC-06)

# ------------------------------------------------------------------ suite automática → requisitos
# Asignación declarada (cada prueba se nombra por lo que verifica; ver tests/).
SUITE_REQ = {
    "test_V1_acceso_anonimo_al_catalogo": ["R01"],
    "test_V2_operacion_protegida_sin_sesion": ["R06"],
    "test_V2b_cookie_invalida_es_401": ["R06"],
    "test_V3_administracion_con_rol_sin_permiso": ["R10", "R13"],
    "test_V4_pedido_ajeno_no_devuelve_datos": ["R07"],
    "test_V5_acceso_directo_al_backend_sin_identidad": ["R14"],
    "test_V6_confirmar_pago_con_datos_alterados": ["R05"],
    "test_token_bearer_para_clientes_que_no_son_navegador": ["R06"],
    "test_registro_login_logout_y_cookie_segura": ["R06"],
    "test_login_generico_y_bloqueo_por_intentos": ["R06"],
    "test_csrf_origen_y_tipo_de_contenido": ["R06"],
    "test_rutas_inexistentes_y_verbos_no_permitidos": ["R14"],
    "test_formulario_de_contacto_y_limite_de_solicitudes": ["R11"],
    "test_flujo_completo_pedido_pago_y_preparacion": ["R03", "R04", "R05", "R09"],
    "test_pago_rechazado_conserva_pedido_y_permite_reintento": ["R05"],
    "test_cancelar_libera_el_stock": ["R04", "R07"],
    "test_stock_insuficiente_y_validaciones_del_pedido": ["R03", "R04"],
    "test_concurrencia_no_se_vende_mas_de_lo_que_hay": ["R04"],
    "test_idempotency_key_no_duplica_pedidos": ["R03"],
    "test_expiracion_libera_stock_y_pago_tardio_requiere_reembolso": ["R04", "R05"],
    "test_panel_de_administracion_y_productos": ["R10", "R13"],
    "test_eliminar_cuenta_borra_perfil_y_anonimiza_pedidos": ["R08"],
    "test_los_logs_no_contienen_credenciales_ni_datos_personales": ["R15"],
    "test_filtros_del_catalogo_texto_y_disponibilidad": ["R01", "R02"],
    "test_stock_fisico_no_baja_de_lo_reservado": ["R04", "R10"],
    "test_agregacion_pedidos_con_productos_vigentes": ["R07", "R12"],
    "test_cliente_ve_solo_lo_suyo_y_no_el_campo_cliente": ["R07"],
    "test_personal_ve_clientes_y_auditoria_no": ["R09", "R12"],
    "test_panel_operacion_agrega_orders_e_inventory": ["R12"],
    "test_limites_de_consulta": ["R12"],
    "test_lee_secreto_con_token_del_servicio_y_cachea": ["R15"],
    "test_politica_de_minimo_privilegio": ["R15"],
    "test_gestor_caido_usa_ultimo_valor_conocido_y_luego_falla_cerrado": ["R15"],
    "test_politicas_generadas_por_servicio": ["R15"],
    "test_pedido_pagado_publica_evento_sin_datos_personales": ["R05"],
    "test_credencial_incorrecta_es_rechazada_por_el_broker": ["R05"],
    "test_broker_caido_no_afecta_el_pago": ["R05", "R16"],
    "test_pedido_pagado_publica_evento_en_rabbitmq_sin_datos_personales": ["R05"],
    "test_rabbitmq_rechaza_credencial_incorrecta": ["R05"],
    "test_rabbitmq_detenido_no_afecta_el_pago": ["R05", "R16"],
    "test_tls_certificado_valido_y_cabeceras": ["R06"],
    "test_tls_rechaza_certificado_no_confiable_y_texto_plano": ["R06"],
    "test_cookie_de_sesion_secure_por_tls": ["R06"],
    "test_datos_sobreviven_al_reinicio_de_mongodb": ["R03", "R05", "R06"],
    "test_datos_sobreviven_a_bajar_y_subir_todo": ["R03", "R08", "R15"],
    "test_politica_de_vault_minimo_privilegio_real": ["R15"],
    "test_servicio_sin_token_no_lee_secretos": ["R15"],
    "test_inventory_caido_degrada_de_forma_controlada": ["R16"],
    "test_orders_caido_da_503_y_se_recupera": ["R16"],
    "test_auth_caido_falla_cerrado": ["R16"],
    "test_limite_de_profundidad_graphql": ["R12", "R14"],
}

# ------------------------------------------------------------------ conclusiones por requisito (revisadas a mano)
# estado: D = demostrado en el entorno evaluado · PD = parcialmente demostrado · ND = no demostrado
CONCLUSIONES = {
    "R01": ("D", "El catálogo de la pantalla coincide con la API en nombre y precio (12 productos), en escritorio y móvil.",
            "Datos sintéticos (12 productos).", "—", "—"),
    "R02": ("D", "El filtro por categoría muestra solo esa categoría; el filtro por texto y disponibilidad se verificó en la API.",
            "Filtro por texto validado solo en la API, no en la pantalla.", "Bajo", "Agregar el filtro de texto a P01."),
    "R03": ("D", "El pedido se crea con precios del servidor; el navegador envía solo ids y cantidades; la base guarda el mismo total; "
                 "un reintento con la misma Idempotency-Key no duplica.", "Un solo cliente por prueba de interfaz; concurrencia solo en la API.", "—", "—"),
    "R04": ("D", "Sin stock suficiente se rechaza (409) sin reservar; la concurrencia no sobrevende; cancelar y vencer liberan stock.",
            "Concurrencia probada con hilos desde una máquina, no con usuarios reales simultáneos.", "Medio",
            "Repetir la concurrencia con más clientes y sin compartir CPU con el sistema."),
    "R05": ("D", "El pedido queda pagado solo tras el resultado firmado: «Pagado» en pantalla, en la base, al recargar y en sesión nueva; "
                 "un rechazo deja el pedido pendiente; una firma falsa recibe 401; el aviso por RabbitMQ no lleva datos personales.",
            "Proveedor de pagos SANDBOX (doble de prueba): se concluye sobre el contrato simulado, no sobre un proveedor real.", "Alto",
            "Integrar un sandbox externo real (p. ej. Webpay de integración) y repetir P04/P07."),
    "R06": ("D", "Registro, inicio y cierre funcionan; sin sesión o con sesión vencida la API responde 401 y la interfaz pide iniciar "
                 "sesión (P10 corregido, INC-01); cookie Secure/HttpOnly sobre TLS; bloqueo tras intentos fallidos.",
            "TLS con autoridad local (tls internal), no un certificado público.", "Bajo", "Certificado público al publicar."),
    "R07": ("D", "Cada cliente ve solo sus pedidos: el pedido ajeno devuelve «no encontrado» sin datos y no cambia.", "—", "—", "—"),
    "R08": ("D", "Un teléfono inválido se rechaza sin tocar la base; uno válido persiste al recargar. La eliminación de cuenta borra "
                 "el perfil y anonimiza pedidos.", "Eliminar cuenta validado solo en la API (es irreversible).", "Bajo",
            "Agregar un recorrido de interfaz para eliminar cuenta con un usuario desechable."),
    "R09": ("D", "El personal avanza el pedido a «En preparación», la base guarda el historial y la clienta ve el nuevo estado.",
            "Solo se avanzó un paso en la interfaz; los demás pasos y los saltos inválidos (409) se verificaron en la API.", "—", "—"),
    "R10": ("PD", "Los permisos y operaciones de inventario y catálogo se verificaron en la API (incluye 403 por rol).",
            "La pantalla de inventario no tiene prueba de interfaz en el protocolo (F10).", "Medio",
            "Agregar P18: ajustar stock desde admin.php y comprobar la base y el catálogo."),
    "R11": ("PD", "El mensaje de contacto se guarda y el límite de solicitudes actúa (API).",
            "La pantalla contacto.php no tiene prueba de interfaz.", "Bajo", "Agregar un recorrido de interfaz de contacto."),
    "R12": ("D", "El panel y Mis pedidos se arman con una consulta GraphQL que agrega orders, inventory y clients; consultas "
                 "que exceden límites se rechazan sin datos.", "Volumen de 5 000 pedidos sintéticos.", "—", "—"),
    "R13": ("D", "Solo administración crea cuentas del personal; un cliente recibe 403 (API).",
            "Sin pantalla por diseño; no se probó que el personal (staff) reciba 403 al crear usuarios.", "Bajo",
            "Agregar el caso staff → 403 a test_V3."),
    "R14": ("D", "Los puertos internos no son accesibles desde fuera; una clave de servicio falsa recibe 401 y queda registrada; "
                 "sin identidad de servicio no hay acceso.", "—", "—", "—"),
    "R15": ("PD", "Cada servicio lee de Vault solo sus secretos (403 para los ajenos), sin token no lee nada; los logs no "
                  "contienen credenciales.", "Vault en modo desarrollo; la rotación y la caída del gestor se probaron con el "
                  "cliente contra un Vault simulado, no contra el real.", "Medio",
            "Probar rotación real (cambiar un secreto y verificar que el servicio lo toma) y Vault detenido."),
    "R16": ("D", "Con inventory detenido el catálogo muestra error con «Reintentar» y Mis pedidos sigue mostrando estados con aviso; "
                 "al volver el servicio se recupera; auth caído falla cerrado; RabbitMQ caído no afecta el pago.",
            "Caídas provocadas deteniendo contenedores, no fallos parciales (latencia, red intermitente).", "Medio",
            "Agregar pruebas de latencia alta en una dependencia."),
    "R17": ("D", "Los 9 recorridos con vista móvil se aprobaron con emulación Pixel 7 (412×915). En un teléfono real, el protocolo "
                 "manual encontró 2 defectos que la emulación no detectó (INC-05, INC-06); tras corregirlos, los 8 pasos quedaron "
                 "aprobados (MANUAL01 + MANUAL02), por HTTP y por el borde HTTPS.",
            "Un solo teléfono (Samsung Galaxy A15, Android, Chrome); otros navegadores (Safari/iOS) no probados.", "Bajo",
            "Repetir el protocolo manual en un iPhone (Safari)."),
}

INCIDENCIAS = [
    dict(id="INC-01", origen="RUN01 · P10E (RUN01-P10E-E01..E05)", tipo="Defecto del sistema (frontend)",
         impacto="Alto: con la sesión vencida, «Confirmar y pagar» mostraba solo un error genérico; el usuario no sabía que debía "
                 "volver a entrar. La API sí protegía (401, sin pedido nuevo).",
         causa="api.js convertía el 401 en un error común; ninguna pantalla reaccionaba a «sesión vencida».",
         correccion="api.js avisa ante cualquier 401 fuera de /auth; cuenta.js (LR.sesionVencida) limpia la sesión de la vista y abre "
                    "el acceso con un mensaje, conservando el carrito. Solo actúa si la vista creía tener sesión.",
         version="60193fc", nueva="RUN02 · P10E aprobada",
         regresion="RUN02 completo: 26 de 26 (incluye P09 sin sesión); suite real 48 de 48.", estado="Cerrada"),
    dict(id="INC-02", origen="RUN01 · P05E (RUN01-P05E-E01..E03)", tipo="Criterio de prueba incorrecto",
         impacto="Ninguno en el sistema: 409 insufficient_stock, mensaje correcto, sin reserva y stock intacto. La prueba falló "
                 "porque contó todos los documentos de pedidos.",
         causa="CA05 1.0 decía «no se crea ningún pedido», pero la máquina de estados de la U2 guarda un registro «rejected» "
               "como traza de la saga (orders/backend_api.py). El criterio contradecía el diseño documentado.",
         correccion="Protocolo 1.1: «no queda ningún pedido activo»; P05 cuenta pedidos con estado distinto de «rejected». "
                    "No se cambió el sistema. Se mantiene visible que el cliente ve un pedido «Rechazado» en Mis pedidos.",
         version="60193fc (protocolo 1.1)", nueva="RUN02 · P05E aprobada",
         regresion="Se repitió P05 completo con datos equivalentes.",
         estado="Cerrada (criterio corregido; riesgo: cambiar un criterio tras un fallo, justificado aquí)"),
    dict(id="INC-03", origen="Suite real · test_login_generico_y_bloqueo_por_intentos", tipo="Configuración del entorno de prueba",
         impacto="Ninguno en el sistema: el bloqueo funcionó, pero duró 15 min (valor de producción) y la prueba esperaba 5 s.",
         causa="docker-compose.pruebas.yml no fijaba LR_LOGIN_LOCK_SECONDS.",
         correccion="LR_LOGIN_LOCK_SECONDS=5 solo en el entorno de pruebas.", version="60193fc",
         nueva="Suite real 48/48", regresion="Suite completa.", estado="Cerrada"),
    dict(id="INC-04", origen="Suite real · test_tls_certificado_valido_y_cabeceras", tipo="Configuración del entorno de prueba",
         impacto="Bajo: el sitio servido por HTTPS llamaba a la API por la dirección del Codespace (puerto 8080) y no por la misma "
                 "dirección HTTPS.", causa="El .env del Codespace fija LR_API_BASE a la URL pública del puerto 8080.",
         correccion="El entorno de pruebas fuerza LR_API_BASE=same-origin.", version="60193fc",
         nueva="Suite real 48/48", regresion="Suite completa.", estado="Cerrada"),
    dict(id="INC-05", origen="MANUAL01 · M08 (MANUAL01-M08-E01..E03)", tipo="Defecto del sistema (interfaz móvil)",
         impacto="Medio: en un teléfono en vertical, el personal no ve el total ni el botón «Iniciar preparación» sin desplazar la "
                 "tabla hacia el lado. La emulación automática (P14M) no lo detectó porque el botón existía en el DOM y Playwright lo "
                 "pulsa aunque esté fuera de vista.",
         causa="La tabla de pedidos del panel tiene 6 columnas y solo un contenedor con desplazamiento horizontal.",
         correccion="Bajo 768 px cada pedido se muestra como tarjeta (etiqueta por campo, botón a todo el ancho): custom.css y admin.js.",
         version="80aabca", nueva="MANUAL02 · M08 aprobada (tarjetas; botón visible y funcional)",
         regresion="RUN03 completo 26/26 (P13, P14E/M) y suite real 48/48.", estado="Cerrada (dispositivo real MANUAL02 + regresión automática RUN03 26/26)"),
    dict(id="INC-06", origen="MANUAL01 · M06 (MANUAL01-M06-E01)", tipo="Defecto del sistema (mensaje de error)",
         impacto="Bajo: el dato inválido se rechaza y la base no cambia (control correcto), pero el cliente ve «La solicitud no "
                 "cumple el contrato.» sin saber qué corregir. P11 lo aprobó porque su criterio solo exigía «un mensaje».",
         causa="pedidos.js mostraba el mensaje genérico del gateway e ignoraba error.details (campo inválido).",
         correccion="pedidos.js traduce los detalles por campo (teléfono, nombre, dirección) a un mensaje con el formato esperado.",
         version="80aabca", nueva="MANUAL02 · M06 aprobada (mensaje por campo)",
         regresion="RUN03 completo 26/26 (P11E/M) y suite real 48/48. Lección: el criterio CA11 debería exigir un mensaje que indique el campo.",
         estado="Cerrada (dispositivo real MANUAL02 + regresión automática RUN03 26/26)"),
]


# ------------------------------------------------------------------ carga de datos
def cargar_run(rid):
    d = json.loads((HERE / "ejecuciones" / rid / "ejecucion.json").read_text(encoding="utf-8"))
    return d


def por_prueba(run):
    """Consolidación: una prueba distinta se aprueba en una ejecución si TODAS sus variantes (E/M) se aprueban;
    se cuenta fallida si alguna falla; bloqueada si alguna se bloquea y ninguna falla."""
    g = OrderedDict()
    for r in run["resultados"]:
        g.setdefault(r["prueba"], []).append(r)
    out = {}
    for pid, rs in g.items():
        est = [r["estado"] for r in rs]
        out[pid] = ("fallida" if "fallida" in est else "bloqueada" if "bloqueada" in est else
                    "aprobada" if all(e == "aprobada" for e in est) else est[0])
    return out


def suite():
    res = []
    for t in ET.parse(ROOT / "docs/evidencia/real/junit.xml").iter("testcase"):
        e = "omitida" if t.find("skipped") is not None else ("fallida" if t.find("failure") is not None or t.find("error") is not None else "aprobada")
        res.append((t.get("classname").split(".")[-1], t.get("name"), e))
    return res


def req_de_prueba(pid):
    p = P.PRUEBAS[pid]
    rs = list(P.FLUJOS[p["flujo"]][1])
    if p["tipo"] == "fallo":
        rs.append("R16")
    if "M" in p["vistas"]:
        rs.append("R17")
    return list(dict.fromkeys(rs))


def pct(a, b):
    return "no calculable (denominador 0)" if b == 0 else f"{a}/{b} = {100 * a / b:.1f} %"


def tabla(cab, filas):
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] + ["| " + " | ".join(esc(c) for c in f) + " |" for f in filas])


# ------------------------------------------------------------------ generación
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    runs = {rid: cargar_run(rid) for rid in [BASE_RUN] + INTERMEDIAS + [FINAL]}
    cons = {rid: por_prueba(r) for rid, r in runs.items()}
    s = suite()
    reqs = list(P.REQUISITOS)
    pruebas = list(P.PRUEBAS)

    # mapas requisito → pruebas de interfaz / suite
    r_p = {r: [p for p in pruebas if r in req_de_prueba(p)] for r in reqs}
    r_s = {r: [n for (_, n, e) in s if r in SUITE_REQ.get(n, []) and e != "omitida"] for r in reqs}
    faltan = [n for (_, n, _) in s if n not in SUITE_REQ]
    assert not faltan, f"pruebas de la suite sin requisito asignado: {faltan}"

    # ---------------- indicadores
    con_diseno = [r for r in reqs if r_p[r]]                     # criterio + prueba de interfaz definidos
    con_diseno_total = [r for r in reqs if r_p[r] or r_s[r]]     # incluyendo suite automática
    fin = cons[FINAL]
    ejec = [p for p in pruebas if fin.get(p) in ("aprobada", "fallida")]
    bloq = [p for p in pruebas if fin.get(p) == "bloqueada"]
    noej = [p for p in pruebas if p not in fin]
    apro = [p for p in ejec if fin[p] == "aprobada"]
    base = cons[BASE_RUN]
    apro_b = [p for p in pruebas if base.get(p) == "aprobada"]
    ejec_b = [p for p in pruebas if base.get(p) in ("aprobada", "fallida")]
    var = lambda rid, e: sum(1 for r in runs[rid]["resultados"] if r["estado"] == e)
    s_ap = sum(1 for x in s if x[2] == "aprobada"); s_fa = sum(1 for x in s if x[2] == "fallida"); s_om = sum(1 for x in s if x[2] == "omitida")
    dem = [r for r in reqs if CONCLUSIONES[r][0] == "D"]
    par = [r for r in reqs if CONCLUSIONES[r][0] == "PD"]
    nod = [r for r in reqs if CONCLUSIONES[r][0] == "ND"]

    ind = [
        ("Cobertura del diseño (interfaz)", pct(len(con_diseno), len(reqs)),
         "Requisitos con criterio y prueba de interfaz en el protocolo. Sin prueba de interfaz: " + (", ".join(r for r in reqs if r not in con_diseno) or "—")),
        ("Cobertura del diseño (interfaz + suite automática)", pct(len(con_diseno_total), len(reqs)), "Incluye pruebas de API contra el sistema real."),
        ("Ejecución del plan (" + FINAL + ")", pct(len(ejec), len(pruebas)), f"Bloqueadas: {len(bloq)} · no ejecutadas: {len(noej)}."),
        ("Aprobación observada (" + FINAL + ", versión final)", pct(len(apro), len(ejec)),
         f"Variantes E/M: {var(FINAL,'aprobada')} aprobadas, {var(FINAL,'fallida')} fallidas de {len(runs[FINAL]['resultados'])}."),
        ("Aprobación observada (" + BASE_RUN + ", primera ejecución)", pct(len(apro_b), len(ejec_b)),
         f"Variantes: {var(BASE_RUN,'aprobada')} aprobadas, {var(BASE_RUN,'fallida')} fallidas. Otra versión: no se suma con {FINAL}."),
        ("Aprobación observada (RUN02, intermedia)", pct(sum(1 for p in pruebas if cons["RUN02"].get(p) == "aprobada"), sum(1 for p in pruebas if cons["RUN02"].get(p) in ("aprobada", "fallida"))),
         "Versión 60193fc; antes de las correcciones del protocolo manual."),
        ("Protocolo manual en teléfono real (Samsung Galaxy A15)", "MANUAL01: 5/8 aprobadas (2 fallidas, 1 no ejecutada) · MANUAL02: 3/3 · consolidado 8/8",
         "Pasos manuales distintos de las pruebas P; no se suman a la aprobación observada."),
        ("Suite automática contra el sistema real", f"{s_ap} aprobadas · {s_fa} fallidas · {s_om} omitidas",
         "Omitidas: broker STOMP en memoria, reemplazado por RabbitMQ real (test_05b)."),
        ("Logro demostrado", pct(len(dem), len(reqs)),
         f"Parcialmente demostrados: {', '.join(par) or '—'} ({len(par)}). No demostrados: {len(nod)}. Un parcial no cuenta como logrado."),
    ]

    # ---------------- matriz de trazabilidad (xlsx + csv)
    cab = ["Requisito", "Descripción", "Flujo", "Pantalla", "Rol", "Servicio o integración", "Criterio(s)", "Prueba(s) de interfaz",
           "Pruebas automáticas (sistema real)", f"Ejecución {BASE_RUN}", f"Ejecución {FINAL}", "Evidencias", "Conclusión", "Límite de validez"]
    filas = []
    for r in reqs:
        flujos = [f for f, v in P.FLUJOS.items() if r in v[1]]
        fl = flujos or sorted({P.PRUEBAS[p]["flujo"] for p in r_p[r]})
        cas = sorted({c for p in r_p[r] for c in P.PRUEBAS[p]["ca"]})
        ev = []
        for p in r_p[r]:
            for x in runs[FINAL]["resultados"]:
                if x["prueba"] == p:
                    ev.append(f"validacion/ejecuciones/{FINAL}/evidencias/{FINAL}-{p}{x['vista'] if x['vista'] != '-' else '-'}-E*")
        if r_s[r]:
            ev.append("docs/evidencia/real/junit.xml")
        est = {"D": "Demostrado", "PD": "Parcialmente demostrado", "ND": "No demostrado"}[CONCLUSIONES[r][0]]
        filas.append([r, P.REQUISITOS[r][1], ", ".join(fl), "; ".join(sorted({P.FLUJOS[f][4] for f in fl})),
                      "; ".join(sorted({P.FLUJOS[f][3] for f in fl})), "; ".join(sorted({P.FLUJOS[f][5] for f in fl})),
                      ", ".join(cas) or "—", ", ".join(r_p[r]) or "—", "\n".join(r_s[r]) or "—",
                      ", ".join(f"{p}: {base.get(p, '—')}" for p in r_p[r]) or "—",
                      ", ".join(f"{p}: {fin.get(p, '—')}" for p in r_p[r]) or "—",
                      "\n".join(dict.fromkeys(ev)) or "—", est + " — " + CONCLUSIONES[r][1], CONCLUSIONES[r][2]])
    with open(OUT / "matriz-trazabilidad.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([cab] + filas)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        wb = Workbook(); ws = wb.active; ws.title = "Trazabilidad"
        ws.append(cab)
        for fl in filas:
            ws.append(fl)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="5B3A29")
        anchos = [10, 34, 10, 22, 18, 30, 14, 16, 46, 22, 22, 50, 60, 40]
        for i, w in enumerate(anchos):
            ws.column_dimensions[chr(65 + i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
        w2 = wb.create_sheet("Pruebas")
        w2.append(["Prueba", "Título", "Flujo", "Criterios", "Recorrido crítico", "Tipo", "Vistas", "Requisitos", BASE_RUN, FINAL, "Observado en " + FINAL])
        for p in pruebas:
            obs = " / ".join(x["observado"] for x in runs[FINAL]["resultados"] if x["prueba"] == p)
            d = P.PRUEBAS[p]
            w2.append([p, d["titulo"], d["flujo"], ", ".join(d["ca"]), d["cr"] or "—", d["tipo"], d["vistas"], ", ".join(req_de_prueba(p)), base.get(p, "—"), fin.get(p, "—"), obs])
        w3 = wb.create_sheet("Indicadores")
        w3.append(["Indicador", "Valor", "Nota"])
        for x in ind:
            w3.append(list(x))
        for w in (w2, w3):
            for c in w[1]:
                c.font = Font(bold=True)
        wb.save(OUT / "matriz-trazabilidad.xlsx")
    except ImportError:
        print("openpyxl no instalado: solo se generó el CSV")

    # ---------------- índice de evidencias
    lin = ["# Índice de evidencias (Unidad 3)", "",
           "Toda evidencia tiene un ID `RUNnn-Pnn<vista>-Enn` y su archivo en `validacion/ejecuciones/RUNnn/evidencias/`. "
           "Las solicitudes y respuestas están depuradas (sin contraseñas, cookies, tokens ni firmas).", ""]
    for rid in runs:
        r = runs[rid]
        lin += [f"## {rid} · commit {r['commit']} · {r['inicio']} → {r['fin']}", "",
                f"Entorno: {r['entorno']['tipo']} (Codespace {r['entorno'].get('codespace','')}, Docker {r['entorno'].get('docker','')}); "
                f"navegador {r.get('navegador','')}; restaurado desde cero: {'sí' if r.get('restaurado_desde_cero') else 'no'}.", ""]
        f2 = []
        for x in r["resultados"]:
            for e in x["evidencias"]:
                f2.append([e["id"], f"{x['prueba']}{x['vista'] if x['vista'] != '-' else ''}", x["estado"], e["tipo"], e["descripcion"], e["archivo"]])
        lin += [tabla(["ID", "Prueba", "Resultado", "Tipo", "Descripción", "Archivo (desde validacion/)"], f2), ""]
    lin += ["## Suite automática contra el sistema real", "",
            "- `docs/evidencia/real/junit.xml` y `pytest-salida.txt` (resultado por prueba).",
            "- `docs/evidencia/real/entorno.txt` (commit, Codespace, contenedores).",
            "- `docs/evidencia/real/carga-real.md` y `carga-salida.txt` (medición de carga, Módulo 9 de la U2).", ""]
    (OUT / "indice-evidencias.md").write_text("\n".join(lin), encoding="utf-8")

    # ---------------- informe
    log = subprocess.run(["git", "log", "--format=%h|%ad|%s", "--date=short", "--", "."], cwd=ROOT, capture_output=True, text=True).stdout.strip().splitlines()
    i = []
    a = i.append
    a("# Unidad 3 · Validación de la integración frontend–backend · Libre & Rico (XP27)\n")
    a(f"**Autor:** Matías Palma Santana (único integrante) · **Versión final evaluada:** commit `{VERSION_FINAL}` "
      f"(ejecución {FINAL}) · **Protocolo:** {P.PROTOCOLO_VERSION} · **Línea base:** commit `{P.LINEA_BASE['commit']}`.\n")
    a("Este informe se genera con `python3 validacion/generar_expediente.py`: los conteos, indicadores, rutas e IDs se leen de las "
      "ejecuciones registradas; el análisis está redactado a mano. Anexos en esta carpeta: `matriz-trazabilidad.xlsx` (editable), "
      "`indice-evidencias.md`, `protocolo-responsivo-manual.md`, `bitacora.md`.\n")

    a("## 1. Caso y alcance\n")
    a("Libre & Rico es una panadería ficticia sin gluten con venta en línea y retiro en tienda. Se valida la integración del sitio "
      "(PHP + Bootstrap + JavaScript, responsivo) con el backend seguro de la Unidad 2: gateway, auth, inventory, orders, clients, "
      "payments y graphql (FastAPI), MongoDB, Vault, RabbitMQ y un borde HTTPS (Caddy). **Todos los servicios propios se ejecutaron "
      "realmente** en Docker Compose. El único doble de prueba es el **proveedor de pagos (sandbox dentro de payments)**: las "
      "conclusiones sobre pagos se limitan a ese contrato simulado.\n")
    a("**Componentes condicionales:** GraphQL **sí aplica** (Mis pedidos y panel agregan varios servicios). Mensajería **sí aplica** "
      "(aviso «pedido pagado» por RabbitMQ). gRPC y analítica separada **no aplican** (ADR del Módulo 9 de la U2). Despacho y boletas "
      "no aplican (retiro en tienda).\n")
    a(tabla(["Req.", "Origen U2", "Descripción"], [[r, v[0], v[1]] for r, v in P.REQUISITOS.items()]) + "\n")

    a("## 2. Línea base\n")
    a(f"Versión de partida: `{P.LINEA_BASE['commit']}` — {P.LINEA_BASE['descripcion']} Estado inicial por flujo:\n")
    a(tabla(["Flujo", "Nombre", "Req.", "Rol", "Pantalla", "Servicios", "Criticidad", "Justificación", "Estado inicial", "Dependencia externa"],
            [[f, v[0], ", ".join(v[1]), v[3], v[4], v[5], v[7], v[8], v[9], v[10]] for f, v in P.FLUJOS.items()]) + "\n")
    a("Limitaciones conocidas de la línea base (feedback de la Evaluación 2): las pruebas usaban base en memoria y Vault simulado; "
      "no había TLS ni comprobación de persistencia real. Esta unidad parte de la reentrega, que agrega ejecución real, TLS y persistencia.\n")
    a("**Recorridos críticos seleccionados para validación profunda:**\n")
    a(tabla(["ID", "Recorrido", "Flujos", "Por qué es crítico"], [[k, v[0], ", ".join(v[1]), v[2]] for k, v in P.RECORRIDOS_CRITICOS.items()]) + "\n")

    a("## 3. Criterios y protocolos\n")
    a("Los criterios se fijaron **antes** de ejecutar (protocolo 1.0, commit `8b61576`, 29-11-2026) en `validacion/protocolo.py`, "
      "que también lee el ejecutor: una prueba no puede correr con un criterio distinto del documentado.\n")
    a(tabla(["Criterio", "Flujo", "Criterio observable"], [[k, v[0], v[1]] for k, v in P.CRITERIOS.items()]) + "\n")
    a("Pruebas (E = escritorio 1366×768, M = móvil por emulación Pixel 7 412×915):\n")
    a(tabla(["Prueba", "Título", "Flujo", "CA", "Tipo", "Vistas", "Precondición", "Pasos", "Esperado", "Verificación", "Restauración"],
            [[k, d["titulo"], d["flujo"], ", ".join(d["ca"]), d["tipo"], d["vistas"], d["pre"], d["pasos"], d["esperado"], d["verificacion"], d["restauracion"]]
             for k, d in P.PRUEBAS.items()]) + "\n")
    a("**Protocolo manual en teléfono real:** `protocolo-responsivo-manual.md`; resultados en "
      "`validacion/ejecuciones/MANUAL01/` (5 aprobadas, 2 fallidas, 1 no ejecutada de 8) y `MANUAL02/` (revalidación: 3 de 3; consolidado 8 de 8).\n")
    a("**Cambios del protocolo después de ejecutar** (no se eliminó ningún criterio):\n")
    a(tabla(["Versión", "Fecha", "Commit", "Cambio", "Motivo", "Repetir"],
            [[c["version"], c["fecha"], c["commit"], c["cambio"], c["motivo"], ", ".join(c["repetir"]) or "—"] for c in P.CAMBIOS_PROTOCOLO]) + "\n")
    a(f"Rendimiento: {P.OBJETIVOS_TIEMPO}\n")

    a("## 4. Estrategia incremental y reproducción\n")
    a("1. **Entorno:** `docker compose` con 12 contenedores en redes `public` y `private` (interna); un usuario y una base por servicio; "
      "secretos en Vault generados por `bootstrap`; datos ficticios (`LR_SEED=1`).\n"
      "2. **Integración por flujos (U2):** cada pantalla se conectó a su contrato real (catálogo → pedido → pago → mis pedidos → panel), "
      "con pruebas de API por flujo antes de la interfaz.\n"
      "3. **Suite automática contra el sistema real** (`LR_PRUEBAS_ENTORNO=docker pytest`): las mismas pruebas de la U2, ahora por "
      "HTTPS contra los contenedores, más persistencia, Vault, RabbitMQ y TLS reales.\n"
      "4. **Recorridos desde el navegador** (`validacion/ejecutar.py`, Playwright): cada ejecución parte de la base vacía + datos "
      "ficticios (`--restaurar`), registra commit, entorno y evidencias por prueba, y corrobora interfaz, red, logs por correlación y MongoDB.\n"
      "5. **Corrección y revalidación:** cada incidencia se corrige en un commit y se repite la ejecución completa (regresión).\n")
    a("**Reproducir todo** (≈ 30 min en un GitHub Codespace): `bash scripts/validar_real.sh \"Nombre\"`. Solo recorridos: "
      "`python3 validacion/ejecutar.py --ejecutor \"Nombre\" --restaurar`. Intervención manual: solo el protocolo responsivo en un teléfono real.\n")

    a("## 5. Resultados\n")
    a(f"### Recorridos desde el navegador: {BASE_RUN} (primera), {', '.join(INTERMEDIAS)} (tras INC-01/02) y {FINAL} (versión final, tras INC-05/06)\n")
    fr = []
    for p in pruebas:
        o = " / ".join(x["observado"] for x in runs[FINAL]["resultados"] if x["prueba"] == p)
        fr.append([p, P.PRUEBAS[p]["titulo"], P.PRUEBAS[p]["tipo"], P.PRUEBAS[p]["vistas"]] + [cons[rid].get(p, "—") for rid in runs] + [o])
    a(tabla(["Prueba", "Título", "Tipo", "Vistas"] + list(runs) + [f"Observado en {FINAL}"], fr) + "\n")
    for rid in runs:
        r = runs[rid]
        a(f"- **{rid}:** commit registrado `{r['commit']}`, {r['inicio']}, {len(r['resultados'])} variantes: "
          f"{var(rid,'aprobada')} aprobadas, {var(rid,'fallida')} fallidas, {var(rid,'bloqueada')} bloqueadas.")
    a("\n*Nota sobre versiones:* el sufijo «-modificado» significa que había archivos sin guardar al ejecutar. En ambas corridas eran "
      "solo evidencias generadas por los pasos previos del mismo script (`docs/evidencia/real`), no código: `b446ebb` = `60193fc` + "
      "evidencias de RUN01 (`git diff --stat 60193fc b446ebb` solo muestra evidencias). El ejecutor ahora excluye esas carpetas de la comprobación.\n")
    a(f"### Suite automática contra el sistema real\n\n{s_ap} aprobadas, {s_fa} fallidas, {s_om} omitidas (`docs/evidencia/real/junit.xml`). "
      "La primera corrida (misma sesión, antes de INC-03/04) tuvo 46 aprobadas y 2 fallidas.\n")
    a(tabla(["Archivo", "Prueba", "Resultado", "Requisitos"], [[c, n, e, ", ".join(SUITE_REQ.get(n, []))] for c, n, e in s]) + "\n")
    a("### Persistencia\n\n`test_97_persistencia_real`: tras reiniciar MongoDB y tras bajar y subir todo el sistema (sin borrar volúmenes) "
      "se conservan pedido, estado, total, stock, sesión y perfil; los datos ficticios no se duplican. En la interfaz, P04 comprueba "
      "«Pagado» tras recargar y en una sesión nueva.\n")

    a("## 6. Incidencias y correcciones\n")
    a(tabla(["ID", "Origen (ejecución y evidencia)", "Tipo", "Impacto", "Causa", "Corrección", "Versión", "Nueva ejecución", "Regresión", "Estado"],
            [[x["id"], x["origen"], x["tipo"], x["impacto"], x["causa"], x["correccion"], x["version"], x["nueva"], x["regresion"], x["estado"]] for x in INCIDENCIAS]) + "\n")
    a(f"Los resultados de {BASE_RUN} no se borraron ni se mezclaron con {FINAL}: ambas carpetas se conservan.\n")

    a("## 7. Indicadores\n")
    a(f"Regla de consolidación (definida antes de resumir): una prueba distinta cuenta como aprobada en una ejecución si todas sus "
      f"variantes (E/M) se aprueban, y como fallida si alguna falla. No hubo resultados intermitentes: cada variante corrió una vez por "
      f"ejecución y no se repitió dentro de la misma ejecución. Los indicadores de la versión final usan solo {FINAL}.\n")
    a(tabla(["Indicador", "Valor", "Nota"], ind) + "\n")
    a("Los porcentajes no equivalen a probabilidad de éxito en producción.\n")

    a("## 8. Análisis\n")
    a("- **Esperado vs observado:** en esta última versión se observaron todos los criterios del protocolo. Se diagnosticaron "
      "los puntos señalados en la entrega anterior y se corrigieron defectos de la implementación del sitio. P10 reveló un "
      "defecto que afectaba a un flujo completo desde la experiencia del usuario (la compra quedaba trabada sin indicar qué "
      "hacer), aunque el control de seguridad funcionaba (401, sin pedido). P05 falló por un criterio mal redactado, no por el "
      "sistema. En el teléfono real aparecieron dos defectos de interfaz que la emulación no detectó (INC-05: acción del panel "
      "fuera de vista; INC-06: mensaje de error sin indicar el campo); ambos se corrigieron y se revalidaron en el mismo "
      "teléfono y con RUN03.\n"
      "- **Fallos limitados a condiciones específicas:** INC-03 e INC-04 dependían solo de la configuración del entorno de pruebas.\n"
      "- **Corroboración entre capas:** las pruebas de éxito y rechazo críticas (P03, P04, P05, P06, P10, P12, P14) comparan la "
      "pantalla, la respuesta de la API, los logs con la misma correlación y la base de datos; un 200 o un mensaje de la pantalla "
      "no se aceptó solo.\n"
      "- **Carga:** la medición real de la U2 (25 clientes simultáneos, `docs/evidencia/real/carga-real.md`) dio 0 errores en "
      "1 275 solicitudes, pero solo el panel cumplió su p95 objetivo, con la CPU saturada (2 vCPU compartidas por el sistema y el "
      "generador). Esta unidad no fija objetivos de rendimiento, por lo que no se concluye sobre la fluidez con muchos usuarios.\n")
    a("**Amenazas a la validez:** datos sintéticos y pocos (12 productos, 5 usuarios); vista móvil automática por emulación y un solo teléfono real (Samsung Galaxy A15, Chrome); "
      "proveedor de pagos sandbox (doble de prueba); Vault en modo desarrollo; entorno único (un Codespace de 2 vCPU); el mismo "
      "autor implementó y validó los flujos (sesgo del observador, mitigado con criterios escritos antes y verificación automática); "
      "una sola ejecución final por prueba.\n")

    a("## 9. Conclusiones\n")
    a("### Matriz de conclusiones\n")
    a(tabla(["Req.", "Afirmación", "Criterio(s)", "Ejecuciones y evidencias", "Resultado", "Límite de validez", "Riesgo pendiente", "Próxima acción"],
            [[r, CONCLUSIONES[r][1], ", ".join(sorted({c for p in r_p[r] for c in P.PRUEBAS[p]['ca']})) or "suite",
              (", ".join(f"{FINAL}-{p}" for p in r_p[r]) + ("; " if r_p[r] and r_s[r] else "") + (f"suite real ({len(r_s[r])} prueba{'s' if len(r_s[r]) != 1 else ''})" if r_s[r] else "")) or "—",
              {"D": "Demostrado", "PD": "Parcial", "ND": "No demostrado"}[CONCLUSIONES[r][0]], CONCLUSIONES[r][2], CONCLUSIONES[r][3], CONCLUSIONES[r][4]]
             for r in reqs]) + "\n")
    a("### Por recorrido crítico\n")
    a(f"- **CR1 · Compra y pago:** en {FINAL}, desde escritorio y móvil, el pedido se creó con precios del servidor, quedó reservado, se pagó "
      "por el resultado firmado y la base, la recarga y una sesión nueva mostraron el mismo estado. Los rechazos (sin stock, pago rechazado, "
      "sesión vencida) no dejaron pedidos activos ni reservas, y un reintento tras perder la respuesta no duplicó. Límite: proveedor sandbox.\n"
      "- **CR2 · Mis pedidos y mi perfil:** la consulta GraphQL mostró los mismos estados y totales que la base; el pedido ajeno se negó sin datos; "
      "con inventory caído se mantuvo la información de orders con aviso. El perfil rechazó datos inválidos y persistió los válidos.\n"
      "- **CR3 · Panel del personal:** el personal vio el nombre de la clienta y avanzó el pedido; la clienta vio el cambio. Un cliente recibió 403 "
      "y auditoría vio el panel sin datos personales ni acciones.\n")
    a(f"**Conclusión global:** en el entorno evaluado (Docker Compose en un Codespace, versión `{VERSION_FINAL}`), {len(dem)} de {len(reqs)} "
      f"requisitos quedan demostrados con evidencia corroborada entre interfaz, servicios y datos, y {len(par)} quedan parcialmente "
      "demostrados (inventario y contacto sin prueba de interfaz; rotación real de secretos en Vault). No se afirma que el "
      "sistema esté listo para producción: falta un proveedor de pagos real, Vault persistente, certificado público y pruebas de rendimiento "
      "en un entorno separado.\n")

    a("## 10. Limitaciones y acciones pendientes\n")
    a("\n".join(f"- **{r}:** {CONCLUSIONES[r][4]} (riesgo {CONCLUSIONES[r][3].lower()})." for r in reqs if CONCLUSIONES[r][4] not in ("—",)) + "\n")

    a("## 11. Bitácora y contribuciones\n")
    a("Equipo de un integrante (XP27): Matías Palma Santana realizó planificación, implementación, ejecución y análisis. Se usó Claude "
      "(Anthropic) como asistente de programación y aprendizaje, declarado también en la U2. El historial completo está en `bitacora.md`.\n")
    (OUT / "INFORME-U3.md").write_text("\n".join(i), encoding="utf-8")

    b = ["# Bitácora de la Unidad 3", "", "## Incrementos", "",
         tabla(["Fecha", "Incremento", "Commit", "Ejecución"], [
             ["2026-11-23", "Línea base: versión entregada en la U2 (ejecución en Codespaces)", "29cc037", "—"],
             ["2026-11-29", "Protocolo 1.0 (R, F, CA, P) y ejecutor de recorridos", "8b61576", "—"],
             ["2026-12-07", "Ejecución contra el sistema real: TLS (Caddy), suite en modo docker, persistencia, Vault y RabbitMQ reales", "a3eadf7", "—"],
             ["2026-12-08", "Primera ejecución completa", "a3eadf7 (+ evidencias)", "RUN01: 24/26 variantes; suite 46/48"],
             ["2026-12-08", "Corrección INC-01 (P10), criterio INC-02 (P05), entorno INC-03/04", "60193fc", "—"],
             ["2026-12-08", "Revalidación completa (regresión)", "60193fc (b446ebb con evidencias)", "RUN02: 26/26; suite 48/48"],
             ["2026-12-08", "Protocolo 1.1 registrado y expediente generado", "b1f5fff", "—"],
             ["2026-12-08", "Protocolo manual en Samsung Galaxy A15", "60193fc (código)", "MANUAL01: 5/8; INC-05 e INC-06"],
             ["2026-12-08", "Corrección INC-05 (panel en tarjetas) e INC-06 (mensaje por campo)", "80aabca", "MANUAL02: 3/3 (consolidado 8/8)"],
             ["2026-12-08", "Regresión completa sobre la versión final", "06294a2 (commit limpio)", "RUN03: 26/26; suite 48/48"]]), "",
         "## Historial de cambios (git, carpeta evaluacion2)", "",
         tabla(["Commit", "Fecha", "Mensaje"], [l.split("|", 2) for l in log]), "",
         "## Contribuciones", "", "Matías Palma Santana — único integrante: todas las tareas, commits y ejecuciones (campo «ejecutor» de cada "
         "`ejecucion.json`). Asistencia de IA declarada: Claude (Anthropic)."]
    (OUT / "bitacora.md").write_text("\n".join(b), encoding="utf-8")

    m = ["# Protocolo manual de interfaz responsiva (dispositivo real)", "",
         "Complementa la emulación automática (vista M). Ejecutar en un teléfono real contra el sistema levantado (URL del Codespace, "
         "puerto 8443 o 8080 público). Registrar el resultado en la tabla y guardar capturas en `validacion/ejecuciones/MANUAL01/`.", "",
         "Dispositivo y navegador: ____________ · Fecha y hora: ____________ · Commit: ____________ · Ejecutor: ____________", "",
         tabla(["ID", "Pantalla", "Paso", "Esperado", "Resultado (aprobada/fallida)", "Captura"], [
             ["M01", "productos.php", "Abrir el catálogo en vertical", "Tarjetas en una columna, sin desplazamiento horizontal; menú colapsado", "", ""],
             ["M02", "productos.php", "Filtrar «Panes» y agregar 2 productos", "Filtro y contador del carrito visibles y usables con el dedo", "", ""],
             ["M03", "modal de acceso", "Iniciar sesión como ana@ejemplo.cl", "Teclado no tapa el botón; el modal se cierra y aparece el nombre", "", ""],
             ["M04", "productos.php → pago.php", "Confirmar y aprobar pago sandbox", "«Pagado» visible; mismo total que el carrito", "", ""],
             ["M05", "mis-pedidos.php", "Abrir Mis pedidos", "El pedido aparece «Pagado»; la tabla se adapta o desplaza sin romper el diseño", "", ""],
             ["M06", "mis-pedidos.php (perfil)", "Guardar teléfono «abc»", "Mensaje de error legible junto al campo", "", ""],
             ["M07", "todas", "Girar a horizontal", "El diseño se reacomoda sin cortar contenido", "", ""],
             ["M08", "admin.php", "Entrar como tienda@libreyrico.test y abrir el panel", "Lista de pedidos legible; botón «Iniciar preparación» usable", "", ""]]), "",
         "Si alguna fila falla, registrar una incidencia (INC-05…) con su captura y repetir tras corregir."]
    (OUT / "protocolo-responsivo-manual.md").write_text("\n".join(m), encoding="utf-8")

    print(f"Expediente generado en {OUT}")
    for x in ind:
        print(f"  {x[0]}: {x[1]}")


if __name__ == "__main__":
    main()
