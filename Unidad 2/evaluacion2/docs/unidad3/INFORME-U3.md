# Unidad 3 · Validación de la integración frontend–backend · Libre & Rico (XP27)

**Autor:** Matías Palma Santana (único integrante) · **Versión final evaluada:** commit `06294a2` (ejecución RUN03) · **Protocolo:** 1.1 · **Línea base:** commit `29cc037`.

Este informe se genera con `python3 validacion/generar_expediente.py`: los conteos, indicadores, rutas e IDs se leen de las ejecuciones registradas; el análisis está redactado a mano. Anexos en esta carpeta: `matriz-trazabilidad.xlsx` (editable), `indice-evidencias.md`, `protocolo-responsivo-manual.md`, `bitacora.md`.

## 1. Caso y alcance

Libre & Rico es una panadería ficticia sin gluten con venta en línea y retiro en tienda. Se valida la integración del sitio (PHP + Bootstrap + JavaScript, responsivo) con el backend seguro de la Unidad 2: gateway, auth, inventory, orders, clients, payments y graphql (FastAPI), MongoDB, Vault, RabbitMQ y un borde HTTPS (Caddy). **Todos los servicios propios se ejecutaron realmente** en Docker Compose. El único doble de prueba es el **proveedor de pagos (sandbox dentro de payments)**: las conclusiones sobre pagos se limitan a ese contrato simulado.

**Componentes condicionales:** GraphQL **sí aplica** (Mis pedidos y panel agregan varios servicios). Mensajería **sí aplica** (aviso «pedido pagado» por RabbitMQ). gRPC y analítica separada **no aplican** (ADR del Módulo 9 de la U2). Despacho y boletas no aplican (retiro en tienda).

| Req. | Origen U2 | Descripción |
|---|---|---|
| R01 | RF1 | Ver el catálogo con precios y disponibilidad vigentes |
| R02 | RF2 | Filtrar el catálogo por categoría y texto |
| R03 | RF3 | Crear un pedido con precios y total calculados por el servidor |
| R04 | RF4 | Reservar stock sin sobreventa y liberarlo al cancelar o vencer |
| R05 | RF5 | Pagar; el pedido queda pagado solo por un resultado firmado del proveedor |
| R06 | RF6 | Crear cuenta, iniciar y cerrar sesión de forma segura |
| R07 | RF7 | Consultar y cancelar solo los pedidos propios |
| R08 | RF8 | Ver, editar y eliminar el perfil propio |
| R09 | RF9 | Personal: ver pedidos y avanzar su estado |
| R10 | RF10 | Personal y administración: inventario y catálogo |
| R11 | RF11 | Enviar mensajes de contacto |
| R12 | RF12 | Panel de operación agregado (GraphQL) |
| R13 | RF13 | Altas de personal solo por administración |
| R14 | RNF1 | Sin acceso directo a servicios privados; identidad de servicio por arista |
| R15 | RNF2 | Secretos en gestor, rotables y con degradación segura |
| R16 | RNF4 | Degradación controlada ante caída de dependencias y recuperación |
| R17 | RNF-U3 | La interfaz funciona en escritorio y móvil contra el mismo backend |

## 2. Línea base

Versión de partida: `29cc037` — Versión entregada y evaluada en la Unidad 2 (Evaluación 2 + video de integración). Estado inicial por flujo:

| Flujo | Nombre | Req. | Rol | Pantalla | Servicios | Criticidad | Justificación | Estado inicial | Dependencia externa |
|---|---|---|---|---|---|---|---|---|---|
| F01 | Consultar y filtrar catálogo | R01, R02 | visitante, cliente | productos.php | Frontend → Gateway (HTTP/JSON) → inventory | Media | Un fallo impide vender, pero no altera datos. | Integrado en U2 (API real, sin datos locales). | ninguna |
| F02 | Registrarse, iniciar y cerrar sesión | R06 | visitante, cliente | modal de acceso (todas) | Frontend → Gateway → auth (+clients en registro) | Alta | Un fallo expone cuentas o bloquea todas las operaciones protegidas. | Integrado en U2. | ninguna |
| F03 | Crear pedido y reservar stock | R03, R04 | cliente | productos.php | Frontend → Gateway → orders → inventory | Alta | Cambio de estado con dinero y stock: errores de precio, sobreventa o duplicados afectan al negocio. | Integrado en U2. | ninguna |
| F04 | Pagar pedido | R05 | cliente | pago.php | Frontend → Gateway → orders → payments → (webhook firmado) → orders → inventory | Alta | Un pago falso o perdido produce entregas sin cobro o cobros sin pedido. | Integrado en U2 con proveedor sandbox. | Proveedor de pagos: SANDBOX (doble de prueba dentro de payments) |
| F05 | Consultar mis pedidos (GraphQL) | R07, R12 | cliente | mis-pedidos.php | Frontend → Gateway → graphql → orders, inventory | Alta | Expone datos comerciales: un fallo de permisos filtra pedidos ajenos. | Integrado en U2. | ninguna |
| F06 | Ver y editar mi perfil | R08 | cliente | mis-pedidos.php (Mi perfil) | Frontend → Gateway → clients | Media | Datos personales: una escritura indebida o ajena afecta privacidad. | Integrado en U2. | ninguna |
| F07 | Eliminar mi cuenta | R08 | cliente | mis-pedidos.php | Frontend → Gateway → auth, clients, orders | Media | Irreversible; se valida solo con pruebas automáticas de U2. | Integrado en U2. | ninguna |
| F08 | Enviar mensaje de contacto | R11 | visitante | contacto.php | Frontend → Gateway → clients | Baja | No afecta pedidos ni dinero. | Integrado en U2. | ninguna |
| F09 | Panel del personal: ver pedidos y avanzar estado | R09, R12 | personal, administración, auditoría | admin.php | Frontend → Gateway → graphql → orders, inventory, clients; Gateway → orders (cambio de estado) | Alta | Acceso por rol: un fallo deja a clientes cambiar estados o a auditoría ver datos personales. | Integrado en U2. | ninguna |
| F10 | Administrar inventario y catálogo | R10 | personal, administración | admin.php (Inventario) | Frontend → Gateway → inventory | Media | Stock incorrecto produce sobreventa o ventas perdidas. | Integrado en U2. | ninguna |
| F11 | Alta de cuentas del personal | R13 | administración | (solo API) | Gateway → auth | Media | Sin pantalla; validado con pruebas automáticas de U2. | Integrado en U2 (sin pantalla). | ninguna |
| F12 | Aviso de pedido pagado por mensajería | R05 | sistema | (sin pantalla) | orders → STOMP (/queue/pedidos) → consumidor | Baja | Si falla, el pedido sigue pagado; solo se pierde el aviso. | Integrado en U2. | Broker RabbitMQ (real en Docker) |
| F13 | Seguridad entre servicios | R14, R15 | sistema | (sin pantalla) | Servicio → servicio con clave de arista desde Vault | Alta | Una llamada interna sin control permitiría saltarse el gateway. | Integrado en U2. | Vault (real en Docker, modo desarrollo) |

