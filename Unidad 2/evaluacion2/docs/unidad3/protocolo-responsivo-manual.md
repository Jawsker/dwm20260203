# Protocolo manual de interfaz responsiva (dispositivo real)

Complementa la emulación automática (vista M). Ejecutar en un teléfono real contra el sistema levantado (URL del Codespace, puerto 8443 o 8080 público). Registrar el resultado en la tabla y guardar capturas en `validacion/ejecuciones/MANUAL01/`.

Dispositivo y navegador: ____________ · Fecha y hora: ____________ · Commit: ____________ · Ejecutor: ____________

| ID | Pantalla | Paso | Esperado | Resultado (aprobada/fallida) | Captura |
|---|---|---|---|---|---|
| M01 | productos.php | Abrir el catálogo en vertical | Tarjetas en una columna, sin desplazamiento horizontal; menú colapsado |  |  |
| M02 | productos.php | Filtrar «Panes» y agregar 2 productos | Filtro y contador del carrito visibles y usables con el dedo |  |  |
| M03 | modal de acceso | Iniciar sesión como ana@ejemplo.cl | Teclado no tapa el botón; el modal se cierra y aparece el nombre |  |  |
| M04 | productos.php → pago.php | Confirmar y aprobar pago sandbox | «Pagado» visible; mismo total que el carrito |  |  |
| M05 | mis-pedidos.php | Abrir Mis pedidos | El pedido aparece «Pagado»; la tabla se adapta o desplaza sin romper el diseño |  |  |
| M06 | mis-pedidos.php (perfil) | Guardar teléfono «abc» | Mensaje de error legible junto al campo |  |  |
| M07 | todas | Girar a horizontal | El diseño se reacomoda sin cortar contenido |  |  |
| M08 | admin.php | Entrar como tienda@libreyrico.test y abrir el panel | Lista de pedidos legible; botón «Iniciar preparación» usable |  |  |

Si alguna fila falla, registrar una incidencia (INC-05…) con su captura y repetir tras corregir.