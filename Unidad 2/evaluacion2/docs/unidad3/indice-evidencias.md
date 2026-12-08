# Índice de evidencias (Unidad 3)

Toda evidencia tiene un ID `RUNnn-Pnn<vista>-Enn` y su archivo en `validacion/ejecuciones/RUNnn/evidencias/`. Las solicitudes y respuestas están depuradas (sin contraseñas, cookies, tokens ni firmas).

## RUN01 · commit a3eadf7-modificado · 2026-12-08T17:45:04-03:00 → 2026-12-08T17:47:23-03:00

Entorno: Docker Compose (componentes reales) (Codespace glorious-guide-wvv559ppv4pc9v7x, Docker 29.9.2-2); navegador Chromium 153.0.8010.12 (Playwright, sin interfaz gráfica); restaurado desde cero: sí.

| ID | Prueba | Resultado | Tipo | Descripción | Archivo (desde validacion/) |
|---|---|---|---|---|---|
| RUN01-P01E-E01 | P01E | aprobada | captura | Catálogo cargado | ejecuciones/RUN01/evidencias/RUN01-P01E-E01.png |
| RUN01-P01E-E02 | P01E | aprobada | json | GET /api/v1/products (correlación 6eaa68228ea54d00) | ejecuciones/RUN01/evidencias/RUN01-P01E-E02.json |
| RUN01-P01E-E03 | P01E | aprobada | json | Comparación pantalla vs API (nombre, precio) | ejecuciones/RUN01/evidencias/RUN01-P01E-E03.json |
| RUN01-P01E-E04 | P01E | aprobada | captura | Filtro «Panes» aplicado | ejecuciones/RUN01/evidencias/RUN01-P01E-E04.png |
| RUN01-P01M-E01 | P01M | aprobada | captura | Catálogo cargado | ejecuciones/RUN01/evidencias/RUN01-P01M-E01.png |
| RUN01-P01M-E02 | P01M | aprobada | json | GET /api/v1/products (correlación 1c6143a2626b4304) | ejecuciones/RUN01/evidencias/RUN01-P01M-E02.json |
| RUN01-P01M-E03 | P01M | aprobada | json | Comparación pantalla vs API (nombre, precio) | ejecuciones/RUN01/evidencias/RUN01-P01M-E03.json |
| RUN01-P01M-E04 | P01M | aprobada | captura | Filtro «Panes» aplicado | ejecuciones/RUN01/evidencias/RUN01-P01M-E04.png |
| RUN01-P03E-E01 | P03E | aprobada | captura | Pantalla de pago tras confirmar | ejecuciones/RUN01/evidencias/RUN01-P03E-E01.png |
| RUN01-P03E-E02 | P03E | aprobada | json | POST /api/v1/orders: solicitud y respuesta | ejecuciones/RUN01/evidencias/RUN01-P03E-E02.json |
| RUN01-P03E-E03 | P03E | aprobada | log | Logs de gateway, auth, orders e inventory con correlación c8745d92ef7d480c | ejecuciones/RUN01/evidencias/RUN01-P03E-E03.txt |
| RUN01-P03E-E04 | P03E | aprobada | json | MongoDB: pedido, reserva y conteo de pedidos de u_ana | ejecuciones/RUN01/evidencias/RUN01-P03E-E04.json |
| RUN01-P03M-E01 | P03M | aprobada | captura | Pantalla de pago tras confirmar | ejecuciones/RUN01/evidencias/RUN01-P03M-E01.png |
| RUN01-P03M-E02 | P03M | aprobada | json | POST /api/v1/orders: solicitud y respuesta | ejecuciones/RUN01/evidencias/RUN01-P03M-E02.json |
| RUN01-P03M-E03 | P03M | aprobada | log | Logs de gateway, auth, orders e inventory con correlación 0da12eef272e4c2c | ejecuciones/RUN01/evidencias/RUN01-P03M-E03.txt |
| RUN01-P03M-E04 | P03M | aprobada | json | MongoDB: pedido, reserva y conteo de pedidos de u_ana | ejecuciones/RUN01/evidencias/RUN01-P03M-E04.json |
| RUN01-P04E-E01 | P04E | aprobada | captura | Pago aprobado | ejecuciones/RUN01/evidencias/RUN01-P04E-E01.png |
| RUN01-P04E-E02 | P04E | aprobada | json | POST sandbox-decision: solicitud y respuesta | ejecuciones/RUN01/evidencias/RUN01-P04E-E02.json |
| RUN01-P04E-E03 | P04E | aprobada | log | Logs de payments y orders para la confirmación | ejecuciones/RUN01/evidencias/RUN01-P04E-E03.txt |
| RUN01-P04E-E04 | P04E | aprobada | json | MongoDB: pedido tras el pago | ejecuciones/RUN01/evidencias/RUN01-P04E-E04.json |
| RUN01-P04E-E05 | P04E | aprobada | captura | Pago tras recargar la página | ejecuciones/RUN01/evidencias/RUN01-P04E-E05.png |
| RUN01-P04E-E06 | P04E | aprobada | captura | Mis pedidos en una sesión nueva | ejecuciones/RUN01/evidencias/RUN01-P04E-E06.png |
| RUN01-P04M-E01 | P04M | aprobada | captura | Pago aprobado | ejecuciones/RUN01/evidencias/RUN01-P04M-E01.png |
| RUN01-P04M-E02 | P04M | aprobada | json | POST sandbox-decision: solicitud y respuesta | ejecuciones/RUN01/evidencias/RUN01-P04M-E02.json |
| RUN01-P04M-E03 | P04M | aprobada | log | Logs de payments y orders para la confirmación | ejecuciones/RUN01/evidencias/RUN01-P04M-E03.txt |
| RUN01-P04M-E04 | P04M | aprobada | json | MongoDB: pedido tras el pago | ejecuciones/RUN01/evidencias/RUN01-P04M-E04.json |
| RUN01-P04M-E05 | P04M | aprobada | captura | Pago tras recargar la página | ejecuciones/RUN01/evidencias/RUN01-P04M-E05.png |
| RUN01-P04M-E06 | P04M | aprobada | captura | Mis pedidos en una sesión nueva | ejecuciones/RUN01/evidencias/RUN01-P04M-E06.png |
| RUN01-P08E-E01 | P08E | aprobada | captura | Mis pedidos | ejecuciones/RUN01/evidencias/RUN01-P08E-E01.png |
| RUN01-P08E-E02 | P08E | aprobada | json | Solicitudes GraphQL de la pantalla | ejecuciones/RUN01/evidencias/RUN01-P08E-E02.json |
| RUN01-P08E-E03 | P08E | aprobada | log | Log de graphql, orders e inventory para la consulta | ejecuciones/RUN01/evidencias/RUN01-P08E-E03.txt |
| RUN01-P08E-E04 | P08E | aprobada | json | MongoDB: pedido mostrado | ejecuciones/RUN01/evidencias/RUN01-P08E-E04.json |
| RUN01-P08M-E01 | P08M | aprobada | captura | Mis pedidos | ejecuciones/RUN01/evidencias/RUN01-P08M-E01.png |
| RUN01-P08M-E02 | P08M | aprobada | json | Solicitudes GraphQL de la pantalla | ejecuciones/RUN01/evidencias/RUN01-P08M-E02.json |
| RUN01-P08M-E03 | P08M | aprobada | log | Log de graphql, orders e inventory para la consulta | ejecuciones/RUN01/evidencias/RUN01-P08M-E03.txt |
| RUN01-P08M-E04 | P08M | aprobada | json | MongoDB: pedido mostrado | ejecuciones/RUN01/evidencias/RUN01-P08M-E04.json |
| RUN01-P12E-E01 | P12E | aprobada | captura | Beto abre el pedido de Ana | ejecuciones/RUN01/evidencias/RUN01-P12E-E01.png |
| RUN01-P12E-E02 | P12E | aprobada | json | GET /api/v1/orders/LR-B77BB6A8 como Beto (correlación 1edcd8c045674a07) | ejecuciones/RUN01/evidencias/RUN01-P12E-E02.json |
| RUN01-P12E-E03 | P12E | aprobada | json | MongoDB: pedido de Ana antes y después | ejecuciones/RUN01/evidencias/RUN01-P12E-E03.json |
| RUN01-P12M-E01 | P12M | aprobada | captura | Beto abre el pedido de Ana | ejecuciones/RUN01/evidencias/RUN01-P12M-E01.png |
| RUN01-P12M-E02 | P12M | aprobada | json | GET /api/v1/orders/LR-F9CCD1D9 como Beto (correlación 397e984aa2134e19) | ejecuciones/RUN01/evidencias/RUN01-P12M-E02.json |
| RUN01-P12M-E03 | P12M | aprobada | json | MongoDB: pedido de Ana antes y después | ejecuciones/RUN01/evidencias/RUN01-P12M-E03.json |
| RUN01-P11E-E01 | P11E | aprobada | captura | Teléfono inválido rechazado | ejecuciones/RUN01/evidencias/RUN01-P11E-E01.png |
| RUN01-P11E-E02 | P11E | aprobada | captura | Teléfono válido tras recargar | ejecuciones/RUN01/evidencias/RUN01-P11E-E02.png |
| RUN01-P11E-E03 | P11E | aprobada | json | Solicitudes PUT /clients/me | ejecuciones/RUN01/evidencias/RUN01-P11E-E03.json |
| RUN01-P11E-E04 | P11E | aprobada | json | MongoDB clients u_beto: antes, tras inválido, tras válido | ejecuciones/RUN01/evidencias/RUN01-P11E-E04.json |
| RUN01-P11M-E01 | P11M | aprobada | captura | Teléfono inválido rechazado | ejecuciones/RUN01/evidencias/RUN01-P11M-E01.png |
| RUN01-P11M-E02 | P11M | aprobada | captura | Teléfono válido tras recargar | ejecuciones/RUN01/evidencias/RUN01-P11M-E02.png |
| RUN01-P11M-E03 | P11M | aprobada | json | Solicitudes PUT /clients/me | ejecuciones/RUN01/evidencias/RUN01-P11M-E03.json |
| RUN01-P11M-E04 | P11M | aprobada | json | MongoDB clients u_beto: antes, tras inválido, tras válido | ejecuciones/RUN01/evidencias/RUN01-P11M-E04.json |
| RUN01-P09E-E01 | P09E | aprobada | captura | Mis pedidos sin sesión | ejecuciones/RUN01/evidencias/RUN01-P09E-E01.png |
| RUN01-P09E-E02 | P09E | aprobada | json | GET /api/v1/orders/{id} sin sesión (correlación 86955bce54b042f7) | ejecuciones/RUN01/evidencias/RUN01-P09E-E02.json |
| RUN01-P09M-E01 | P09M | aprobada | captura | Mis pedidos sin sesión | ejecuciones/RUN01/evidencias/RUN01-P09M-E01.png |
| RUN01-P09M-E02 | P09M | aprobada | json | GET /api/v1/orders/{id} sin sesión (correlación c6388511a2914453) | ejecuciones/RUN01/evidencias/RUN01-P09M-E02.json |
| RUN01-P05E-E01 | P05E | fallida | captura | Mensaje de stock insuficiente | ejecuciones/RUN01/evidencias/RUN01-P05E-E01.png |
| RUN01-P05E-E02 | P05E | fallida | json | POST /api/v1/orders rechazado | ejecuciones/RUN01/evidencias/RUN01-P05E-E02.json |
| RUN01-P05E-E03 | P05E | fallida | json | Estado de p09 y conteo de pedidos | ejecuciones/RUN01/evidencias/RUN01-P05E-E03.json |
| RUN01-P06E-E01 | P06E | aprobada | captura | Primer intento: respuesta perdida | ejecuciones/RUN01/evidencias/RUN01-P06E-E01.png |
| RUN01-P06E-E02 | P06E | aprobada | captura | Segundo intento: pantalla de pago | ejecuciones/RUN01/evidencias/RUN01-P06E-E02.png |
| RUN01-P06E-E03 | P06E | aprobada | json | Claves de idempotencia, pedido del primer intento (respuesta que no llegó) y del segundo | ejecuciones/RUN01/evidencias/RUN01-P06E-E03.json |
| RUN01-P07E-E01 | P07E | aprobada | captura | Pago rechazado | ejecuciones/RUN01/evidencias/RUN01-P07E-E01.png |
| RUN01-P07E-E02 | P07E | aprobada | json | POST sandbox-decision (reject) | ejecuciones/RUN01/evidencias/RUN01-P07E-E02.json |
| RUN01-P07E-E03 | P07E | aprobada | json | Pedido tras el rechazo (API autorizada y MongoDB) | ejecuciones/RUN01/evidencias/RUN01-P07E-E03.json |
| RUN01-P13E-E01 | P13E | aprobada | captura | Cliente en el panel | ejecuciones/RUN01/evidencias/RUN01-P13E-E01.png |
| RUN01-P13E-E02 | P13E | aprobada | json | GET /api/v1/admin/products como cliente (correlación 5ae1e45a0a9f4f14) | ejecuciones/RUN01/evidencias/RUN01-P13E-E02.json |
| RUN01-P13E-E03 | P13E | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN01/evidencias/RUN01-P13E-E03.txt |
| RUN01-P13E-E04 | P13E | aprobada | captura | Auditoría en el panel | ejecuciones/RUN01/evidencias/RUN01-P13E-E04.png |
| RUN01-P14E-E01 | P14E | aprobada | captura | Personal inicia la preparación | ejecuciones/RUN01/evidencias/RUN01-P14E-E01.png |
| RUN01-P14E-E02 | P14E | aprobada | json | POST /api/v1/admin/orders/{id}/status | ejecuciones/RUN01/evidencias/RUN01-P14E-E02.json |
| RUN01-P14E-E03 | P14E | aprobada | log | Logs de gateway y orders | ejecuciones/RUN01/evidencias/RUN01-P14E-E03.txt |
| RUN01-P14E-E04 | P14E | aprobada | json | MongoDB: estado e historial | ejecuciones/RUN01/evidencias/RUN01-P14E-E04.json |
| RUN01-P14E-E05 | P14E | aprobada | captura | La clienta ve el nuevo estado | ejecuciones/RUN01/evidencias/RUN01-P14E-E05.png |
| RUN01-P14M-E01 | P14M | aprobada | captura | Personal inicia la preparación | ejecuciones/RUN01/evidencias/RUN01-P14M-E01.png |
| RUN01-P14M-E02 | P14M | aprobada | json | POST /api/v1/admin/orders/{id}/status | ejecuciones/RUN01/evidencias/RUN01-P14M-E02.json |
| RUN01-P14M-E03 | P14M | aprobada | log | Logs de gateway y orders | ejecuciones/RUN01/evidencias/RUN01-P14M-E03.txt |
| RUN01-P14M-E04 | P14M | aprobada | json | MongoDB: estado e historial | ejecuciones/RUN01/evidencias/RUN01-P14M-E04.json |
| RUN01-P14M-E05 | P14M | aprobada | captura | La clienta ve el nuevo estado | ejecuciones/RUN01/evidencias/RUN01-P14M-E05.png |
| RUN01-P16E-E01 | P16E | aprobada | json | Consultas que exceden los límites y sus respuestas | ejecuciones/RUN01/evidencias/RUN01-P16E-E01.json |
| RUN01-P15E-E01 | P15E | aprobada | captura | Mis pedidos con inventory detenido | ejecuciones/RUN01/evidencias/RUN01-P15E-E01.png |
| RUN01-P15E-E02 | P15E | aprobada | json | Respuesta GraphQL con error parcial | ejecuciones/RUN01/evidencias/RUN01-P15E-E02.json |
| RUN01-P15E-E03 | P15E | aprobada | log | Log de graphql para la consulta | ejecuciones/RUN01/evidencias/RUN01-P15E-E03.txt |
| RUN01-P15E-E04 | P15E | aprobada | captura | Mis pedidos con inventory recuperado | ejecuciones/RUN01/evidencias/RUN01-P15E-E04.png |
| RUN01-P02E-E01 | P02E | aprobada | captura | Catálogo con inventory detenido | ejecuciones/RUN01/evidencias/RUN01-P02E-E01.png |
| RUN01-P02E-E02 | P02E | aprobada | json | Solicitud del catálogo durante la caída | ejecuciones/RUN01/evidencias/RUN01-P02E-E02.json |
| RUN01-P02E-E03 | P02E | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN01/evidencias/RUN01-P02E-E03.txt |
| RUN01-P02E-E04 | P02E | aprobada | captura | Catálogo recuperado tras «Reintentar» | ejecuciones/RUN01/evidencias/RUN01-P02E-E04.png |
| RUN01-P02M-E01 | P02M | aprobada | captura | Catálogo con inventory detenido | ejecuciones/RUN01/evidencias/RUN01-P02M-E01.png |
| RUN01-P02M-E02 | P02M | aprobada | json | Solicitud del catálogo durante la caída | ejecuciones/RUN01/evidencias/RUN01-P02M-E02.json |
| RUN01-P02M-E03 | P02M | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN01/evidencias/RUN01-P02M-E03.txt |
| RUN01-P02M-E04 | P02M | aprobada | captura | Catálogo recuperado tras «Reintentar» | ejecuciones/RUN01/evidencias/RUN01-P02M-E04.png |
| RUN01-P10E-E01 | P10E | fallida | json | Preparación: sesión vencida | ejecuciones/RUN01/evidencias/RUN01-P10E-E01.json |
| RUN01-P10E-E02 | P10E | fallida | captura | Interfaz tras confirmar con la sesión vencida | ejecuciones/RUN01/evidencias/RUN01-P10E-E02.png |
| RUN01-P10E-E03 | P10E | fallida | json | POST /api/v1/orders con sesión vencida | ejecuciones/RUN01/evidencias/RUN01-P10E-E03.json |
| RUN01-P10E-E04 | P10E | fallida | log | Log de gateway y auth para esa solicitud | ejecuciones/RUN01/evidencias/RUN01-P10E-E04.txt |
| RUN01-P10E-E05 | P10E | fallida | json | Conteo de pedidos de u_ana | ejecuciones/RUN01/evidencias/RUN01-P10E-E05.json |
| RUN01-P17--E01 | P17 | aprobada | json | Llamada directa a orders con clave de servicio falsa | ejecuciones/RUN01/evidencias/RUN01-P17--E01.json |
| RUN01-P17--E02 | P17 | aprobada | log | Log de orders para esa llamada | ejecuciones/RUN01/evidencias/RUN01-P17--E02.txt |
| RUN01-P17--E03 | P17 | aprobada | json | Webhook con firma inválida | ejecuciones/RUN01/evidencias/RUN01-P17--E03.json |

