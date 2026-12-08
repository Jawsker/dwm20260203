"""Persistencia real (modo docker): los datos viven en el volumen de MongoDB y sobreviven a reinicios.

1) Se reinicia solo el contenedor de MongoDB.  2) Se baja y se sube todo el sistema (docker compose down SIN -v).
En ambos casos el pedido, su estado, el stock y la sesión siguen ahí. Va casi al final: reinicia contenedores.
"""
from conftest import Api, pay_and_decide, place_order, solo_docker, stock_of, wait_for

pytestmark = solo_docker


def _pedido_pagado(ana):
    o = place_order(ana, [{"product_id": "p07", "qty": 1}]).json()
    pay_and_decide(ana, o["id"])
    assert wait_for(lambda: ana.get(f"/orders/{o['id']}").json()["status"] == "paid", timeout=20)
    return o


def test_datos_sobreviven_al_reinicio_de_mongodb(stack, ana, staff):
    """Persistencia · entrada: pedido pagado y luego `docker compose restart mongo` · esperado: pedido, estado, total,
    stock y sesión intactos · componente: MongoDB (volumen mongo-data) + reconexión de los servicios."""
    o = _pedido_pagado(ana)
    stock = stock_of(staff, "p07")
    stack.reiniciar("mongo")
    assert wait_for(lambda: ana.get(f"/orders/{o['id']}").status_code == 200, timeout=60), "los servicios no se reconectaron"
    despues = ana.get(f"/orders/{o['id']}").json()                     # misma cookie: la sesión también persistió
    assert despues["status"] == "paid" and despues["total"] == o["total"]
    assert stock_of(staff, "p07") == stock


def test_datos_sobreviven_a_bajar_y_subir_todo(stack, ana, staff):
    """Persistencia · entrada: `docker compose down` (sin borrar volúmenes) y `up` · esperado: los datos siguen, los datos
    de ejemplo no se duplican, la sesión sigue válida y los secretos se regeneran en Vault · componente: todo el sistema."""
    o = _pedido_pagado(ana)
    perfil = ana.put("/clients/me", json={"direccion": "Calle Persistente 123, Santiago"})
    assert perfil.status_code == 200
    clave_previa = stack.edge_keys["gateway__orders"]
    stack.bajar_y_subir()
    despues = ana.get(f"/orders/{o['id']}")
    assert despues.status_code == 200 and despues.json()["status"] == "paid"
    assert ana.get("/clients/me").json()["direccion"] == "Calle Persistente 123, Santiago"
    catalogo = Api(stack.base).get("/products?limit=100").json()
    assert catalogo["total"] >= 12 and len({p["id"] for p in catalogo["items"]}) == len(catalogo["items"])
    assert Api(stack.base).login("tienda@libreyrico.test", stack.seed_password).get("/auth/session").status_code == 200
    assert stack.edge_keys["gateway__orders"] != clave_previa            # Vault (modo desarrollo) regeneró las claves
