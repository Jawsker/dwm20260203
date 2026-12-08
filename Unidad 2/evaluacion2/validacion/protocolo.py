"""Protocolo de validación de la Unidad 3 (versión del protocolo: PROTOCOLO_VERSION).

Fuente única de requisitos (R), flujos (F), criterios de aceptación (CA) y pruebas (P). Los documentos del
expediente (docs/unidad3) y el ejecutor (validacion/ejecutar.py) leen este archivo, así que una prueba no puede
ejecutarse con un criterio distinto del documentado. Los criterios se fijaron ANTES de ejecutar; cualquier cambio
posterior se registra en CAMBIOS_PROTOCOLO con su motivo y las pruebas que deben repetirse.

Los IDs de requisito conservan la numeración de la Unidad 2 (RF1 → R01, RNF1 → R14, …).
"""

PROTOCOLO_VERSION = "1.1"
LINEA_BASE = {"commit": "29cc037", "tag": "u3-linea-base",
              "descripcion": "Versión entregada y evaluada en la Unidad 2 (Evaluación 2 + video de integración)."}

CAMBIOS_PROTOCOLO = [
    {"version": "1.1", "fecha": "2026-12-08", "commit": "60193fc",
     "cambio": "CA05: «no se crea ningún pedido» → «no queda ningún pedido activo»; P05 cuenta los pedidos con estado "
               "distinto de «rejected».",
     "motivo": "RUN01-P05E mostró 409, sin reserva y stock intacto, pero contó un documento nuevo: el registro «rejected» "
               "que orders guarda por diseño (máquina de estados de la U2: pending_reservation → rejected). El criterio "
               "1.0 contradecía ese diseño documentado; la propiedad protegida (no vender ni reservar sin stock) no cambia. "
               "El sistema no se modificó para este caso. Nota: el número de versión se actualizó después de RUN02, por "
               "eso RUN02 registra «1.0» aunque ya usó este criterio (ver INC-02).",
     "repetir": ["P05"]},
    {"version": "1.1", "fecha": "2026-12-08", "commit": "(este)",
     "cambio": "F10 (inventario) deja de listar CA06, que pertenece a F03 (idempotencia); F10 queda sin prueba de interfaz.",
     "motivo": "Error de transcripción detectado al construir la matriz de trazabilidad. No cambia ninguna ejecución.",
     "repetir": []},
]

# ------------------------------------------------------------------------------------------- requisitos
REQUISITOS = {
    "R01": ("RF1", "Ver el catálogo con precios y disponibilidad vigentes"),
    "R02": ("RF2", "Filtrar el catálogo por categoría y texto"),
    "R03": ("RF3", "Crear un pedido con precios y total calculados por el servidor"),
    "R04": ("RF4", "Reservar stock sin sobreventa y liberarlo al cancelar o vencer"),
    "R05": ("RF5", "Pagar; el pedido queda pagado solo por un resultado firmado del proveedor"),
    "R06": ("RF6", "Crear cuenta, iniciar y cerrar sesión de forma segura"),
    "R07": ("RF7", "Consultar y cancelar solo los pedidos propios"),
    "R08": ("RF8", "Ver, editar y eliminar el perfil propio"),
    "R09": ("RF9", "Personal: ver pedidos y avanzar su estado"),
    "R10": ("RF10", "Personal y administración: inventario y catálogo"),
    "R11": ("RF11", "Enviar mensajes de contacto"),
    "R12": ("RF12", "Panel de operación agregado (GraphQL)"),
    "R13": ("RF13", "Altas de personal solo por administración"),
    "R14": ("RNF1", "Sin acceso directo a servicios privados; identidad de servicio por arista"),
    "R15": ("RNF2", "Secretos en gestor, rotables y con degradación segura"),
    "R16": ("RNF4", "Degradación controlada ante caída de dependencias y recuperación"),
    "R17": ("RNF-U3", "La interfaz funciona en escritorio y móvil contra el mismo backend"),
}