Limitaciones conocidas de la línea base (feedback de la Evaluación 2): las pruebas usaban base en memoria y Vault simulado; no había TLS ni comprobación de persistencia real. Esta unidad parte de la reentrega, que agrega ejecución real, TLS y persistencia.

**Recorridos críticos seleccionados para validación profunda:**

| ID | Recorrido | Flujos | Por qué es crítico |
|---|---|---|---|
| CR1 | Compra y pago | F03, F04 | Cambio persistente de estado con dinero y stock (orders, inventory, payments). |
| CR2 | Mis pedidos y mi perfil | F05, F06 | Lectura protegida y agregada de datos propios (graphql, orders, inventory, clients). |
| CR3 | Panel del personal | F09 | Acceso protegido por rol y cambio de estado hecho por otro actor (orders, graphql, clients). |

## 3. Criterios y protocolos

Los criterios se fijaron **antes** de ejecutar (protocolo 1.0, commit `8b61576`, 29-11-2026) en `validacion/protocolo.py`, que también lee el ejecutor: una prueba no puede correr con un criterio distinto del documentado.

| Criterio | Flujo | Criterio observable |
|---|---|---|
| CA01 | F01 | El catálogo muestra los 12 productos que devuelve GET /api/v1/products, con el mismo nombre y precio; filtrar por «Panes» muestra solo productos de esa categoría. |
| CA02 | F01 | Si inventory no responde, la pantalla muestra un mensaje comprensible con «Reintentar» (no una lista vacía presentada como válida) y, al volver el servicio, «Reintentar» carga el catálogo. |
| CA03 | F03 | Al confirmar, el navegador envía solo product_id y qty; la respuesta es 201 con un pedido cuyo total = Σ(precio de la API × cantidad); el pedido existe en la base de orders con ese total y estado awaiting_payment, y existe una reserva activa en inventory; el gateway, auth, orders e inventory registran la misma referencia de correlación. |
| CA04 | F04 | Al aprobar el pago sandbox, la interfaz muestra «Pagado»; la base de orders tiene status=paid; el estado se mantiene al recargar y al abrir una sesión nueva. |
| CA05 | F03 | Si se pide más unidades de las disponibles, la interfaz muestra el mensaje de stock insuficiente, no queda ningún pedido activo y el stock no cambia. |
| CA06 | F03 | Si la respuesta de creación se pierde y el usuario reintenta, se obtiene el MISMO pedido: la base de orders tiene exactamente un pedido nuevo para esa acción. |
| CA07 | F04 | Si el pago es rechazado, la interfaz lo informa, el pedido sigue awaiting_payment con pago fallido y no queda pagado. |
| CA08 | F05 | Mis pedidos se obtiene con una sola consulta GraphQL que combina orders e inventory y muestra el mismo estado y total que la base. |
| CA09 | F02 | Sin sesión, las pantallas protegidas piden iniciar sesión y la API responde 401 sin datos. |
| CA10 | F02 | Con la sesión vencida, una operación protegida no se ejecuta (401), la interfaz pide iniciar sesión y no se crea ningún registro. |
| CA11 | F06 | Un teléfono con formato inválido se rechaza con un mensaje y no cambia la base; uno válido se guarda en clients y se mantiene al recargar. |
| CA12 | F05 | Otro cliente que abre el pedido ajeno recibe «no encontrado» sin ningún dato del pedido, y el pedido no cambia. |
| CA13 | F05 | Si inventory no responde, Mis pedidos sigue mostrando los pedidos (estado y total desde orders) con un aviso de datos incompletos, sin presentar los datos de producto como completos. |
| CA14 | F09 | El personal ve el pedido con nombre del cliente (graphql→clients) y al «Iniciar preparación» la base queda en preparing con historial; el cliente ve «En preparación». |
| CA15 | F09 | Un cliente que abre el panel ve un aviso y la API de administración le responde 403; el gateway registra la denegación. Auditoría ve pedidos sin datos personales ni acciones. |
| CA16 | F13 | Una consulta GraphQL que excede la profundidad o la cantidad de alias configuradas se rechaza con un error y sin datos. |
| CA17 | F13 | Una llamada directa a un servicio privado con una clave de servicio falsa recibe 401 y el servicio registra el rechazo; un webhook con firma inválida recibe 401. |

Pruebas (E = escritorio 1366×768, M = móvil por emulación Pixel 7 412×915):