## RUN02 · commit b446ebb-modificado · 2026-12-08T18:14:50-03:00 → 2026-12-08T18:17:15-03:00

Entorno: Docker Compose (componentes reales) (Codespace glorious-guide-wvv559ppv4pc9v7x, Docker 29.9.2-2); navegador Chromium 153.0.8010.12 (Playwright, sin interfaz gráfica); restaurado desde cero: sí.

| ID | Prueba | Resultado | Tipo | Descripción | Archivo (desde validacion/) |
|---|---|---|---|---|---|
| RUN02-P01E-E01 | P01E | aprobada | captura | Catálogo cargado | ejecuciones/RUN02/evidencias/RUN02-P01E-E01.png |
| RUN02-P01E-E02 | P01E | aprobada | json | GET /api/v1/products (correlación 213c20635c6b412a) | ejecuciones/RUN02/evidencias/RUN02-P01E-E02.json |
| RUN02-P01E-E03 | P01E | aprobada | json | Comparación pantalla vs API (nombre, precio) | ejecuciones/RUN02/evidencias/RUN02-P01E-E03.json |
| RUN02-P01E-E04 | P01E | aprobada | captura | Filtro «Panes» aplicado | ejecuciones/RUN02/evidencias/RUN02-P01E-E04.png |
| RUN02-P01M-E01 | P01M | aprobada | captura | Catálogo cargado | ejecuciones/RUN02/evidencias/RUN02-P01M-E01.png |
| RUN02-P01M-E02 | P01M | aprobada | json | GET /api/v1/products (correlación dda1fce7290d4220) | ejecuciones/RUN02/evidencias/RUN02-P01M-E02.json |
| RUN02-P01M-E03 | P01M | aprobada | json | Comparación pantalla vs API (nombre, precio) | ejecuciones/RUN02/evidencias/RUN02-P01M-E03.json |
| RUN02-P01M-E04 | P01M | aprobada | captura | Filtro «Panes» aplicado | ejecuciones/RUN02/evidencias/RUN02-P01M-E04.png |
| RUN02-P03E-E01 | P03E | aprobada | captura | Pantalla de pago tras confirmar | ejecuciones/RUN02/evidencias/RUN02-P03E-E01.png |
| RUN02-P03E-E02 | P03E | aprobada | json | POST /api/v1/orders: solicitud y respuesta | ejecuciones/RUN02/evidencias/RUN02-P03E-E02.json |
| RUN02-P03E-E03 | P03E | aprobada | log | Logs de gateway, auth, orders e inventory con correlación 44bcca9bc58644a3 | ejecuciones/RUN02/evidencias/RUN02-P03E-E03.txt |
| RUN02-P03E-E04 | P03E | aprobada | json | MongoDB: pedido, reserva y conteo de pedidos de u_ana | ejecuciones/RUN02/evidencias/RUN02-P03E-E04.json |
| RUN02-P03M-E01 | P03M | aprobada | captura | Pantalla de pago tras confirmar | ejecuciones/RUN02/evidencias/RUN02-P03M-E01.png |
| RUN02-P03M-E02 | P03M | aprobada | json | POST /api/v1/orders: solicitud y respuesta | ejecuciones/RUN02/evidencias/RUN02-P03M-E02.json |
| RUN02-P03M-E03 | P03M | aprobada | log | Logs de gateway, auth, orders e inventory con correlación d80ac19fbe5e4ea5 | ejecuciones/RUN02/evidencias/RUN02-P03M-E03.txt |
| RUN02-P03M-E04 | P03M | aprobada | json | MongoDB: pedido, reserva y conteo de pedidos de u_ana | ejecuciones/RUN02/evidencias/RUN02-P03M-E04.json |
| RUN02-P04E-E01 | P04E | aprobada | captura | Pago aprobado | ejecuciones/RUN02/evidencias/RUN02-P04E-E01.png |
| RUN02-P04E-E02 | P04E | aprobada | json | POST sandbox-decision: solicitud y respuesta | ejecuciones/RUN02/evidencias/RUN02-P04E-E02.json |
| RUN02-P04E-E03 | P04E | aprobada | log | Logs de payments y orders para la confirmación | ejecuciones/RUN02/evidencias/RUN02-P04E-E03.txt |
| RUN02-P04E-E04 | P04E | aprobada | json | MongoDB: pedido tras el pago | ejecuciones/RUN02/evidencias/RUN02-P04E-E04.json |
| RUN02-P04E-E05 | P04E | aprobada | captura | Pago tras recargar la página | ejecuciones/RUN02/evidencias/RUN02-P04E-E05.png |
| RUN02-P04E-E06 | P04E | aprobada | captura | Mis pedidos en una sesión nueva | ejecuciones/RUN02/evidencias/RUN02-P04E-E06.png |
| RUN02-P04M-E01 | P04M | aprobada | captura | Pago aprobado | ejecuciones/RUN02/evidencias/RUN02-P04M-E01.png |
| RUN02-P04M-E02 | P04M | aprobada | json | POST sandbox-decision: solicitud y respuesta | ejecuciones/RUN02/evidencias/RUN02-P04M-E02.json |
| RUN02-P04M-E03 | P04M | aprobada | log | Logs de payments y orders para la confirmación | ejecuciones/RUN02/evidencias/RUN02-P04M-E03.txt |
| RUN02-P04M-E04 | P04M | aprobada | json | MongoDB: pedido tras el pago | ejecuciones/RUN02/evidencias/RUN02-P04M-E04.json |
| RUN02-P04M-E05 | P04M | aprobada | captura | Pago tras recargar la página | ejecuciones/RUN02/evidencias/RUN02-P04M-E05.png |
| RUN02-P04M-E06 | P04M | aprobada | captura | Mis pedidos en una sesión nueva | ejecuciones/RUN02/evidencias/RUN02-P04M-E06.png |
| RUN02-P08E-E01 | P08E | aprobada | captura | Mis pedidos | ejecuciones/RUN02/evidencias/RUN02-P08E-E01.png |
| RUN02-P08E-E02 | P08E | aprobada | json | Solicitudes GraphQL de la pantalla | ejecuciones/RUN02/evidencias/RUN02-P08E-E02.json |
| RUN02-P08E-E03 | P08E | aprobada | log | Log de graphql, orders e inventory para la consulta | ejecuciones/RUN02/evidencias/RUN02-P08E-E03.txt |
| RUN02-P08E-E04 | P08E | aprobada | json | MongoDB: pedido mostrado | ejecuciones/RUN02/evidencias/RUN02-P08E-E04.json |
| RUN02-P08M-E01 | P08M | aprobada | captura | Mis pedidos | ejecuciones/RUN02/evidencias/RUN02-P08M-E01.png |
| RUN02-P08M-E02 | P08M | aprobada | json | Solicitudes GraphQL de la pantalla | ejecuciones/RUN02/evidencias/RUN02-P08M-E02.json |
| RUN02-P08M-E03 | P08M | aprobada | log | Log de graphql, orders e inventory para la consulta | ejecuciones/RUN02/evidencias/RUN02-P08M-E03.txt |
| RUN02-P08M-E04 | P08M | aprobada | json | MongoDB: pedido mostrado | ejecuciones/RUN02/evidencias/RUN02-P08M-E04.json |
| RUN02-P12E-E01 | P12E | aprobada | captura | Beto abre el pedido de Ana | ejecuciones/RUN02/evidencias/RUN02-P12E-E01.png |
| RUN02-P12E-E02 | P12E | aprobada | json | GET /api/v1/orders/LR-1577192C como Beto (correlación 9399963d57ae451a) | ejecuciones/RUN02/evidencias/RUN02-P12E-E02.json |
| RUN02-P12E-E03 | P12E | aprobada | json | MongoDB: pedido de Ana antes y después | ejecuciones/RUN02/evidencias/RUN02-P12E-E03.json |
| RUN02-P12M-E01 | P12M | aprobada | captura | Beto abre el pedido de Ana | ejecuciones/RUN02/evidencias/RUN02-P12M-E01.png |
| RUN02-P12M-E02 | P12M | aprobada | json | GET /api/v1/orders/LR-E61B5403 como Beto (correlación efe34d2e532c4dbc) | ejecuciones/RUN02/evidencias/RUN02-P12M-E02.json |
| RUN02-P12M-E03 | P12M | aprobada | json | MongoDB: pedido de Ana antes y después | ejecuciones/RUN02/evidencias/RUN02-P12M-E03.json |
| RUN02-P11E-E01 | P11E | aprobada | captura | Teléfono inválido rechazado | ejecuciones/RUN02/evidencias/RUN02-P11E-E01.png |
| RUN02-P11E-E02 | P11E | aprobada | captura | Teléfono válido tras recargar | ejecuciones/RUN02/evidencias/RUN02-P11E-E02.png |
| RUN02-P11E-E03 | P11E | aprobada | json | Solicitudes PUT /clients/me | ejecuciones/RUN02/evidencias/RUN02-P11E-E03.json |
| RUN02-P11E-E04 | P11E | aprobada | json | MongoDB clients u_beto: antes, tras inválido, tras válido | ejecuciones/RUN02/evidencias/RUN02-P11E-E04.json |
| RUN02-P11M-E01 | P11M | aprobada | captura | Teléfono inválido rechazado | ejecuciones/RUN02/evidencias/RUN02-P11M-E01.png |
| RUN02-P11M-E02 | P11M | aprobada | captura | Teléfono válido tras recargar | ejecuciones/RUN02/evidencias/RUN02-P11M-E02.png |
| RUN02-P11M-E03 | P11M | aprobada | json | Solicitudes PUT /clients/me | ejecuciones/RUN02/evidencias/RUN02-P11M-E03.json |
| RUN02-P11M-E04 | P11M | aprobada | json | MongoDB clients u_beto: antes, tras inválido, tras válido | ejecuciones/RUN02/evidencias/RUN02-P11M-E04.json |
| RUN02-P09E-E01 | P09E | aprobada | captura | Mis pedidos sin sesión | ejecuciones/RUN02/evidencias/RUN02-P09E-E01.png |
| RUN02-P09E-E02 | P09E | aprobada | json | GET /api/v1/orders/{id} sin sesión (correlación 45a8f37ded804299) | ejecuciones/RUN02/evidencias/RUN02-P09E-E02.json |
| RUN02-P09M-E01 | P09M | aprobada | captura | Mis pedidos sin sesión | ejecuciones/RUN02/evidencias/RUN02-P09M-E01.png |
| RUN02-P09M-E02 | P09M | aprobada | json | GET /api/v1/orders/{id} sin sesión (correlación 5aeb00d135bb46ed) | ejecuciones/RUN02/evidencias/RUN02-P09M-E02.json |
| RUN02-P05E-E01 | P05E | aprobada | captura | Mensaje de stock insuficiente | ejecuciones/RUN02/evidencias/RUN02-P05E-E01.png |
| RUN02-P05E-E02 | P05E | aprobada | json | POST /api/v1/orders rechazado | ejecuciones/RUN02/evidencias/RUN02-P05E-E02.json |
| RUN02-P05E-E03 | P05E | aprobada | json | Estado de p09 y conteo de pedidos | ejecuciones/RUN02/evidencias/RUN02-P05E-E03.json |
| RUN02-P06E-E01 | P06E | aprobada | captura | Primer intento: respuesta perdida | ejecuciones/RUN02/evidencias/RUN02-P06E-E01.png |
| RUN02-P06E-E02 | P06E | aprobada | captura | Segundo intento: pantalla de pago | ejecuciones/RUN02/evidencias/RUN02-P06E-E02.png |
| RUN02-P06E-E03 | P06E | aprobada | json | Claves de idempotencia, pedido del primer intento (respuesta que no llegó) y del segundo | ejecuciones/RUN02/evidencias/RUN02-P06E-E03.json |
| RUN02-P07E-E01 | P07E | aprobada | captura | Pago rechazado | ejecuciones/RUN02/evidencias/RUN02-P07E-E01.png |
| RUN02-P07E-E02 | P07E | aprobada | json | POST sandbox-decision (reject) | ejecuciones/RUN02/evidencias/RUN02-P07E-E02.json |
| RUN02-P07E-E03 | P07E | aprobada | json | Pedido tras el rechazo (API autorizada y MongoDB) | ejecuciones/RUN02/evidencias/RUN02-P07E-E03.json |
| RUN02-P13E-E01 | P13E | aprobada | captura | Cliente en el panel | ejecuciones/RUN02/evidencias/RUN02-P13E-E01.png |
| RUN02-P13E-E02 | P13E | aprobada | json | GET /api/v1/admin/products como cliente (correlación d3fbd144d1e04669) | ejecuciones/RUN02/evidencias/RUN02-P13E-E02.json |
| RUN02-P13E-E03 | P13E | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN02/evidencias/RUN02-P13E-E03.txt |
| RUN02-P13E-E04 | P13E | aprobada | captura | Auditoría en el panel | ejecuciones/RUN02/evidencias/RUN02-P13E-E04.png |
| RUN02-P14E-E01 | P14E | aprobada | captura | Personal inicia la preparación | ejecuciones/RUN02/evidencias/RUN02-P14E-E01.png |
| RUN02-P14E-E02 | P14E | aprobada | json | POST /api/v1/admin/orders/{id}/status | ejecuciones/RUN02/evidencias/RUN02-P14E-E02.json |
| RUN02-P14E-E03 | P14E | aprobada | log | Logs de gateway y orders | ejecuciones/RUN02/evidencias/RUN02-P14E-E03.txt |
| RUN02-P14E-E04 | P14E | aprobada | json | MongoDB: estado e historial | ejecuciones/RUN02/evidencias/RUN02-P14E-E04.json |
| RUN02-P14E-E05 | P14E | aprobada | captura | La clienta ve el nuevo estado | ejecuciones/RUN02/evidencias/RUN02-P14E-E05.png |
| RUN02-P14M-E01 | P14M | aprobada | captura | Personal inicia la preparación | ejecuciones/RUN02/evidencias/RUN02-P14M-E01.png |
| RUN02-P14M-E02 | P14M | aprobada | json | POST /api/v1/admin/orders/{id}/status | ejecuciones/RUN02/evidencias/RUN02-P14M-E02.json |
| RUN02-P14M-E03 | P14M | aprobada | log | Logs de gateway y orders | ejecuciones/RUN02/evidencias/RUN02-P14M-E03.txt |
| RUN02-P14M-E04 | P14M | aprobada | json | MongoDB: estado e historial | ejecuciones/RUN02/evidencias/RUN02-P14M-E04.json |
| RUN02-P14M-E05 | P14M | aprobada | captura | La clienta ve el nuevo estado | ejecuciones/RUN02/evidencias/RUN02-P14M-E05.png |
| RUN02-P16E-E01 | P16E | aprobada | json | Consultas que exceden los límites y sus respuestas | ejecuciones/RUN02/evidencias/RUN02-P16E-E01.json |
| RUN02-P15E-E01 | P15E | aprobada | captura | Mis pedidos con inventory detenido | ejecuciones/RUN02/evidencias/RUN02-P15E-E01.png |
| RUN02-P15E-E02 | P15E | aprobada | json | Respuesta GraphQL con error parcial | ejecuciones/RUN02/evidencias/RUN02-P15E-E02.json |
| RUN02-P15E-E03 | P15E | aprobada | log | Log de graphql para la consulta | ejecuciones/RUN02/evidencias/RUN02-P15E-E03.txt |
| RUN02-P15E-E04 | P15E | aprobada | captura | Mis pedidos con inventory recuperado | ejecuciones/RUN02/evidencias/RUN02-P15E-E04.png |
| RUN02-P02E-E01 | P02E | aprobada | captura | Catálogo con inventory detenido | ejecuciones/RUN02/evidencias/RUN02-P02E-E01.png |
| RUN02-P02E-E02 | P02E | aprobada | json | Solicitud del catálogo durante la caída | ejecuciones/RUN02/evidencias/RUN02-P02E-E02.json |
| RUN02-P02E-E03 | P02E | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN02/evidencias/RUN02-P02E-E03.txt |
| RUN02-P02E-E04 | P02E | aprobada | captura | Catálogo recuperado tras «Reintentar» | ejecuciones/RUN02/evidencias/RUN02-P02E-E04.png |
| RUN02-P02M-E01 | P02M | aprobada | captura | Catálogo con inventory detenido | ejecuciones/RUN02/evidencias/RUN02-P02M-E01.png |
| RUN02-P02M-E02 | P02M | aprobada | json | Solicitud del catálogo durante la caída | ejecuciones/RUN02/evidencias/RUN02-P02M-E02.json |
| RUN02-P02M-E03 | P02M | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN02/evidencias/RUN02-P02M-E03.txt |
| RUN02-P02M-E04 | P02M | aprobada | captura | Catálogo recuperado tras «Reintentar» | ejecuciones/RUN02/evidencias/RUN02-P02M-E04.png |
| RUN02-P10E-E01 | P10E | aprobada | json | Preparación: sesión vencida | ejecuciones/RUN02/evidencias/RUN02-P10E-E01.json |
| RUN02-P10E-E02 | P10E | aprobada | captura | Interfaz tras confirmar con la sesión vencida | ejecuciones/RUN02/evidencias/RUN02-P10E-E02.png |
| RUN02-P10E-E03 | P10E | aprobada | json | POST /api/v1/orders con sesión vencida | ejecuciones/RUN02/evidencias/RUN02-P10E-E03.json |
| RUN02-P10E-E04 | P10E | aprobada | log | Log de gateway y auth para esa solicitud | ejecuciones/RUN02/evidencias/RUN02-P10E-E04.txt |
| RUN02-P10E-E05 | P10E | aprobada | json | Conteo de pedidos de u_ana | ejecuciones/RUN02/evidencias/RUN02-P10E-E05.json |
| RUN02-P17--E01 | P17 | aprobada | json | Llamada directa a orders con clave de servicio falsa | ejecuciones/RUN02/evidencias/RUN02-P17--E01.json |
| RUN02-P17--E02 | P17 | aprobada | log | Log de orders para esa llamada | ejecuciones/RUN02/evidencias/RUN02-P17--E02.txt |
| RUN02-P17--E03 | P17 | aprobada | json | Webhook con firma inválida | ejecuciones/RUN02/evidencias/RUN02-P17--E03.json |