# ------------------------------------------------------------------------------------------- flujos
# id: (nombre, requisitos, objetivo del usuario, rol, pantalla, servicios y protocolos, datos afectados,
#      criticidad, justificación del riesgo, estado inicial (línea base), dependencia externa, criterios)
FLUJOS = {
    "F01": ("Consultar y filtrar catálogo", ["R01", "R02"], "Elegir productos sin gluten", "visitante, cliente",
            "productos.php", "Frontend → Gateway (HTTP/JSON) → inventory", "products (lectura)", "Media",
            "Un fallo impide vender, pero no altera datos.", "Integrado en U2 (API real, sin datos locales).",
            "ninguna", ["CA01", "CA02"]),
    "F02": ("Registrarse, iniciar y cerrar sesión", ["R06"], "Acceder a su cuenta", "visitante, cliente",
            "modal de acceso (todas)", "Frontend → Gateway → auth (+clients en registro)", "users, sessions, clients",
            "Alta", "Un fallo expone cuentas o bloquea todas las operaciones protegidas.", "Integrado en U2.",
            "ninguna", ["CA09", "CA10"]),
    "F03": ("Crear pedido y reservar stock", ["R03", "R04"], "Comprar productos", "cliente", "productos.php",
            "Frontend → Gateway → orders → inventory", "orders, idempotency, products, reservations", "Alta",
            "Cambio de estado con dinero y stock: errores de precio, sobreventa o duplicados afectan al negocio.",
            "Integrado en U2.", "ninguna", ["CA03", "CA05", "CA06"]),
    "F04": ("Pagar pedido", ["R05"], "Pagar y dejar el pedido listo para retiro", "cliente", "pago.php",
            "Frontend → Gateway → orders → payments → (webhook firmado) → orders → inventory",
            "payments, webhook_events, orders, reservations", "Alta",
            "Un pago falso o perdido produce entregas sin cobro o cobros sin pedido.",
            "Integrado en U2 con proveedor sandbox.", "Proveedor de pagos: SANDBOX (doble de prueba dentro de payments)",
            ["CA04", "CA07"]),
    "F05": ("Consultar mis pedidos (GraphQL)", ["R07", "R12"], "Ver el estado de sus compras", "cliente",
            "mis-pedidos.php", "Frontend → Gateway → graphql → orders, inventory", "orders, products (lectura)", "Alta",
            "Expone datos comerciales: un fallo de permisos filtra pedidos ajenos.", "Integrado en U2.", "ninguna",
            ["CA08", "CA12", "CA13"]),
    "F06": ("Ver y editar mi perfil", ["R08"], "Mantener sus datos de contacto", "cliente", "mis-pedidos.php (Mi perfil)",
            "Frontend → Gateway → clients", "clients", "Media",
            "Datos personales: una escritura indebida o ajena afecta privacidad.", "Integrado en U2.", "ninguna",
            ["CA11"]),
    "F07": ("Eliminar mi cuenta", ["R08"], "Retirar sus datos", "cliente", "mis-pedidos.php",
            "Frontend → Gateway → auth, clients, orders", "users, sessions, clients, orders (anonimiza)", "Media",
            "Irreversible; se valida solo con pruebas automáticas de U2.", "Integrado en U2.", "ninguna", []),
    "F08": ("Enviar mensaje de contacto", ["R11"], "Consultar a la tienda", "visitante", "contacto.php",
            "Frontend → Gateway → clients", "contact_messages", "Baja", "No afecta pedidos ni dinero.",
            "Integrado en U2.", "ninguna", []),
    "F09": ("Panel del personal: ver pedidos y avanzar estado", ["R09", "R12"], "Preparar y entregar pedidos",
            "personal, administración, auditoría", "admin.php", "Frontend → Gateway → graphql → orders, inventory, clients; "
            "Gateway → orders (cambio de estado)", "orders (historial de estados)", "Alta",
            "Acceso por rol: un fallo deja a clientes cambiar estados o a auditoría ver datos personales.",
            "Integrado en U2.", "ninguna", ["CA14", "CA15"]),
    "F10": ("Administrar inventario y catálogo", ["R10"], "Mantener stock y productos", "personal, administración",
            "admin.php (Inventario)", "Frontend → Gateway → inventory", "products", "Media",
            "Stock incorrecto produce sobreventa o ventas perdidas.", "Integrado en U2.", "ninguna", []),
    "F11": ("Alta de cuentas del personal", ["R13"], "Dar acceso al equipo", "administración", "(solo API)",
            "Gateway → auth", "users", "Media", "Sin pantalla; validado con pruebas automáticas de U2.",
            "Integrado en U2 (sin pantalla).", "ninguna", []),
    "F12": ("Aviso de pedido pagado por mensajería", ["R05"], "Que la tienda se entere del pedido", "sistema",
            "(sin pantalla)", "orders → STOMP (/queue/pedidos) → consumidor", "ninguno (mensaje)", "Baja",
            "Si falla, el pedido sigue pagado; solo se pierde el aviso.", "Integrado en U2.",
            "Broker RabbitMQ (real en Docker)", []),
    "F13": ("Seguridad entre servicios", ["R14", "R15"], "—", "sistema", "(sin pantalla)",
            "Servicio → servicio con clave de arista desde Vault", "—", "Alta",
            "Una llamada interna sin control permitiría saltarse el gateway.", "Integrado en U2.",
            "Vault (real en Docker, modo desarrollo)", ["CA16", "CA17"]),
}