| Prueba | Título | Flujo | CA | Tipo | Vistas | Precondición | Pasos | Esperado | Verificación | Restauración |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | Catálogo desde la API y filtro | F01 | CA01 | exito | EM | Sistema recién restaurado; sin sesión. | Abrir productos.php; leer las tarjetas; comparar con GET /api/v1/products; pulsar el filtro «Panes». | 12 tarjetas con nombre y precio iguales a la API; con el filtro, solo categoría panes. | Captura; respuesta de la API; comparación automática nombre/precio. | No modifica datos. |
| P02 | Catálogo con inventory detenido y recuperación | F01 | CA02 | fallo | EM | Sistema operativo; se detiene el contenedor inventory. | Detener inventory; abrir productos.php; observar; iniciar inventory; pulsar «Reintentar». | Mensaje de error con «Reintentar» y cero tarjetas; tras reiniciar, 12 tarjetas. | Capturas antes/después; estado HTTP 503 de la API; log del gateway. | Se vuelve a iniciar inventory dentro de la prueba. |
| P03 | Crear pedido de punta a punta | F03 | CA03 | exito | EM | Cliente ana@ejemplo.cl con sesión; stock suficiente. | Agregar 2 × p01 y 1 × p05; «Confirmar y pagar». | Solicitud con solo ids y cantidades; 201; total = Σ precios API; pedido awaiting_payment en la base; reserva activa; misma correlación en gateway, auth, orders e inventory. | Red (solicitud/respuesta); logs filtrados por correlación; consulta a MongoDB. | Pedido queda pendiente; lo usa P04. La restauración completa es reiniciar el entorno. |
| P04 | Pagar, recargar y nueva sesión | F04 | CA04 | exito | EM | Pedido de P03 en awaiting_payment. | «Aprobar pago (sandbox)»; recargar; abrir un contexto nuevo, iniciar sesión y ver Mis pedidos. | «Pagado» en pantalla; status=paid en la base; «Pagado» tras recargar y en la sesión nueva. | Capturas; consulta a MongoDB; logs de orders/payments. | Pedido queda pagado (reutilizado por P14 y P15). |
| P05 | Stock insuficiente | F03 | CA05 | limite | E | El personal fija el stock de p09 en 1 (vía API); cliente con sesión. | Agregar 2 × p09; «Confirmar y pagar». | Mensaje «No alcanza el stock…»; no queda pedido activo (orders guarda solo un registro «rejected» para auditoría); stock de p09 sigue en 1 sin reserva nueva. | Captura; respuesta 409; conteo de pedidos y documento del producto en MongoDB. | El personal devuelve el stock original de p09. |
| P06 | Reintento tras respuesta perdida (sin duplicar) | F03 | CA06 | limite | E | Cliente con sesión; se intercepta la primera respuesta de POST /orders y se corta (el servidor sí la procesa). | Agregar 1 × p02; confirmar (falla la red); confirmar de nuevo. | Primer intento muestra error; el segundo lleva al pago del MISMO pedido; un solo pedido nuevo en la base. | Red (misma Idempotency-Key); conteo de pedidos del cliente antes y después en MongoDB. | Pedido queda pendiente; vence solo. |
| P07 | Pago rechazado | F04 | CA07 | rechazo | E | Cliente con un pedido nuevo awaiting_payment. | Crear pedido de 1 × p03; «Rechazar pago (sandbox)». | Aviso «El pago fue rechazado»; status sigue awaiting_payment y payment.status=failed. | Captura; MongoDB. | Pedido queda pendiente; vence solo. |
| P08 | Mis pedidos con GraphQL | F05 | CA08 | exito | EM | Ana tiene al menos un pedido (P03/P04). | Abrir mis-pedidos.php. | Una solicitud POST /api/v1/graphql; la lista muestra el pedido con el mismo estado y total que la base. | Red; comparación con MongoDB; log de graphql por correlación. | No modifica datos. |
| P09 | Pantallas protegidas sin sesión | F02 | CA09 | rechazo | EM | Contexto de navegador sin cookies. | Abrir mis-pedidos.php; llamar GET /api/v1/orders/{id de Ana} sin sesión. | Aviso «Inicia sesión…» y modal; API 401 sin datos del pedido. | Captura; respuesta de la API. | No modifica datos. |
| P10 | Sesión vencida durante una compra | F02 | CA10 | rechazo | E | Cliente con sesión; se vence su sesión en la base (last_seen antiguo). | Agregar 1 × p04; vencer la sesión; «Confirmar y pagar». | La interfaz pide iniciar sesión; no se crea pedido; la API respondió 401. | Captura; Red; conteo de pedidos en MongoDB; log de auth (sesión vencida). | Nueva sesión en las pruebas siguientes. |
| P11 | Perfil: dato inválido y dato válido persistente | F06 | CA11 | limite | EM | Cliente beto@ejemplo.cl con sesión. | Escribir teléfono «abc» y guardar; luego un teléfono válido y guardar; recargar. | Mensaje de validación y base sin cambio; luego teléfono nuevo en pantalla tras recargar y en la base. | Capturas; MongoDB (clients). | Se restaura el teléfono original al final. |
| P12 | Pedido ajeno | F05 | CA12 | rechazo | EM | Pedido de Ana (P03); Beto con sesión. | Beto abre el enlace de pago del pedido de Ana (pago.php?order={id}&ref={referencia}); llama GET /api/v1/orders/{id}. | «No encontramos ese pedido» sin datos; API 404; el pedido de Ana no cambia. | Captura; respuesta; MongoDB antes/después. | No modifica datos. |
| P13 | Panel con rol sin permiso | F09 | CA15 | rechazo | E | Cliente con sesión; luego auditoría. | Cliente abre admin.php y llama GET /api/v1/admin/products; luego auditoría abre el panel. | Aviso al cliente y 403; denegación en el log del gateway; auditoría sin nombres ni botones. | Capturas; respuesta; log del gateway. | No modifica datos. |
| P14 | Personal avanza el pedido y el cliente lo ve | F09 | CA14 | exito | EM | Pedido pagado de Ana (P04); personal tienda@libreyrico.test. | Personal abre el panel y pulsa «Iniciar preparación»; Ana abre Mis pedidos. | Nombre de la clienta en el panel; status=preparing con historial en la base; Ana ve «En preparación». | Capturas; MongoDB; log de orders. | Pedido queda en preparación. |
| P15 | Mis pedidos con inventory detenido | F05 | CA13 | fallo | E | Ana con pedidos; se detiene inventory. | Detener inventory; abrir Mis pedidos; iniciar inventory; recargar. | Aviso «Algunos datos no pudieron cargarse» con estados y totales visibles; tras reiniciar, sin aviso. | Capturas; respuesta GraphQL con errors; log de graphql. | Inventory vuelve a iniciarse dentro de la prueba. |
| P16 | Consulta GraphQL que excede el límite | F13 | CA16 | limite | E | Cliente con sesión. | Desde la página, enviar una consulta con 6 alias y otra con más tokens/profundidad que lo permitido. | Respuesta con errors y sin data útil. | Respuesta registrada. | No modifica datos. |
| P17 | Clave de servicio falsa y webhook sin firma válida | F13 | CA17 | rechazo | - | Sistema operativo. | Desde dentro de la red, POST a orders:/internal/orders con clave falsa; POST al webhook con firma falsa. | 401 en ambos; «RECHAZADA» en el log de orders. | Respuestas; log de orders. | No modifica datos. |

**Protocolo manual en teléfono real:** `protocolo-responsivo-manual.md`; resultados en `validacion/ejecuciones/MANUAL01/` (5 aprobadas, 2 fallidas, 1 no ejecutada de 8) y `MANUAL02/` (revalidación: 3 de 3; consolidado 8 de 8).

**Cambios del protocolo después de ejecutar** (no se eliminó ningún criterio):

| Versión | Fecha | Commit | Cambio | Motivo | Repetir |
|---|---|---|---|---|---|
| 1.1 | 2026-12-08 | 60193fc | CA05: «no se crea ningún pedido» → «no queda ningún pedido activo»; P05 cuenta los pedidos con estado distinto de «rejected». | RUN01-P05E mostró 409, sin reserva y stock intacto, pero contó un documento nuevo: el registro «rejected» que orders guarda por diseño (máquina de estados de la U2: pending_reservation → rejected). El criterio 1.0 contradecía ese diseño documentado; la propiedad protegida (no vender ni reservar sin stock) no cambia. El sistema no se modificó para este caso. Nota: el número de versión se actualizó después de RUN02, por eso RUN02 registra «1.0» aunque ya usó este criterio (ver INC-02). | P05 |
| 1.1 | 2026-12-08 | (este) | F10 (inventario) deja de listar CA06, que pertenece a F03 (idempotencia); F10 queda sin prueba de interfaz. | Error de transcripción detectado al construir la matriz de trazabilidad. No cambia ninguna ejecución. | — |