## RUN03 · commit 06294a2 · 2026-12-08T20:01:18-03:00 → 2026-12-08T20:04:27-03:00

Entorno: Docker Compose (componentes reales) (Codespace glorious-guide-wvv559ppv4pc9v7x, Docker 29.9.2-2); navegador Chromium 153.0.8010.12 (Playwright, sin interfaz gráfica); restaurado desde cero: sí.

| ID | Prueba | Resultado | Tipo | Descripción | Archivo (desde validacion/) |
|---|---|---|---|---|---|
| RUN03-P01E-E01 | P01E | aprobada | captura | Catálogo cargado | ejecuciones/RUN03/evidencias/RUN03-P01E-E01.png |
| RUN03-P01E-E02 | P01E | aprobada | json | GET /api/v1/products (correlación e01ae21cd7a84b9f) | ejecuciones/RUN03/evidencias/RUN03-P01E-E02.json |
| RUN03-P01E-E03 | P01E | aprobada | json | Comparación pantalla vs API (nombre, precio) | ejecuciones/RUN03/evidencias/RUN03-P01E-E03.json |
| RUN03-P01E-E04 | P01E | aprobada | captura | Filtro «Panes» aplicado | ejecuciones/RUN03/evidencias/RUN03-P01E-E04.png |
| RUN03-P01M-E01 | P01M | aprobada | captura | Catálogo cargado | ejecuciones/RUN03/evidencias/RUN03-P01M-E01.png |
| RUN03-P01M-E02 | P01M | aprobada | json | GET /api/v1/products (correlación 72d47ba83e9148a5) | ejecuciones/RUN03/evidencias/RUN03-P01M-E02.json |
| RUN03-P01M-E03 | P01M | aprobada | json | Comparación pantalla vs API (nombre, precio) | ejecuciones/RUN03/evidencias/RUN03-P01M-E03.json |
| RUN03-P01M-E04 | P01M | aprobada | captura | Filtro «Panes» aplicado | ejecuciones/RUN03/evidencias/RUN03-P01M-E04.png |
| RUN03-P03E-E01 | P03E | aprobada | captura | Pantalla de pago tras confirmar | ejecuciones/RUN03/evidencias/RUN03-P03E-E01.png |
| RUN03-P03E-E02 | P03E | aprobada | json | POST /api/v1/orders: solicitud y respuesta | ejecuciones/RUN03/evidencias/RUN03-P03E-E02.json |
| RUN03-P03E-E03 | P03E | aprobada | log | Logs de gateway, auth, orders e inventory con correlación d49c61567349482b | ejecuciones/RUN03/evidencias/RUN03-P03E-E03.txt |
| RUN03-P03E-E04 | P03E | aprobada | json | MongoDB: pedido, reserva y conteo de pedidos de u_ana | ejecuciones/RUN03/evidencias/RUN03-P03E-E04.json |
| RUN03-P03M-E01 | P03M | aprobada | captura | Pantalla de pago tras confirmar | ejecuciones/RUN03/evidencias/RUN03-P03M-E01.png |
| RUN03-P03M-E02 | P03M | aprobada | json | POST /api/v1/orders: solicitud y respuesta | ejecuciones/RUN03/evidencias/RUN03-P03M-E02.json |
| RUN03-P03M-E03 | P03M | aprobada | log | Logs de gateway, auth, orders e inventory con correlación 24954f34ba304105 | ejecuciones/RUN03/evidencias/RUN03-P03M-E03.txt |
| RUN03-P03M-E04 | P03M | aprobada | json | MongoDB: pedido, reserva y conteo de pedidos de u_ana | ejecuciones/RUN03/evidencias/RUN03-P03M-E04.json |
| RUN03-P04E-E01 | P04E | aprobada | captura | Pago aprobado | ejecuciones/RUN03/evidencias/RUN03-P04E-E01.png |
| RUN03-P04E-E02 | P04E | aprobada | json | POST sandbox-decision: solicitud y respuesta | ejecuciones/RUN03/evidencias/RUN03-P04E-E02.json |
| RUN03-P04E-E03 | P04E | aprobada | log | Logs de payments y orders para la confirmación | ejecuciones/RUN03/evidencias/RUN03-P04E-E03.txt |
| RUN03-P04E-E04 | P04E | aprobada | json | MongoDB: pedido tras el pago | ejecuciones/RUN03/evidencias/RUN03-P04E-E04.json |
| RUN03-P04E-E05 | P04E | aprobada | captura | Pago tras recargar la página | ejecuciones/RUN03/evidencias/RUN03-P04E-E05.png |
| RUN03-P04E-E06 | P04E | aprobada | captura | Mis pedidos en una sesión nueva | ejecuciones/RUN03/evidencias/RUN03-P04E-E06.png |
| RUN03-P04M-E01 | P04M | aprobada | captura | Pago aprobado | ejecuciones/RUN03/evidencias/RUN03-P04M-E01.png |
| RUN03-P04M-E02 | P04M | aprobada | json | POST sandbox-decision: solicitud y respuesta | ejecuciones/RUN03/evidencias/RUN03-P04M-E02.json |
| RUN03-P04M-E03 | P04M | aprobada | log | Logs de payments y orders para la confirmación | ejecuciones/RUN03/evidencias/RUN03-P04M-E03.txt |
| RUN03-P04M-E04 | P04M | aprobada | json | MongoDB: pedido tras el pago | ejecuciones/RUN03/evidencias/RUN03-P04M-E04.json |
| RUN03-P04M-E05 | P04M | aprobada | captura | Pago tras recargar la página | ejecuciones/RUN03/evidencias/RUN03-P04M-E05.png |
| RUN03-P04M-E06 | P04M | aprobada | captura | Mis pedidos en una sesión nueva | ejecuciones/RUN03/evidencias/RUN03-P04M-E06.png |
| RUN03-P08E-E01 | P08E | aprobada | captura | Mis pedidos | ejecuciones/RUN03/evidencias/RUN03-P08E-E01.png |
| RUN03-P08E-E02 | P08E | aprobada | json | Solicitudes GraphQL de la pantalla | ejecuciones/RUN03/evidencias/RUN03-P08E-E02.json |
| RUN03-P08E-E03 | P08E | aprobada | log | Log de graphql, orders e inventory para la consulta | ejecuciones/RUN03/evidencias/RUN03-P08E-E03.txt |
| RUN03-P08E-E04 | P08E | aprobada | json | MongoDB: pedido mostrado | ejecuciones/RUN03/evidencias/RUN03-P08E-E04.json |
| RUN03-P08M-E01 | P08M | aprobada | captura | Mis pedidos | ejecuciones/RUN03/evidencias/RUN03-P08M-E01.png |
| RUN03-P08M-E02 | P08M | aprobada | json | Solicitudes GraphQL de la pantalla | ejecuciones/RUN03/evidencias/RUN03-P08M-E02.json |
| RUN03-P08M-E03 | P08M | aprobada | log | Log de graphql, orders e inventory para la consulta | ejecuciones/RUN03/evidencias/RUN03-P08M-E03.txt |
| RUN03-P08M-E04 | P08M | aprobada | json | MongoDB: pedido mostrado | ejecuciones/RUN03/evidencias/RUN03-P08M-E04.json |
| RUN03-P12E-E01 | P12E | aprobada | captura | Beto abre el pedido de Ana | ejecuciones/RUN03/evidencias/RUN03-P12E-E01.png |
| RUN03-P12E-E02 | P12E | aprobada | json | GET /api/v1/orders/LR-B3949959 como Beto (correlación a873fe8dc8894d98) | ejecuciones/RUN03/evidencias/RUN03-P12E-E02.json |
| RUN03-P12E-E03 | P12E | aprobada | json | MongoDB: pedido de Ana antes y después | ejecuciones/RUN03/evidencias/RUN03-P12E-E03.json |
| RUN03-P12M-E01 | P12M | aprobada | captura | Beto abre el pedido de Ana | ejecuciones/RUN03/evidencias/RUN03-P12M-E01.png |
| RUN03-P12M-E02 | P12M | aprobada | json | GET /api/v1/orders/LR-42BD5B84 como Beto (correlación 5af407e7abae430a) | ejecuciones/RUN03/evidencias/RUN03-P12M-E02.json |
| RUN03-P12M-E03 | P12M | aprobada | json | MongoDB: pedido de Ana antes y después | ejecuciones/RUN03/evidencias/RUN03-P12M-E03.json |
| RUN03-P11E-E01 | P11E | aprobada | captura | Teléfono inválido rechazado | ejecuciones/RUN03/evidencias/RUN03-P11E-E01.png |
| RUN03-P11E-E02 | P11E | aprobada | captura | Teléfono válido tras recargar | ejecuciones/RUN03/evidencias/RUN03-P11E-E02.png |
| RUN03-P11E-E03 | P11E | aprobada | json | Solicitudes PUT /clients/me | ejecuciones/RUN03/evidencias/RUN03-P11E-E03.json |
| RUN03-P11E-E04 | P11E | aprobada | json | MongoDB clients u_beto: antes, tras inválido, tras válido | ejecuciones/RUN03/evidencias/RUN03-P11E-E04.json |
| RUN03-P11M-E01 | P11M | aprobada | captura | Teléfono inválido rechazado | ejecuciones/RUN03/evidencias/RUN03-P11M-E01.png |
| RUN03-P11M-E02 | P11M | aprobada | captura | Teléfono válido tras recargar | ejecuciones/RUN03/evidencias/RUN03-P11M-E02.png |
| RUN03-P11M-E03 | P11M | aprobada | json | Solicitudes PUT /clients/me | ejecuciones/RUN03/evidencias/RUN03-P11M-E03.json |
| RUN03-P11M-E04 | P11M | aprobada | json | MongoDB clients u_beto: antes, tras inválido, tras válido | ejecuciones/RUN03/evidencias/RUN03-P11M-E04.json |
| RUN03-P09E-E01 | P09E | aprobada | captura | Mis pedidos sin sesión | ejecuciones/RUN03/evidencias/RUN03-P09E-E01.png |
| RUN03-P09E-E02 | P09E | aprobada | json | GET /api/v1/orders/{id} sin sesión (correlación d13758df293746ce) | ejecuciones/RUN03/evidencias/RUN03-P09E-E02.json |
| RUN03-P09M-E01 | P09M | aprobada | captura | Mis pedidos sin sesión | ejecuciones/RUN03/evidencias/RUN03-P09M-E01.png |
| RUN03-P09M-E02 | P09M | aprobada | json | GET /api/v1/orders/{id} sin sesión (correlación 29e15876d7bd4573) | ejecuciones/RUN03/evidencias/RUN03-P09M-E02.json |
| RUN03-P05E-E01 | P05E | aprobada | captura | Mensaje de stock insuficiente | ejecuciones/RUN03/evidencias/RUN03-P05E-E01.png |
| RUN03-P05E-E02 | P05E | aprobada | json | POST /api/v1/orders rechazado | ejecuciones/RUN03/evidencias/RUN03-P05E-E02.json |
| RUN03-P05E-E03 | P05E | aprobada | json | Estado de p09 y conteo de pedidos | ejecuciones/RUN03/evidencias/RUN03-P05E-E03.json |
| RUN03-P06E-E01 | P06E | aprobada | captura | Primer intento: respuesta perdida | ejecuciones/RUN03/evidencias/RUN03-P06E-E01.png |
| RUN03-P06E-E02 | P06E | aprobada | captura | Segundo intento: pantalla de pago | ejecuciones/RUN03/evidencias/RUN03-P06E-E02.png |
| RUN03-P06E-E03 | P06E | aprobada | json | Claves de idempotencia, pedido del primer intento (respuesta que no llegó) y del segundo | ejecuciones/RUN03/evidencias/RUN03-P06E-E03.json |
| RUN03-P07E-E01 | P07E | aprobada | captura | Pago rechazado | ejecuciones/RUN03/evidencias/RUN03-P07E-E01.png |
| RUN03-P07E-E02 | P07E | aprobada | json | POST sandbox-decision (reject) | ejecuciones/RUN03/evidencias/RUN03-P07E-E02.json |
| RUN03-P07E-E03 | P07E | aprobada | json | Pedido tras el rechazo (API autorizada y MongoDB) | ejecuciones/RUN03/evidencias/RUN03-P07E-E03.json |
| RUN03-P13E-E01 | P13E | aprobada | captura | Cliente en el panel | ejecuciones/RUN03/evidencias/RUN03-P13E-E01.png |
| RUN03-P13E-E02 | P13E | aprobada | json | GET /api/v1/admin/products como cliente (correlación 1f30e7cfde2b432b) | ejecuciones/RUN03/evidencias/RUN03-P13E-E02.json |
| RUN03-P13E-E03 | P13E | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN03/evidencias/RUN03-P13E-E03.txt |
| RUN03-P13E-E04 | P13E | aprobada | captura | Auditoría en el panel | ejecuciones/RUN03/evidencias/RUN03-P13E-E04.png |
| RUN03-P14E-E01 | P14E | aprobada | captura | Personal inicia la preparación | ejecuciones/RUN03/evidencias/RUN03-P14E-E01.png |
| RUN03-P14E-E02 | P14E | aprobada | json | POST /api/v1/admin/orders/{id}/status | ejecuciones/RUN03/evidencias/RUN03-P14E-E02.json |
| RUN03-P14E-E03 | P14E | aprobada | log | Logs de gateway y orders | ejecuciones/RUN03/evidencias/RUN03-P14E-E03.txt |
| RUN03-P14E-E04 | P14E | aprobada | json | MongoDB: estado e historial | ejecuciones/RUN03/evidencias/RUN03-P14E-E04.json |
| RUN03-P14E-E05 | P14E | aprobada | captura | La clienta ve el nuevo estado | ejecuciones/RUN03/evidencias/RUN03-P14E-E05.png |
| RUN03-P14M-E01 | P14M | aprobada | captura | Personal inicia la preparación | ejecuciones/RUN03/evidencias/RUN03-P14M-E01.png |
| RUN03-P14M-E02 | P14M | aprobada | json | POST /api/v1/admin/orders/{id}/status | ejecuciones/RUN03/evidencias/RUN03-P14M-E02.json |
| RUN03-P14M-E03 | P14M | aprobada | log | Logs de gateway y orders | ejecuciones/RUN03/evidencias/RUN03-P14M-E03.txt |
| RUN03-P14M-E04 | P14M | aprobada | json | MongoDB: estado e historial | ejecuciones/RUN03/evidencias/RUN03-P14M-E04.json |
| RUN03-P14M-E05 | P14M | aprobada | captura | La clienta ve el nuevo estado | ejecuciones/RUN03/evidencias/RUN03-P14M-E05.png |
| RUN03-P16E-E01 | P16E | aprobada | json | Consultas que exceden los límites y sus respuestas | ejecuciones/RUN03/evidencias/RUN03-P16E-E01.json |
| RUN03-P15E-E01 | P15E | aprobada | captura | Mis pedidos con inventory detenido | ejecuciones/RUN03/evidencias/RUN03-P15E-E01.png |
| RUN03-P15E-E02 | P15E | aprobada | json | Respuesta GraphQL con error parcial | ejecuciones/RUN03/evidencias/RUN03-P15E-E02.json |
| RUN03-P15E-E03 | P15E | aprobada | log | Log de graphql para la consulta | ejecuciones/RUN03/evidencias/RUN03-P15E-E03.txt |
| RUN03-P15E-E04 | P15E | aprobada | captura | Mis pedidos con inventory recuperado | ejecuciones/RUN03/evidencias/RUN03-P15E-E04.png |
| RUN03-P02E-E01 | P02E | aprobada | captura | Catálogo con inventory detenido | ejecuciones/RUN03/evidencias/RUN03-P02E-E01.png |
| RUN03-P02E-E02 | P02E | aprobada | json | Solicitud del catálogo durante la caída | ejecuciones/RUN03/evidencias/RUN03-P02E-E02.json |
| RUN03-P02E-E03 | P02E | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN03/evidencias/RUN03-P02E-E03.txt |
| RUN03-P02E-E04 | P02E | aprobada | captura | Catálogo recuperado tras «Reintentar» | ejecuciones/RUN03/evidencias/RUN03-P02E-E04.png |
| RUN03-P02M-E01 | P02M | aprobada | captura | Catálogo con inventory detenido | ejecuciones/RUN03/evidencias/RUN03-P02M-E01.png |
| RUN03-P02M-E02 | P02M | aprobada | json | Solicitud del catálogo durante la caída | ejecuciones/RUN03/evidencias/RUN03-P02M-E02.json |
| RUN03-P02M-E03 | P02M | aprobada | log | Log del gateway para esa solicitud | ejecuciones/RUN03/evidencias/RUN03-P02M-E03.txt |
| RUN03-P02M-E04 | P02M | aprobada | captura | Catálogo recuperado tras «Reintentar» | ejecuciones/RUN03/evidencias/RUN03-P02M-E04.png |
| RUN03-P10E-E01 | P10E | aprobada | json | Preparación: sesión vencida | ejecuciones/RUN03/evidencias/RUN03-P10E-E01.json |
| RUN03-P10E-E02 | P10E | aprobada | captura | Interfaz tras confirmar con la sesión vencida | ejecuciones/RUN03/evidencias/RUN03-P10E-E02.png |
| RUN03-P10E-E03 | P10E | aprobada | json | POST /api/v1/orders con sesión vencida | ejecuciones/RUN03/evidencias/RUN03-P10E-E03.json |
| RUN03-P10E-E04 | P10E | aprobada | log | Log de gateway y auth para esa solicitud | ejecuciones/RUN03/evidencias/RUN03-P10E-E04.txt |
| RUN03-P10E-E05 | P10E | aprobada | json | Conteo de pedidos de u_ana | ejecuciones/RUN03/evidencias/RUN03-P10E-E05.json |
| RUN03-P17--E01 | P17 | aprobada | json | Llamada directa a orders con clave de servicio falsa | ejecuciones/RUN03/evidencias/RUN03-P17--E01.json |
| RUN03-P17--E02 | P17 | aprobada | log | Log de orders para esa llamada | ejecuciones/RUN03/evidencias/RUN03-P17--E02.txt |
| RUN03-P17--E03 | P17 | aprobada | json | Webhook con firma inválida | ejecuciones/RUN03/evidencias/RUN03-P17--E03.json |

## Suite automática contra el sistema real

- `docs/evidencia/real/junit.xml` y `pytest-salida.txt` (resultado por prueba).
- `docs/evidencia/real/entorno.txt` (commit, Codespace, contenedores).
- `docs/evidencia/real/carga-real.md` y `carga-salida.txt` (medición de carga, Módulo 9 de la U2).
