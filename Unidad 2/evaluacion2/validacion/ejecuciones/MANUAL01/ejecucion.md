# MANUAL01 · Protocolo responsivo en dispositivo real

- Fecha y hora: 2026-12-08, 19:28–19:37 (America/Santiago)
- Dispositivo: teléfono Android, Chrome (modelo por completar) · vertical 1080×2340 px
- Sistema: Docker Compose en Codespace glorious-guide-wvv559ppv4pc9v7x, puerto 8080 · frontend y backend del commit 60193fc (sin cambios de código hasta esta ejecución)
- Ejecutor: Matías Palma

| ID | Resultado | Observado | Evidencias |
|---|---|---|---|
| M01 | aprobada | Catálogo en una columna, menú contraído (☰), sin desplazamiento horizontal. | M01-E01 |
| M02 | aprobada | Filtro «Panes» marcado y contador «4 productos»; «Ver pedido (2)» al agregar. La fila de filtros se desplaza horizontalmente (diseño intencional). | M02-E01, M02-E02 |
| M03 | aprobada | Modal de acceso usable en vertical (campos y botón visibles). No se capturó con el teclado abierto. | M03-E01 |
| M04 | aprobada | Pedido LR-A2CD9108: «Pendiente de pago» → «Pagado» con total $6.380 = 2 × $3.190 del carrito. | M04-E01..E03 |
| M05 | no ejecutada | Solo se capturó un pedido «Rechazado» (de RUN02-P05); falta la captura del pedido pagado en Mis pedidos. | — |
| M06 | **fallida** | Teléfono «Abdjdj» rechazado (base sin cambio), pero el mensaje es técnico y genérico: «La solicitud no cumple el contrato.» No indica qué campo corregir. → INC-06 | M06-E01 |
| M07 | aprobada | En horizontal el catálogo pasa a 2 columnas y el perfil se reacomoda sin cortar contenido. | M07-E01, M07-E02 |
| M08 | **fallida** | Panel en vertical: la tabla de pedidos es más ancha que la pantalla; «Total» y el botón «Iniciar preparación» quedan fuera de vista y solo se alcanzan desplazando la tabla. En horizontal se ven. → INC-05 | M08-E01..E03 |

Resultado: 5 aprobadas, 2 fallidas, 1 no ejecutada (de 8). Revalidación después de corregir: MANUAL02.