Rendimiento: No se fijan objetivos de rendimiento para la Unidad 3: las pruebas validan comportamiento. Los tiempos de respuesta se registran solo como dato observado y no se concluye sobre rendimiento. La medición de carga vigente es la de la Unidad 2 (docs/evidencia/carga.md).

## 4. Estrategia incremental y reproducción

1. **Entorno:** `docker compose` con 12 contenedores en redes `public` y `private` (interna); un usuario y una base por servicio; secretos en Vault generados por `bootstrap`; datos ficticios (`LR_SEED=1`).
2. **Integración por flujos (U2):** cada pantalla se conectó a su contrato real (catálogo → pedido → pago → mis pedidos → panel), con pruebas de API por flujo antes de la interfaz.
3. **Suite automática contra el sistema real** (`LR_PRUEBAS_ENTORNO=docker pytest`): las mismas pruebas de la U2, ahora por HTTPS contra los contenedores, más persistencia, Vault, RabbitMQ y TLS reales.
4. **Recorridos desde el navegador** (`validacion/ejecutar.py`, Playwright): cada ejecución parte de la base vacía + datos ficticios (`--restaurar`), registra commit, entorno y evidencias por prueba, y corrobora interfaz, red, logs por correlación y MongoDB.
5. **Corrección y revalidación:** cada incidencia se corrige en un commit y se repite la ejecución completa (regresión).

**Reproducir todo** (≈ 30 min en un GitHub Codespace): `bash scripts/validar_real.sh "Nombre"`. Solo recorridos: `python3 validacion/ejecutar.py --ejecutor "Nombre" --restaurar`. Intervención manual: solo el protocolo responsivo en un teléfono real.

## 5. Resultados

### Recorridos desde el navegador: RUN01 (primera), RUN02 (tras INC-01/02) y RUN03 (versión final, tras INC-05/06)

| Prueba | Título | Tipo | Vistas | RUN01 | RUN02 | RUN03 | Observado en RUN03 |
|---|---|---|---|---|---|---|---|
| P01 | Catálogo desde la API y filtro | exito | EM | aprobada | aprobada | aprobada | 12 tarjetas iguales a la API; filtro Panes muestra 4 de 4 panes. / 12 tarjetas iguales a la API; filtro Panes muestra 4 de 4 panes. |
| P02 | Catálogo con inventory detenido y recuperación | fallo | EM | aprobada | aprobada | aprobada | Error 503 con mensaje y «Reintentar»; tras reiniciar inventory, 12 tarjetas. / Error 503 con mensaje y «Reintentar»; tras reiniciar inventory, 12 tarjetas. |
| P03 | Crear pedido de punta a punta | exito | EM | aprobada | aprobada | aprobada | Pedido LR-B3949959 201, total 22870 = Σ precios API; solicitud solo con ids y cantidades; correlación d49c61567349482b en auth, gateway, inventory, orders; base: awaiting_payment y reserva activa. / Pedido LR-42BD5B84 201, total 22870 = Σ precios API; solicitud solo con ids y cantidades; correlación 24954f34ba304105 en auth, gateway, inventory, orders; base: awaiting_payment y reserva activa. |
| P04 | Pagar, recargar y nueva sesión | exito | EM | aprobada | aprobada | aprobada | «Pagado» en pantalla, tras recargar y en sesión nueva; base status=paid. / «Pagado» en pantalla, tras recargar y en sesión nueva; base status=paid. |
| P05 | Stock insuficiente | limite | E | fallida | aprobada | aprobada | 409 insufficient_stock con mensaje en pantalla; sin pedido activo nuevo (solo queda el registro «rejected» de la saga) ni reserva; stock restaurado. |
| P06 | Reintento tras respuesta perdida (sin duplicar) | limite | E | aprobada | aprobada | aprobada | Mismo pedido LR-A56E86C4 en ambos intentos con la misma Idempotency-Key; un solo pedido nuevo en la base. |
| P07 | Pago rechazado | rechazo | E | aprobada | aprobada | aprobada | Aviso de rechazo; pedido LR-AAACDF81 sigue awaiting_payment con pago failed. |
| P08 | Mis pedidos con GraphQL | exito | EM | aprobada | aprobada | aprobada | Una consulta GraphQL; el pedido LR-B3949959 se muestra «Pagado» con el total de la base. / Una consulta GraphQL; el pedido LR-42BD5B84 se muestra «Pagado» con el total de la base. |
| P09 | Pantallas protegidas sin sesión | rechazo | EM | aprobada | aprobada | aprobada | Modal de acceso y aviso; API 401 sin datos del pedido. / Modal de acceso y aviso; API 401 sin datos del pedido. |
| P10 | Sesión vencida durante una compra | rechazo | E | fallida | aprobada | aprobada | 401; la interfaz abre el acceso; sin pedido nuevo. |
| P11 | Perfil: dato inválido y dato válido persistente | limite | EM | aprobada | aprobada | aprobada | Inválido → 400 con mensaje y base sin cambio; válido → +56 9 5555 0001 persiste tras recargar; restaurado. / Inválido → 400 con mensaje y base sin cambio; válido → +56 9 5555 0002 persiste tras recargar; restaurado. |
| P12 | Pedido ajeno | rechazo | EM | aprobada | aprobada | aprobada | «No encontramos ese pedido» sin datos; API 404; pedido de Ana sin cambios. / «No encontramos ese pedido» sin datos; API 404; pedido de Ana sin cambios. |
| P13 | Panel con rol sin permiso | rechazo | E | aprobada | aprobada | aprobada | Cliente: aviso y 403 con denegación en el gateway; auditoría sin datos personales ni acciones. |
| P14 | Personal avanza el pedido y el cliente lo ve | exito | EM | aprobada | aprobada | aprobada | Panel con nombre de la clienta; status=preparing con historial; la clienta ve «En preparación». / Panel con nombre de la clienta; status=preparing con historial; la clienta ve «En preparación». |
| P15 | Mis pedidos con inventory detenido | fallo | E | aprobada | aprobada | aprobada | 5 pedidos visibles con aviso de datos incompletos; tras reiniciar inventory, sin aviso. |
| P16 | Consulta GraphQL que excede el límite | limite | E | aprobada | aprobada | aprobada | Consultas con 6 alias y con exceso de tokens rechazadas sin datos. |
| P17 | Clave de servicio falsa y webhook sin firma válida | rechazo | - | aprobada | aprobada | aprobada | Clave falsa → 401 con «RECHAZADA» en el log de orders; webhook con firma falsa → 401. |