RECORRIDOS_CRITICOS = {
    "CR1": ("Compra y pago", ["F03", "F04"],
            "Cambio persistente de estado con dinero y stock (orders, inventory, payments)."),
    "CR2": ("Mis pedidos y mi perfil", ["F05", "F06"],
            "Lectura protegida y agregada de datos propios (graphql, orders, inventory, clients)."),
    "CR3": ("Panel del personal", ["F09"],
            "Acceso protegido por rol y cambio de estado hecho por otro actor (orders, graphql, clients)."),
}

# ------------------------------------------------------------------------------------------- criterios
CRITERIOS = {
    "CA01": ("F01", "El catálogo muestra los 12 productos que devuelve GET /api/v1/products, con el mismo nombre y "
                    "precio; filtrar por «Panes» muestra solo productos de esa categoría."),
    "CA02": ("F01", "Si inventory no responde, la pantalla muestra un mensaje comprensible con «Reintentar» (no una "
                    "lista vacía presentada como válida) y, al volver el servicio, «Reintentar» carga el catálogo."),
    "CA03": ("F03", "Al confirmar, el navegador envía solo product_id y qty; la respuesta es 201 con un pedido cuyo "
                    "total = Σ(precio de la API × cantidad); el pedido existe en la base de orders con ese total y "
                    "estado awaiting_payment, y existe una reserva activa en inventory; el gateway, auth, orders e "
                    "inventory registran la misma referencia de correlación."),
    "CA04": ("F04", "Al aprobar el pago sandbox, la interfaz muestra «Pagado»; la base de orders tiene status=paid; "
                    "el estado se mantiene al recargar y al abrir una sesión nueva."),
    "CA05": ("F03", "Si se pide más unidades de las disponibles, la interfaz muestra el mensaje de stock "
                    "insuficiente, no queda ningún pedido activo y el stock no cambia."),
    "CA06": ("F03", "Si la respuesta de creación se pierde y el usuario reintenta, se obtiene el MISMO pedido: la base "
                    "de orders tiene exactamente un pedido nuevo para esa acción."),
    "CA07": ("F04", "Si el pago es rechazado, la interfaz lo informa, el pedido sigue awaiting_payment con pago "
                    "fallido y no queda pagado."),
    "CA08": ("F05", "Mis pedidos se obtiene con una sola consulta GraphQL que combina orders e inventory y muestra el "
                    "mismo estado y total que la base."),
    "CA09": ("F02", "Sin sesión, las pantallas protegidas piden iniciar sesión y la API responde 401 sin datos."),
    "CA10": ("F02", "Con la sesión vencida, una operación protegida no se ejecuta (401), la interfaz pide iniciar "
                    "sesión y no se crea ningún registro."),
    "CA11": ("F06", "Un teléfono con formato inválido se rechaza con un mensaje y no cambia la base; uno válido se "
                    "guarda en clients y se mantiene al recargar."),
    "CA12": ("F05", "Otro cliente que abre el pedido ajeno recibe «no encontrado» sin ningún dato del pedido, y el "
                    "pedido no cambia."),
    "CA13": ("F05", "Si inventory no responde, Mis pedidos sigue mostrando los pedidos (estado y total desde orders) "
                    "con un aviso de datos incompletos, sin presentar los datos de producto como completos."),
    "CA14": ("F09", "El personal ve el pedido con nombre del cliente (graphql→clients) y al «Iniciar preparación» la "
                    "base queda en preparing con historial; el cliente ve «En preparación»."),
    "CA15": ("F09", "Un cliente que abre el panel ve un aviso y la API de administración le responde 403; el gateway "
                    "registra la denegación. Auditoría ve pedidos sin datos personales ni acciones."),
    "CA16": ("F13", "Una consulta GraphQL que excede la profundidad o la cantidad de alias configuradas se rechaza "
                    "con un error y sin datos."),
    "CA17": ("F13", "Una llamada directa a un servicio privado con una clave de servicio falsa recibe 401 y el "
                    "servicio registra el rechazo; un webhook con firma inválida recibe 401."),
}

