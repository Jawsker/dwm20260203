# Evaluación 2 · Diseño e implementación de un backend seguro completo

**Caso:** Libre & Rico (panadería/pastelería sin gluten, venta web con retiro en tienda) · **Unidad 2** · Desarrollo Web y Móvil

**Equipo (integrante único):** Matías Palma Santana · **Fecha:** 09-11-2026 · **Actualización:** 16-11-2026 (estructura y puertos como el material del curso, mensajería STOMP, token Bearer, paleta única en el front-end)

**Versión del front-end integrada:** sitio PHP + Bootstrap + JavaScript del repositorio `dwm20260203` (commit base `f481908`), extendido en esta entrega con `assets/js/{api,cuenta,productos,pago,pedidos,admin}.js` y las pantallas `productos.php`, `pago.php`, `mis-pedidos.php`, `admin.php`, `contacto.php`. El archivo `api-dummy.js` (datos simulados) fue **eliminado**: todas las pantallas consumen el backend real.

## Qué se entrega

| Pieza | Dónde |
|---|---|
| API Gateway, Auth Service y los 4 backends privados (inventory, orders, clients, payments) | `apigateway/` |
| GraphQL Gateway privado | `graphql/` |
| Mensajería STOMP (productor en Orders, consumidor de tienda) | `stomp/`, `apigateway/common/lr_common/mensajeria.py` |
| Front-end integrado | `frontend/` |
| Despliegue reproducible (docker compose + Vault + MongoDB) | `deploy/`, `scripts/vault_bootstrap.py` |
| Ejecución local por procesos, cada pieza en su puerto (en memoria, o `--real` con Vault y MongoDB locales) | `scripts/dev_local.py` |
| Pruebas automatizadas, de navegador y de carga | `tests/`, `scripts/carga.py` |
| Informe por módulo (este documento) y evidencias | `docs/`, `docs/evidencia/` |

## Brechas entre el front-end original y el backend (y cómo se cerraron)

| # | Brecha encontrada en el front-end original | Resolución |
|---|---|---|
| B1 | Catálogo, precios y stock salían de datos simulados en el navegador | Catálogo desde `inventory` vía `GET /api/v1/products` (S01); el total mostrado lo calcula el servidor |
| B2 | No existía cuenta ni sesión | Registro/ingreso/salida con cookie `HttpOnly` (S03–S06); el menú se dibuja según la sesión, pero la autorización real está en servidor |
| B3 | El «pago» y el estado del pedido se decidían en el navegador | El navegador solo abre la intención de pago; **«pagado» solo lo fija un resultado firmado del proveedor** que `orders` verifica (S14, S18, S19) |
| B4 | Formulario de contacto sin destino | `POST /contact` con validación y límite de frecuencia (S10); lectura solo para personal (S11) |
| B5 | Sin historial ni panel de operación | «Mis pedidos» y «Panel» consumen GraphQL, que agrega orders + inventory + clients (S20) |
| B6 | Sin administración de inventario | Pantalla de inventario con roles (S21–S24) |
| B7 | Datos se insertaban sin cuidado de XSS | Todo dato del servidor se inserta con `textContent`; no hay `innerHTML` con datos |

## Validación sobre el sistema real (reentrega)

**Reentrega (08-12-2026): validación sobre infraestructura real.** En un GitHub Codespace (2 vCPU, Docker 29.9) se levantó el `docker compose` completo: 12 contenedores, **MongoDB 7 real** con volumen, **Vault real** con política por servicio, **RabbitMQ real** y un **borde HTTPS (Caddy, TLS 1.2/1.3)** delante del sitio y del gateway. Sobre ese sistema:

* **Pruebas automáticas:** las mismas pruebas, ahora contra los contenedores por HTTPS: **48 aprobadas, 0 fallidas** (3 omitidas: las del broker en memoria, reemplazadas por 3 con RabbitMQ real). Incluyen persistencia (reiniciar MongoDB y bajar/subir todo sin perder pedidos, sesión ni perfil), aislamiento (puertos internos inaccesibles desde fuera; el token de Vault de `orders` recibe 403 al pedir secretos de otros servicios) y TLS (certificado válido, HSTS, cookie `Secure`). Evidencia: `docs/evidencia/real/` (`junit.xml`, `pytest-salida.txt`, `entorno.txt`).
* **Compra desde el navegador con los servicios reales:** 26 recorridos (escritorio y móvil) en `validacion/ejecuciones/`. **RUN01:** 24 de 26; reveló un defecto real (P10: con la sesión vencida la interfaz no abría el acceso) y una prueba mal planteada (P05). Se corrigieron y **RUN02: 26 de 26**.
* **Carga real:** `docs/evidencia/real/carga-real.md` (ver Módulo 9).

## Limitaciones declaradas (lo que NO se ejecutó o NO se afirma)

* **Entrega original:** las pruebas usaron mongomock y un Vault simulado. **Superado en la reentrega:** todo se repitió con Docker, MongoDB, Vault y RabbitMQ reales (sección anterior). Vault corre en **modo desarrollo** (secretos en memoria, regenerados al arrancar por `bootstrap`); en producción iría con almacenamiento persistente y desellado.
* El proveedor de pagos es un **sandbox simulado** dentro de `payments` (no hay cuenta real); su protocolo de firma sí es el que se usaría con uno real.
* **Diagramas:** se entregan en formato editable (Mermaid `.mmd`, texto) y como imagen `.png`, en `docs/diagramas/`.
* El limitador de solicitudes es en memoria de proceso: válido para **una instancia** de gateway.
* **TLS:** implementado en el borde (Caddy con certificado de una autoridad local, `tls internal`) y probado; en producción se usaría un certificado público. Entre servicios dentro de la red privada de Docker el tráfico sigue en HTTP (sin mTLS).
* Las mediciones de carga son de entornos de desarrollo (2 vCPU), no de producción; la medición real comparte CPU entre 12 contenedores y el generador.
* Los usuarios y datos de prueba son **ficticios**; ninguna contraseña está en el repositorio (se generan en `deploy/.env`, que no se versiona).