- **RUN01:** commit registrado `a3eadf7-modificado`, 2026-12-08T17:45:04-03:00, 26 variantes: 24 aprobadas, 2 fallidas, 0 bloqueadas.
- **RUN02:** commit registrado `b446ebb-modificado`, 2026-12-08T18:14:50-03:00, 26 variantes: 26 aprobadas, 0 fallidas, 0 bloqueadas.
- **RUN03:** commit registrado `06294a2`, 2026-12-08T20:01:18-03:00, 26 variantes: 26 aprobadas, 0 fallidas, 0 bloqueadas.

*Nota sobre versiones:* el sufijo «-modificado» significa que había archivos sin guardar al ejecutar. En ambas corridas eran solo evidencias generadas por los pasos previos del mismo script (`docs/evidencia/real`), no código: `b446ebb` = `60193fc` + evidencias de RUN01 (`git diff --stat 60193fc b446ebb` solo muestra evidencias). El ejecutor ahora excluye esas carpetas de la comprobación.

### Suite automática contra el sistema real

48 aprobadas, 0 fallidas, 3 omitidas (`docs/evidencia/real/junit.xml`). La primera corrida (misma sesión, antes de INC-03/04) tuvo 46 aprobadas y 2 fallidas.

| Archivo | Prueba | Resultado | Requisitos |
|---|---|---|---|
| test_01_validacion_modulo7 | test_V1_acceso_anonimo_al_catalogo | aprobada | R01 |
| test_01_validacion_modulo7 | test_V2_operacion_protegida_sin_sesion | aprobada | R06 |
| test_01_validacion_modulo7 | test_V2b_cookie_invalida_es_401 | aprobada | R06 |
| test_01_validacion_modulo7 | test_V3_administracion_con_rol_sin_permiso | aprobada | R10, R13 |
| test_01_validacion_modulo7 | test_V4_pedido_ajeno_no_devuelve_datos | aprobada | R07 |
| test_01_validacion_modulo7 | test_V5_acceso_directo_al_backend_sin_identidad | aprobada | R14 |
| test_01_validacion_modulo7 | test_V6_confirmar_pago_con_datos_alterados | aprobada | R05 |
| test_01_validacion_modulo7 | test_token_bearer_para_clientes_que_no_son_navegador | aprobada | R06 |
| test_02_flujos_y_reglas | test_registro_login_logout_y_cookie_segura | aprobada | R06 |
| test_02_flujos_y_reglas | test_login_generico_y_bloqueo_por_intentos | aprobada | R06 |
| test_02_flujos_y_reglas | test_csrf_origen_y_tipo_de_contenido | aprobada | R06 |
| test_02_flujos_y_reglas | test_rutas_inexistentes_y_verbos_no_permitidos | aprobada | R14 |
| test_02_flujos_y_reglas | test_formulario_de_contacto_y_limite_de_solicitudes | aprobada | R11 |
| test_02_flujos_y_reglas | test_flujo_completo_pedido_pago_y_preparacion | aprobada | R03, R04, R05, R09 |
| test_02_flujos_y_reglas | test_pago_rechazado_conserva_pedido_y_permite_reintento | aprobada | R05 |
| test_02_flujos_y_reglas | test_cancelar_libera_el_stock | aprobada | R04, R07 |
| test_02_flujos_y_reglas | test_stock_insuficiente_y_validaciones_del_pedido | aprobada | R03, R04 |
| test_02_flujos_y_reglas | test_concurrencia_no_se_vende_mas_de_lo_que_hay | aprobada | R04 |
| test_02_flujos_y_reglas | test_idempotency_key_no_duplica_pedidos | aprobada | R03 |
| test_02_flujos_y_reglas | test_expiracion_libera_stock_y_pago_tardio_requiere_reembolso | aprobada | R04, R05 |
| test_02_flujos_y_reglas | test_panel_de_administracion_y_productos | aprobada | R10, R13 |
| test_02_flujos_y_reglas | test_eliminar_cuenta_borra_perfil_y_anonimiza_pedidos | aprobada | R08 |
| test_02_flujos_y_reglas | test_los_logs_no_contienen_credenciales_ni_datos_personales | aprobada | R15 |
| test_02_flujos_y_reglas | test_filtros_del_catalogo_texto_y_disponibilidad | aprobada | R01, R02 |
| test_02_flujos_y_reglas | test_stock_fisico_no_baja_de_lo_reservado | aprobada | R04, R10 |
| test_03_graphql | test_agregacion_pedidos_con_productos_vigentes | aprobada | R07, R12 |
| test_03_graphql | test_cliente_ve_solo_lo_suyo_y_no_el_campo_cliente | aprobada | R07 |
| test_03_graphql | test_personal_ve_clientes_y_auditoria_no | aprobada | R09, R12 |
| test_03_graphql | test_panel_operacion_agrega_orders_e_inventory | aprobada | R12 |
| test_03_graphql | test_limites_de_consulta | aprobada | R12 |
| test_04_cliente_vault | test_lee_secreto_con_token_del_servicio_y_cachea | aprobada | R15 |
| test_04_cliente_vault | test_politica_de_minimo_privilegio | aprobada | R15 |
| test_04_cliente_vault | test_gestor_caido_usa_ultimo_valor_conocido_y_luego_falla_cerrado | aprobada | R15 |
| test_04_cliente_vault | test_politicas_generadas_por_servicio | aprobada | R15 |
| test_05_mensajeria_stomp | test_pedido_pagado_publica_evento_sin_datos_personales | omitida | R05 |
| test_05_mensajeria_stomp | test_credencial_incorrecta_es_rechazada_por_el_broker | omitida | R05 |
| test_05_mensajeria_stomp | test_broker_caido_no_afecta_el_pago | omitida | R05, R16 |
| test_05b_mensajeria_real | test_pedido_pagado_publica_evento_en_rabbitmq_sin_datos_personales | aprobada | R05 |
| test_05b_mensajeria_real | test_rabbitmq_rechaza_credencial_incorrecta | aprobada | R05 |
| test_05b_mensajeria_real | test_rabbitmq_detenido_no_afecta_el_pago | aprobada | R05, R16 |
| test_96_tls_real | test_tls_certificado_valido_y_cabeceras | aprobada | R06 |
| test_96_tls_real | test_tls_rechaza_certificado_no_confiable_y_texto_plano | aprobada | R06 |
| test_96_tls_real | test_cookie_de_sesion_secure_por_tls | aprobada | R06 |
| test_97_persistencia_real | test_datos_sobreviven_al_reinicio_de_mongodb | aprobada | R03, R05, R06 |
| test_97_persistencia_real | test_datos_sobreviven_a_bajar_y_subir_todo | aprobada | R03, R08, R15 |
| test_98_vault_real | test_politica_de_vault_minimo_privilegio_real | aprobada | R15 |
| test_98_vault_real | test_servicio_sin_token_no_lee_secretos | aprobada | R15 |
| test_99_resiliencia | test_inventory_caido_degrada_de_forma_controlada | aprobada | R16 |
| test_99_resiliencia | test_orders_caido_da_503_y_se_recupera | aprobada | R16 |
| test_99_resiliencia | test_auth_caido_falla_cerrado | aprobada | R16 |
| test_99_resiliencia | test_limite_de_profundidad_graphql | aprobada | R12, R14 |

