"""Vault REAL (modo docker): cada servicio lee sus secretos con su propio token y la política le impide leer los
ajenos. Complementa test_04 (que usa un Vault simulado para probar caché y degradación)."""
from conftest import solo_docker

pytestmark = solo_docker

LEER = r'''
import httpx, os
token = open(os.environ["VAULT_TOKEN_FILE"]).read().strip()
for ref in ("edge/gateway__orders", "edge/gateway__auth", "payments/webhook", "db/orders", "db/auth"):
    r = httpx.get(os.environ["VAULT_ADDR"] + "/v1/secret/data/lr/" + ref, headers={"X-Vault-Token": token}, timeout=5)
    print(ref, r.status_code)
'''


def test_politica_de_vault_minimo_privilegio_real(stack):
    """Vault real · entrada: el token de orders pide secretos propios y ajenos · esperado: 200 solo para los suyos
    (edge/gateway__orders, db/orders) y 403 para los demás · componente: Vault (políticas generadas por bootstrap)."""
    r = stack.en_contenedor("orders", LEER)
    estados = dict(l.split() for l in r.stdout.splitlines() if l.strip())
    assert estados == {"edge/gateway__orders": "200", "edge/gateway__auth": "403", "payments/webhook": "403",
                       "db/orders": "200", "db/auth": "403"}, r.stdout + r.stderr


def test_servicio_sin_token_no_lee_secretos(stack):
    """Vault real · entrada: solicitud sin token o con token inventado · esperado: 403."""
    codigo = ("import httpx,os\nu=os.environ['VAULT_ADDR']+'/v1/secret/data/lr/edge/gateway__orders'\n"
              "print(httpx.get(u,timeout=5).status_code, httpx.get(u,headers={'X-Vault-Token':'inventado'},timeout=5).status_code)")
    r = stack.en_contenedor("orders", codigo)
    assert r.stdout.split() == ["403", "403"], r.stdout + r.stderr
