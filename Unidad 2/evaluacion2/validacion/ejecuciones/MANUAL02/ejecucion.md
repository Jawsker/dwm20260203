# MANUAL02 · Revalidación en dispositivo real (INC-05, INC-06) y paso pendiente M05

- Fecha y hora: 2026-12-08, 19:45–19:47 (America/Santiago)
- Dispositivo: Samsung Galaxy A15 (Android), Chrome — el mismo de MANUAL01 · vertical
- Sistema: mismo despliegue, ahora por el borde HTTPS (puerto 8443, Caddy) · código del commit 80aabca (correcciones de INC-05 e INC-06)
- Ejecutor: Matías Palma

| ID | Resultado | Observado | Evidencias |
|---|---|---|---|
| M06 | aprobada | Teléfono «+56 9 1111 2222asdasd» rechazado con: «El teléfono debe tener entre 8 y 15 dígitos (puede empezar con + y llevar espacios), por ejemplo +56 9 1234 5678.» | M06-E01 |
| M08 | aprobada | Panel en vertical: cada pedido es una tarjeta con etiquetas y el botón a todo el ancho; «Iniciar preparación» en LR-A2CD9108 → «En preparación» y el siguiente botón pasa a «Marcar listo». | M08-E01, M08-E02 |
| M05 | aprobada | Mis pedidos (Ana): LR-A2CD9108 aparece «En preparación» con total $6.380, el mismo que se pagó en MANUAL01-M04 y que el personal avanzó en M08 (corroboración entre actores). | M05-E01 |

Resultado: 3 de 3 aprobadas. Consolidado del protocolo manual (MANUAL01 + MANUAL02, última ejecución de cada paso): 8 de 8 aprobadas.
Pendiente: repetir la suite automática de navegador (RUN03) como regresión de admin.js y pedidos.js.