### Persistencia

`test_97_persistencia_real`: tras reiniciar MongoDB y tras bajar y subir todo el sistema (sin borrar volúmenes) se conservan pedido, estado, total, stock, sesión y perfil; los datos ficticios no se duplican. En la interfaz, P04 comprueba «Pagado» tras recargar y en una sesión nueva.

## 6. Incidencias y correcciones

| ID | Origen (ejecución y evidencia) | Tipo | Impacto | Causa | Corrección | Versión | Nueva ejecución | Regresión | Estado |
|---|---|---|---|---|---|---|---|---|---|
| INC-01 | RUN01 · P10E (RUN01-P10E-E01..E05) | Defecto del sistema (frontend) | Alto: con la sesión vencida, «Confirmar y pagar» mostraba solo un error genérico; el usuario no sabía que debía volver a entrar. La API sí protegía (401, sin pedido nuevo). | api.js convertía el 401 en un error común; ninguna pantalla reaccionaba a «sesión vencida». | api.js avisa ante cualquier 401 fuera de /auth; cuenta.js (LR.sesionVencida) limpia la sesión de la vista y abre el acceso con un mensaje, conservando el carrito. Solo actúa si la vista creía tener sesión. | 60193fc | RUN02 · P10E aprobada | RUN02 completo: 26 de 26 (incluye P09 sin sesión); suite real 48 de 48. | Cerrada |
| INC-02 | RUN01 · P05E (RUN01-P05E-E01..E03) | Criterio de prueba incorrecto | Ninguno en el sistema: 409 insufficient_stock, mensaje correcto, sin reserva y stock intacto. La prueba falló porque contó todos los documentos de pedidos. | CA05 1.0 decía «no se crea ningún pedido», pero la máquina de estados de la U2 guarda un registro «rejected» como traza de la saga (orders/backend_api.py). El criterio contradecía el diseño documentado. | Protocolo 1.1: «no queda ningún pedido activo»; P05 cuenta pedidos con estado distinto de «rejected». No se cambió el sistema. Se mantiene visible que el cliente ve un pedido «Rechazado» en Mis pedidos. | 60193fc (protocolo 1.1) | RUN02 · P05E aprobada | Se repitió P05 completo con datos equivalentes. | Cerrada (criterio corregido; riesgo: cambiar un criterio tras un fallo, justificado aquí) |
| INC-03 | Suite real · test_login_generico_y_bloqueo_por_intentos | Configuración del entorno de prueba | Ninguno en el sistema: el bloqueo funcionó, pero duró 15 min (valor de producción) y la prueba esperaba 5 s. | docker-compose.pruebas.yml no fijaba LR_LOGIN_LOCK_SECONDS. | LR_LOGIN_LOCK_SECONDS=5 solo en el entorno de pruebas. | 60193fc | Suite real 48/48 | Suite completa. | Cerrada |
| INC-04 | Suite real · test_tls_certificado_valido_y_cabeceras | Configuración del entorno de prueba | Bajo: el sitio servido por HTTPS llamaba a la API por la dirección del Codespace (puerto 8080) y no por la misma dirección HTTPS. | El .env del Codespace fija LR_API_BASE a la URL pública del puerto 8080. | El entorno de pruebas fuerza LR_API_BASE=same-origin. | 60193fc | Suite real 48/48 | Suite completa. | Cerrada |
| INC-05 | MANUAL01 · M08 (MANUAL01-M08-E01..E03) | Defecto del sistema (interfaz móvil) | Medio: en un teléfono en vertical, el personal no ve el total ni el botón «Iniciar preparación» sin desplazar la tabla hacia el lado. La emulación automática (P14M) no lo detectó porque el botón existía en el DOM y Playwright lo pulsa aunque esté fuera de vista. | La tabla de pedidos del panel tiene 6 columnas y solo un contenedor con desplazamiento horizontal. | Bajo 768 px cada pedido se muestra como tarjeta (etiqueta por campo, botón a todo el ancho): custom.css y admin.js. | 80aabca | MANUAL02 · M08 aprobada (tarjetas; botón visible y funcional) | RUN03 completo 26/26 (P13, P14E/M) y suite real 48/48. | Cerrada (dispositivo real MANUAL02 + regresión automática RUN03 26/26) |
| INC-06 | MANUAL01 · M06 (MANUAL01-M06-E01) | Defecto del sistema (mensaje de error) | Bajo: el dato inválido se rechaza y la base no cambia (control correcto), pero el cliente ve «La solicitud no cumple el contrato.» sin saber qué corregir. P11 lo aprobó porque su criterio solo exigía «un mensaje». | pedidos.js mostraba el mensaje genérico del gateway e ignoraba error.details (campo inválido). | pedidos.js traduce los detalles por campo (teléfono, nombre, dirección) a un mensaje con el formato esperado. | 80aabca | MANUAL02 · M06 aprobada (mensaje por campo) | RUN03 completo 26/26 (P11E/M) y suite real 48/48. Lección: el criterio CA11 debería exigir un mensaje que indique el campo. | Cerrada (dispositivo real MANUAL02 + regresión automática RUN03 26/26) |

Los resultados de RUN01 no se borraron ni se mezclaron con RUN03: ambas carpetas se conservan.

## 7. Indicadores

Regla de consolidación (definida antes de resumir): una prueba distinta cuenta como aprobada en una ejecución si todas sus variantes (E/M) se aprueban, y como fallida si alguna falla. No hubo resultados intermitentes: cada variante corrió una vez por ejecución y no se repitió dentro de la misma ejecución. Los indicadores de la versión final usan solo RUN03.

