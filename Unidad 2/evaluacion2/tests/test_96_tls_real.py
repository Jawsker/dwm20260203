"""Borde HTTPS (modo docker): el sitio y la API se sirven por TLS con un certificado que se VERIFICA contra la
autoridad local de Caddy; la cookie de sesión lleva Secure; HSTS activo."""
import socket
import ssl

import httpx
import pytest

from conftest import API, solo_docker

pytestmark = solo_docker


def test_tls_certificado_valido_y_cabeceras(stack):
    """TLS · entrada: HTTPS a localhost:8443 · esperado: certificado válido para localhost firmado por la autoridad local,
    TLS 1.2 o superior, HSTS · componente: proxy de borde (Caddy)."""
    assert stack.ca, "no se encontró el certificado raíz de Caddy (scripts/validar_real.sh lo extrae)"
    r = httpx.get(f"{stack.base}{API}/products?limit=1", verify=stack.verify, timeout=10)
    assert r.status_code == 200
    assert "max-age" in r.headers.get("strict-transport-security", "")
    r = httpx.get(f"{stack.base}/productos.php", verify=stack.verify, timeout=10)
    assert r.status_code == 200 and "same-origin" in r.text        # el sitio llama a la API por la misma dirección HTTPS
    host, puerto = stack.base.split("//")[1].split(":")
    with socket.create_connection((host, int(puerto)), timeout=10) as s, \
            stack.verify.wrap_socket(s, server_hostname=host) as t:
        version, cert = t.version(), t.getpeercert()
    assert version in ("TLSv1.2", "TLSv1.3")
    nombres = [v for k, v in cert.get("subjectAltName", ()) if k == "DNS"]
    assert "localhost" in nombres, nombres


def test_tls_rechaza_certificado_no_confiable_y_texto_plano(stack):
    """TLS · entrada: cliente sin la autoridad local / HTTP plano al puerto TLS · esperado: falla la conexión segura."""
    with pytest.raises(httpx.ConnectError):
        httpx.get(f"{stack.base}{API}/products", verify=ssl.create_default_context(), timeout=10)
    r = None
    try:
        r = httpx.get(stack.base.replace("https://", "http://") + f"{API}/products", timeout=10)
    except httpx.HTTPError:
        pass
    assert r is None or r.status_code >= 400


def test_cookie_de_sesion_secure_por_tls(stack):
    """TLS · entrada: inicio de sesión por HTTPS · esperado: cookie lr_session con Secure, HttpOnly y SameSite."""
    r = httpx.post(f"{stack.base}{API}/auth/login", json={"email": "ana@ejemplo.cl", "password": stack.seed_password},
                   headers={"Origin": stack.origin}, verify=stack.verify, timeout=10)
    assert r.status_code == 200
    cookie = r.headers["set-cookie"].lower()
    assert "lr_session=" in cookie and "secure" in cookie and "httponly" in cookie and "samesite=lax" in cookie