# ------------------------------------------------------------------------------------------- pruebas
# vistas: E = escritorio 1366×768; M = móvil (emulación Pixel 7, 412×915). tipo: exito | rechazo | limite | fallo
PRUEBAS = {
    "P01": dict(flujo="F01", ca=["CA01"], cr=None, tipo="exito", vistas="EM", titulo="Catálogo desde la API y filtro",
                pre="Sistema recién restaurado; sin sesión.",
                pasos="Abrir productos.php; leer las tarjetas; comparar con GET /api/v1/products; pulsar el filtro «Panes».",
                esperado="12 tarjetas con nombre y precio iguales a la API; con el filtro, solo categoría panes.",
                verificacion="Captura; respuesta de la API; comparación automática nombre/precio.",
                restauracion="No modifica datos."),
    "P02": dict(flujo="F01", ca=["CA02"], cr=None, tipo="fallo", vistas="EM", titulo="Catálogo con inventory detenido y recuperación",
                pre="Sistema operativo; se detiene el contenedor inventory.",
                pasos="Detener inventory; abrir productos.php; observar; iniciar inventory; pulsar «Reintentar».",
                esperado="Mensaje de error con «Reintentar» y cero tarjetas; tras reiniciar, 12 tarjetas.",
                verificacion="Capturas antes/después; estado HTTP 503 de la API; log del gateway.",
                restauracion="Se vuelve a iniciar inventory dentro de la prueba."),
    "P03": dict(flujo="F03", ca=["CA03"], cr="CR1", tipo="exito", vistas="EM", titulo="Crear pedido de punta a punta",
                pre="Cliente ana@ejemplo.cl con sesión; stock suficiente.",
                pasos="Agregar 2 × p01 y 1 × p05; «Confirmar y pagar».",
                esperado="Solicitud con solo ids y cantidades; 201; total = Σ precios API; pedido awaiting_payment en "
                         "la base; reserva activa; misma correlación en gateway, auth, orders e inventory.",
                verificacion="Red (solicitud/respuesta); logs filtrados por correlación; consulta a MongoDB.",
                restauracion="Pedido queda pendiente; lo usa P04. La restauración completa es reiniciar el entorno."),
    "P04": dict(flujo="F04", ca=["CA04"], cr="CR1", tipo="exito", vistas="EM", titulo="Pagar, recargar y nueva sesión",
                pre="Pedido de P03 en awaiting_payment.",
                pasos="«Aprobar pago (sandbox)»; recargar; abrir un contexto nuevo, iniciar sesión y ver Mis pedidos.",
                esperado="«Pagado» en pantalla; status=paid en la base; «Pagado» tras recargar y en la sesión nueva.",
                verificacion="Capturas; consulta a MongoDB; logs de orders/payments.",
                restauracion="Pedido queda pagado (reutilizado por P14 y P15)."),
    "P05": dict(flujo="F03", ca=["CA05"], cr="CR1", tipo="limite", vistas="E", titulo="Stock insuficiente",
                pre="El personal fija el stock de p09 en 1 (vía API); cliente con sesión.",
                pasos="Agregar 2 × p09; «Confirmar y pagar».",
                esperado="Mensaje «No alcanza el stock…»; no queda pedido activo (orders guarda solo un registro «rejected» para auditoría); stock de p09 sigue en 1 sin reserva nueva.",
                verificacion="Captura; respuesta 409; conteo de pedidos y documento del producto en MongoDB.",
                restauracion="El personal devuelve el stock original de p09."),
    "P06": dict(flujo="F03", ca=["CA06"], cr="CR1", tipo="limite", vistas="E", titulo="Reintento tras respuesta perdida (sin duplicar)",
                pre="Cliente con sesión; se intercepta la primera respuesta de POST /orders y se corta (el servidor sí la procesa).",
                pasos="Agregar 1 × p02; confirmar (falla la red); confirmar de nuevo.",
                esperado="Primer intento muestra error; el segundo lleva al pago del MISMO pedido; un solo pedido nuevo en la base.",
                verificacion="Red (misma Idempotency-Key); conteo de pedidos del cliente antes y después en MongoDB.",
                restauracion="Pedido queda pendiente; vence solo."),
    "P07": dict(flujo="F04", ca=["CA07"], cr="CR1", tipo="rechazo", vistas="E", titulo="Pago rechazado",
                pre="Cliente con un pedido nuevo awaiting_payment.",
                pasos="Crear pedido de 1 × p03; «Rechazar pago (sandbox)».",
                esperado="Aviso «El pago fue rechazado»; status sigue awaiting_payment y payment.status=failed.",
                verificacion="Captura; MongoDB.",
                restauracion="Pedido queda pendiente; vence solo."),
    "P08": dict(flujo="F05", ca=["CA08"], cr="CR2", tipo="exito", vistas="EM", titulo="Mis pedidos con GraphQL",
                pre="Ana tiene al menos un pedido (P03/P04).",
                pasos="Abrir mis-pedidos.php.",
                esperado="Una solicitud POST /api/v1/graphql; la lista muestra el pedido con el mismo estado y total que la base.",
                verificacion="Red; comparación con MongoDB; log de graphql por correlación.",
                restauracion="No modifica datos."),
    "P09": dict(flujo="F02", ca=["CA09"], cr="CR2", tipo="rechazo", vistas="EM", titulo="Pantallas protegidas sin sesión",
                pre="Contexto de navegador sin cookies.",
                pasos="Abrir mis-pedidos.php; llamar GET /api/v1/orders/{id de Ana} sin sesión.",
                esperado="Aviso «Inicia sesión…» y modal; API 401 sin datos del pedido.",
                verificacion="Captura; respuesta de la API.",
                restauracion="No modifica datos."),
    "P10": dict(flujo="F02", ca=["CA10"], cr="CR2", tipo="rechazo", vistas="E", titulo="Sesión vencida durante una compra",
                pre="Cliente con sesión; se vence su sesión en la base (last_seen antiguo).",
                pasos="Agregar 1 × p04; vencer la sesión; «Confirmar y pagar».",
                esperado="La interfaz pide iniciar sesión; no se crea pedido; la API respondió 401.",
                verificacion="Captura; Red; conteo de pedidos en MongoDB; log de auth (sesión vencida).",
                restauracion="Nueva sesión en las pruebas siguientes."),
    "P11": dict(flujo="F06", ca=["CA11"], cr="CR2", tipo="limite", vistas="EM", titulo="Perfil: dato inválido y dato válido persistente",
                pre="Cliente beto@ejemplo.cl con sesión.",
                pasos="Escribir teléfono «abc» y guardar; luego un teléfono válido y guardar; recargar.",
                esperado="Mensaje de validación y base sin cambio; luego teléfono nuevo en pantalla tras recargar y en la base.",
                verificacion="Capturas; MongoDB (clients).",
                restauracion="Se restaura el teléfono original al final."),
    "P12": dict(flujo="F05", ca=["CA12"], cr="CR2", tipo="rechazo", vistas="EM", titulo="Pedido ajeno",
                pre="Pedido de Ana (P03); Beto con sesión.",
                pasos="Beto abre el enlace de pago del pedido de Ana (pago.php?order={id}&ref={referencia}); llama GET /api/v1/orders/{id}.",
                esperado="«No encontramos ese pedido» sin datos; API 404; el pedido de Ana no cambia.",
                verificacion="Captura; respuesta; MongoDB antes/después.",
                restauracion="No modifica datos."),
    "P13": dict(flujo="F09", ca=["CA15"], cr="CR3", tipo="rechazo", vistas="E", titulo="Panel con rol sin permiso",
                pre="Cliente con sesión; luego auditoría.",
                pasos="Cliente abre admin.php y llama GET /api/v1/admin/products; luego auditoría abre el panel.",
                esperado="Aviso al cliente y 403; denegación en el log del gateway; auditoría sin nombres ni botones.",
                verificacion="Capturas; respuesta; log del gateway.",
                restauracion="No modifica datos."),
    "P14": dict(flujo="F09", ca=["CA14"], cr="CR3", tipo="exito", vistas="EM", titulo="Personal avanza el pedido y el cliente lo ve",
                pre="Pedido pagado de Ana (P04); personal tienda@libreyrico.test.",
                pasos="Personal abre el panel y pulsa «Iniciar preparación»; Ana abre Mis pedidos.",
                esperado="Nombre de la clienta en el panel; status=preparing con historial en la base; Ana ve «En preparación».",
                verificacion="Capturas; MongoDB; log de orders.",
                restauracion="Pedido queda en preparación."),
    "P15": dict(flujo="F05", ca=["CA13"], cr="CR2", tipo="fallo", vistas="E", titulo="Mis pedidos con inventory detenido",
                pre="Ana con pedidos; se detiene inventory.",
                pasos="Detener inventory; abrir Mis pedidos; iniciar inventory; recargar.",
                esperado="Aviso «Algunos datos no pudieron cargarse» con estados y totales visibles; tras reiniciar, sin aviso.",
                verificacion="Capturas; respuesta GraphQL con errors; log de graphql.",
                restauracion="Inventory vuelve a iniciarse dentro de la prueba."),
    "P16": dict(flujo="F13", ca=["CA16"], cr="CR2", tipo="limite", vistas="E", titulo="Consulta GraphQL que excede el límite",
                pre="Cliente con sesión.",
                pasos="Desde la página, enviar una consulta con 6 alias y otra con más tokens/profundidad que lo permitido.",
                esperado="Respuesta con errors y sin data útil.",
                verificacion="Respuesta registrada.",
                restauracion="No modifica datos."),
    "P17": dict(flujo="F13", ca=["CA17"], cr=None, tipo="rechazo", vistas="-", titulo="Clave de servicio falsa y webhook sin firma válida",
                pre="Sistema operativo.",
                pasos="Desde dentro de la red, POST a orders:/internal/orders con clave falsa; POST al webhook con firma falsa.",
                esperado="401 en ambos; «RECHAZADA» en el log de orders.",
                verificacion="Respuestas; log de orders.",
                restauracion="No modifica datos."),
}

VISTAS = {"E": {"nombre": "escritorio", "viewport": {"width": 1366, "height": 768}, "emulacion": None},
          "M": {"nombre": "movil", "viewport": {"width": 412, "height": 915}, "emulacion": "Pixel 7"}}

OBJETIVOS_TIEMPO = ("No se fijan objetivos de rendimiento para la Unidad 3: las pruebas validan comportamiento. "
                    "Los tiempos de respuesta se registran solo como dato observado y no se concluye sobre rendimiento. "
                    "La medición de carga vigente es la de la Unidad 2 (docs/evidencia/carga.md).")