| Indicador | Valor | Nota |
|---|---|---|
| Cobertura del diseño (interfaz) | 14/17 = 82.4 % | Requisitos con criterio y prueba de interfaz en el protocolo. Sin prueba de interfaz: R10, R11, R13 |
| Cobertura del diseño (interfaz + suite automática) | 17/17 = 100.0 % | Incluye pruebas de API contra el sistema real. |
| Ejecución del plan (RUN03) | 17/17 = 100.0 % | Bloqueadas: 0 · no ejecutadas: 0. |
| Aprobación observada (RUN03, versión final) | 17/17 = 100.0 % | Variantes E/M: 26 aprobadas, 0 fallidas de 26. |
| Aprobación observada (RUN01, primera ejecución) | 15/17 = 88.2 % | Variantes: 24 aprobadas, 2 fallidas. Otra versión: no se suma con RUN03. |
| Aprobación observada (RUN02, intermedia) | 17/17 = 100.0 % | Versión 60193fc; antes de las correcciones del protocolo manual. |
| Protocolo manual en teléfono real (Samsung Galaxy A15) | MANUAL01: 5/8 aprobadas (2 fallidas, 1 no ejecutada) · MANUAL02: 3/3 · consolidado 8/8 | Pasos manuales distintos de las pruebas P; no se suman a la aprobación observada. |
| Suite automática contra el sistema real | 48 aprobadas · 0 fallidas · 3 omitidas | Omitidas: broker STOMP en memoria, reemplazado por RabbitMQ real (test_05b). |
| Logro demostrado | 14/17 = 82.4 % | Parcialmente demostrados: R10, R11, R15 (3). No demostrados: 0. Un parcial no cuenta como logrado. |

Los porcentajes no equivalen a probabilidad de éxito en producción.

## 8. Análisis

- **Esperado vs observado:** en esta última versión se observaron todos los criterios del protocolo. Se diagnosticaron los puntos señalados en la entrega anterior y se corrigieron defectos de la implementación del sitio. P10 reveló un defecto que afectaba a un flujo completo desde la experiencia del usuario (la compra quedaba trabada sin indicar qué hacer), aunque el control de seguridad funcionaba (401, sin pedido). P05 falló por un criterio mal redactado, no por el sistema. En el teléfono real aparecieron dos defectos de interfaz que la emulación no detectó (INC-05: acción del panel fuera de vista; INC-06: mensaje de error sin indicar el campo); ambos se corrigieron y se revalidaron en el mismo teléfono y con RUN03.
- **Fallos limitados a condiciones específicas:** INC-03 e INC-04 dependían solo de la configuración del entorno de pruebas.
- **Corroboración entre capas:** las pruebas de éxito y rechazo críticas (P03, P04, P05, P06, P10, P12, P14) comparan la pantalla, la respuesta de la API, los logs con la misma correlación y la base de datos; un 200 o un mensaje de la pantalla no se aceptó solo.
- **Carga:** la medición real de la U2 (25 clientes simultáneos, `docs/evidencia/real/carga-real.md`) dio 0 errores en 1 275 solicitudes, pero solo el panel cumplió su p95 objetivo, con la CPU saturada (2 vCPU compartidas por el sistema y el generador). Esta unidad no fija objetivos de rendimiento, por lo que no se concluye sobre la fluidez con muchos usuarios.

**Amenazas a la validez:** datos sintéticos y pocos (12 productos, 5 usuarios); vista móvil automática por emulación y un solo teléfono real (Samsung Galaxy A15, Chrome); proveedor de pagos sandbox (doble de prueba); Vault en modo desarrollo; entorno único (un Codespace de 2 vCPU); el mismo autor implementó y validó los flujos (sesgo del observador, mitigado con criterios escritos antes y verificación automática); una sola ejecución final por prueba.

## 9. Conclusiones

### Matriz de conclusiones

