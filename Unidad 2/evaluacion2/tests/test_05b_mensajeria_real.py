"""Mensajería STOMP contra el RabbitMQ REAL del despliegue (modo docker).

El broker vive solo en la red privada: el consumidor de prueba corre DENTRO del contenedor de orders y lee la
credencial del broker desde Vault con el token de orders (no aparece en la línea de comandos ni en el código).
La cola es durable: pueden quedar mensajes de pagos anteriores, por eso se filtra por el id del pedido.
"""
import json
import time

from conftest import pay_and_decide, place_order, solo_docker, wait_for

pytestmark = solo_docker

CONSUMIDOR = r'''
import json, sys, time, stomp
from lr_common.secrets import secrets
espera = float(sys.argv[1])
class L(stomp.ConnectionListener):
    def on_message(self, f):
        print("MSG " + json.dumps({"h": dict(f.headers), "b": f.body}), flush=True)
c = stomp.Connection12([("rabbitmq", 61613)], vhost="/")
c.set_listener("l", L())
c.connect(secrets.get("stomp/broker", "user"), secrets.get("stomp/broker", "password"), wait=True)
c.subscribe(destination="/queue/pedidos", id="prueba", ack="auto")
print("LISTO", flush=True)
time.sleep(espera)
c.disconnect()
'''


def _iniciar_consumidor(stack, segundos=20):
    p = stack.popen_en_contenedor("orders", CONSUMIDOR.replace("sys.argv[1]", repr(str(segundos))))
    fin = time.time() + 30
    while time.time() < fin:
        linea = p.stdout.readline()
        if "LISTO" in linea:
            return p
        if not linea and p.poll() is not None:
            break
    p.kill()
    raise AssertionError("el consumidor no se conectó al broker")


def _mensajes(p):
    salida, _ = p.communicate(timeout=60)
    return [json.loads(l[4:]) for l in salida.splitlines() if l.startswith("MSG ")]


def test_pedido_pagado_publica_evento_en_rabbitmq_sin_datos_personales(stack, ana):
    """Mensajería real · entrada: pago aprobado · esperado: un evento JSON en /queue/pedidos del RabbitMQ real, con id,
    total y líneas, sin datos del cliente · componente: orders + RabbitMQ (STOMP) + Vault (credencial del broker)."""
    p = _iniciar_consumidor(stack, segundos=15)
    o = place_order(ana, [{"product_id": "p06", "qty": 2}]).json()
    pay_and_decide(ana, o["id"])
    propios = [m for m in _mensajes(p) if o["id"] in m["b"]]
    assert len(propios) == 1, f"mensajes del pedido: {len(propios)}"
    evento = json.loads(propios[0]["b"])
    assert propios[0]["h"].get("x-formato") == "json"
    assert evento["evento"] == "pedido_pagado" and evento["total"] == o["total"] and evento["lineas"] == 1
    assert set(evento) == {"evento", "id", "estado", "total", "lineas", "fecha"}
    assert "u_ana" not in propios[0]["b"] and "ana" not in propios[0]["b"].lower()


def test_rabbitmq_rechaza_credencial_incorrecta(stack):
    """Mensajería real · entrada: conexión con clave errónea · esperado: RabbitMQ rechaza · componente: broker."""
    codigo = ("import stomp\nc=stomp.Connection12([('rabbitmq',61613)],vhost='/')\n"
              "try:\n    c.connect('lr_orders','clave-incorrecta',wait=True); print('CONECTADO')\n"
              "except stomp.exception.ConnectFailedException:\n    print('RECHAZADA')\n")
    r = stack.en_contenedor("orders", codigo, timeout=60)
    assert "RECHAZADA" in r.stdout and "CONECTADO" not in r.stdout, r.stdout + r.stderr


def test_rabbitmq_detenido_no_afecta_el_pago(stack, ana):
    """Mensajería real · entrada: pago con el broker detenido · esperado: el pedido queda pagado igual · componente: orders."""
    stack.stop_service("rabbitmq")
    try:
        o = place_order(ana, [{"product_id": "p06", "qty": 1}]).json()
        pay_and_decide(ana, o["id"])
        assert wait_for(lambda: ana.get(f"/orders/{o['id']}").json()["status"] == "paid", timeout=20)
    finally:
        stack.start_service("rabbitmq", timeout=180)