| Req. | Afirmación | Criterio(s) | Ejecuciones y evidencias | Resultado | Límite de validez | Riesgo pendiente | Próxima acción |
|---|---|---|---|---|---|---|---|
| R01 | El catálogo de la pantalla coincide con la API en nombre y precio (12 productos), en escritorio y móvil. | CA01, CA02 | RUN03-P01, RUN03-P02; suite real (2 pruebas) | Demostrado | Datos sintéticos (12 productos). | — | — |
| R02 | El filtro por categoría muestra solo esa categoría; el filtro por texto y disponibilidad se verificó en la API. | CA01, CA02 | RUN03-P01, RUN03-P02; suite real (1 prueba) | Demostrado | Filtro por texto validado solo en la API, no en la pantalla. | Bajo | Agregar el filtro de texto a P01. |
| R03 | El pedido se crea con precios del servidor; el navegador envía solo ids y cantidades; la base guarda el mismo total; un reintento con la misma Idempotency-Key no duplica. | CA03, CA05, CA06 | RUN03-P03, RUN03-P05, RUN03-P06; suite real (5 pruebas) | Demostrado | Un solo cliente por prueba de interfaz; concurrencia solo en la API. | — | — |
| R04 | Sin stock suficiente se rechaza (409) sin reservar; la concurrencia no sobrevende; cancelar y vencer liberan stock. | CA03, CA05, CA06 | RUN03-P03, RUN03-P05, RUN03-P06; suite real (6 pruebas) | Demostrado | Concurrencia probada con hilos desde una máquina, no con usuarios reales simultáneos. | Medio | Repetir la concurrencia con más clientes y sin compartir CPU con el sistema. |
| R05 | El pedido queda pagado solo tras el resultado firmado: «Pagado» en pantalla, en la base, al recargar y en sesión nueva; un rechazo deja el pedido pendiente; una firma falsa recibe 401; el aviso por RabbitMQ no lleva datos personales. | CA04, CA07 | RUN03-P04, RUN03-P07; suite real (8 pruebas) | Demostrado | Proveedor de pagos SANDBOX (doble de prueba): se concluye sobre el contrato simulado, no sobre un proveedor real. | Alto | Integrar un sandbox externo real (p. ej. Webpay de integración) y repetir P04/P07. |
| R06 | Registro, inicio y cierre funcionan; sin sesión o con sesión vencida la API responde 401 y la interfaz pide iniciar sesión (P10 corregido, INC-01); cookie Secure/HttpOnly sobre TLS; bloqueo tras intentos fallidos. | CA09, CA10 | RUN03-P09, RUN03-P10; suite real (10 pruebas) | Demostrado | TLS con autoridad local (tls internal), no un certificado público. | Bajo | Certificado público al publicar. |
| R07 | Cada cliente ve solo sus pedidos: el pedido ajeno devuelve «no encontrado» sin datos y no cambia. | CA08, CA12, CA13 | RUN03-P08, RUN03-P12, RUN03-P15; suite real (4 pruebas) | Demostrado | — | — | — |
| R08 | Un teléfono inválido se rechaza sin tocar la base; uno válido persiste al recargar. La eliminación de cuenta borra el perfil y anonimiza pedidos. | CA11 | RUN03-P11; suite real (2 pruebas) | Demostrado | Eliminar cuenta validado solo en la API (es irreversible). | Bajo | Agregar un recorrido de interfaz para eliminar cuenta con un usuario desechable. |
| R09 | El personal avanza el pedido a «En preparación», la base guarda el historial y la clienta ve el nuevo estado. | CA14, CA15 | RUN03-P13, RUN03-P14; suite real (2 pruebas) | Demostrado | Solo se avanzó un paso en la interfaz; los demás pasos y los saltos inválidos (409) se verificaron en la API. | — | — |
| R10 | Los permisos y operaciones de inventario y catálogo se verificaron en la API (incluye 403 por rol). | suite | suite real (3 pruebas) | Parcial | La pantalla de inventario no tiene prueba de interfaz en el protocolo (F10). | Medio | Agregar P18: ajustar stock desde admin.php y comprobar la base y el catálogo. |
| R11 | El mensaje de contacto se guarda y el límite de solicitudes actúa (API). | suite | suite real (1 prueba) | Parcial | La pantalla contacto.php no tiene prueba de interfaz. | Bajo | Agregar un recorrido de interfaz de contacto. |
| R12 | El panel y Mis pedidos se arman con una consulta GraphQL que agrega orders, inventory y clients; consultas que exceden límites se rechazan sin datos. | CA08, CA12, CA13, CA14, CA15 | RUN03-P08, RUN03-P12, RUN03-P13, RUN03-P14, RUN03-P15; suite real (5 pruebas) | Demostrado | Volumen de 5 000 pedidos sintéticos. | — | — |
| R13 | Solo administración crea cuentas del personal; un cliente recibe 403 (API). | suite | suite real (2 pruebas) | Demostrado | Sin pantalla por diseño; no se probó que el personal (staff) reciba 403 al crear usuarios. | Bajo | Agregar el caso staff → 403 a test_V3. |
| R14 | Los puertos internos no son accesibles desde fuera; una clave de servicio falsa recibe 401 y queda registrada; sin identidad de servicio no hay acceso. | CA16, CA17 | RUN03-P16, RUN03-P17; suite real (3 pruebas) | Demostrado | — | — | — |
| R15 | Cada servicio lee de Vault solo sus secretos (403 para los ajenos), sin token no lee nada; los logs no contienen credenciales. | CA16, CA17 | RUN03-P16, RUN03-P17; suite real (8 pruebas) | Parcial | Vault en modo desarrollo; la rotación y la caída del gestor se probaron con el cliente contra un Vault simulado, no contra el real. | Medio | Probar rotación real (cambiar un secreto y verificar que el servicio lo toma) y Vault detenido. |
| R16 | Con inventory detenido el catálogo muestra error con «Reintentar» y Mis pedidos sigue mostrando estados con aviso; al volver el servicio se recupera; auth caído falla cerrado; RabbitMQ caído no afecta el pago. | CA02, CA13 | RUN03-P02, RUN03-P15; suite real (4 pruebas) | Demostrado | Caídas provocadas deteniendo contenedores, no fallos parciales (latencia, red intermitente). | Medio | Agregar pruebas de latencia alta en una dependencia. |
| R17 | Los 9 recorridos con vista móvil se aprobaron con emulación Pixel 7 (412×915). En un teléfono real, el protocolo manual encontró 2 defectos que la emulación no detectó (INC-05, INC-06); tras corregirlos, los 8 pasos quedaron aprobados (MANUAL01 + MANUAL02), por HTTP y por el borde HTTPS. | CA01, CA02, CA03, CA04, CA08, CA09, CA11, CA12, CA14 | RUN03-P01, RUN03-P02, RUN03-P03, RUN03-P04, RUN03-P08, RUN03-P09, RUN03-P11, RUN03-P12, RUN03-P14 | Demostrado | Un solo teléfono (Samsung Galaxy A15, Android, Chrome); otros navegadores (Safari/iOS) no probados. | Bajo | Repetir el protocolo manual en un iPhone (Safari). |

### Por recorrido crítico

- **CR1 · Compra y pago:** en RUN03, desde escritorio y móvil, el pedido se creó con precios del servidor, quedó reservado, se pagó por el resultado firmado y la base, la recarga y una sesión nueva mostraron el mismo estado. Los rechazos (sin stock, pago rechazado, sesión vencida) no dejaron pedidos activos ni reservas, y un reintento tras perder la respuesta no duplicó. Límite: proveedor sandbox.
- **CR2 · Mis pedidos y mi perfil:** la consulta GraphQL mostró los mismos estados y totales que la base; el pedido ajeno se negó sin datos; con inventory caído se mantuvo la información de orders con aviso. El perfil rechazó datos inválidos y persistió los válidos.
- **CR3 · Panel del personal:** el personal vio el nombre de la clienta y avanzó el pedido; la clienta vio el cambio. Un cliente recibió 403 y auditoría vio el panel sin datos personales ni acciones.

**Conclusión global:** en el entorno evaluado (Docker Compose en un Codespace, versión `06294a2`), 14 de 17 requisitos quedan demostrados con evidencia corroborada entre interfaz, servicios y datos, y 3 quedan parcialmente demostrados (inventario y contacto sin prueba de interfaz; rotación real de secretos en Vault). No se afirma que el sistema esté listo para producción: falta un proveedor de pagos real, Vault persistente, certificado público y pruebas de rendimiento en un entorno separado.

## 10. Limitaciones y acciones pendientes

- **R02:** Agregar el filtro de texto a P01. (riesgo bajo).
- **R04:** Repetir la concurrencia con más clientes y sin compartir CPU con el sistema. (riesgo medio).
- **R05:** Integrar un sandbox externo real (p. ej. Webpay de integración) y repetir P04/P07. (riesgo alto).
- **R06:** Certificado público al publicar. (riesgo bajo).
- **R08:** Agregar un recorrido de interfaz para eliminar cuenta con un usuario desechable. (riesgo bajo).
- **R10:** Agregar P18: ajustar stock desde admin.php y comprobar la base y el catálogo. (riesgo medio).
- **R11:** Agregar un recorrido de interfaz de contacto. (riesgo bajo).
- **R13:** Agregar el caso staff → 403 a test_V3. (riesgo bajo).
- **R15:** Probar rotación real (cambiar un secreto y verificar que el servicio lo toma) y Vault detenido. (riesgo medio).
- **R16:** Agregar pruebas de latencia alta en una dependencia. (riesgo medio).
- **R17:** Repetir el protocolo manual en un iPhone (Safari). (riesgo bajo).

## 11. Bitácora y contribuciones

Equipo de un integrante (XP27): Matías Palma Santana realizó planificación, implementación, ejecución y análisis. Se usó Claude (Anthropic) como asistente de programación y aprendizaje, declarado también en la U2. El historial completo está en `bitacora.md`.
