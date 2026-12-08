# Bitácora de la Unidad 3

## Incrementos

| Fecha | Incremento | Commit | Ejecución |
|---|---|---|---|
| 2026-11-23 | Línea base: versión entregada en la U2 (ejecución en Codespaces) | 29cc037 | — |
| 2026-11-29 | Protocolo 1.0 (R, F, CA, P) y ejecutor de recorridos | 8b61576 | — |
| 2026-12-07 | Ejecución contra el sistema real: TLS (Caddy), suite en modo docker, persistencia, Vault y RabbitMQ reales | a3eadf7 | — |
| 2026-12-08 | Primera ejecución completa | a3eadf7 (+ evidencias) | RUN01: 24/26 variantes; suite 46/48 |
| 2026-12-08 | Corrección INC-01 (P10), criterio INC-02 (P05), entorno INC-03/04 | 60193fc | — |
| 2026-12-08 | Revalidación completa (regresión) | 60193fc (b446ebb con evidencias) | RUN02: 26/26; suite 48/48 |
| 2026-12-08 | Protocolo 1.1 registrado y expediente generado | b1f5fff | — |
| 2026-12-08 | Protocolo manual en Samsung Galaxy A15 | 60193fc (código) | MANUAL01: 5/8; INC-05 e INC-06 |
| 2026-12-08 | Corrección INC-05 (panel en tarjetas) e INC-06 (mensaje por campo) | 80aabca | MANUAL02: 3/3 (consolidado 8/8) |
| 2026-12-08 | Regresión completa sobre la versión final | 06294a2 (commit limpio) | RUN03: 26/26; suite 48/48 |

## Historial de cambios (git, carpeta evaluacion2)

| Commit | Fecha | Mensaje |
|---|---|---|
| 728b251 | 2026-12-08 | Informe U3: análisis y amenazas actualizados con el protocolo en teléfono real |
| f3a4272 | 2026-12-08 | Unidad 3: RUN03 (commit limpio 06294a2) como versión final; evolución RUN01→RUN02→RUN03 |
| bafb2d8 | 2026-12-08 | Resultados de la validación sobre el sistema real (2026-12-08) |
| 06294a2 | 2026-12-08 | Protocolo manual: dispositivo Samsung Galaxy A15 |
| caa8427 | 2026-12-08 | MANUAL02: revalidación en teléfono real de INC-05 e INC-06 (8/8 consolidado) |
| 83447b9 | 2026-12-08 | MANUAL01: versión registrada correctamente |
| 80aabca | 2026-12-08 | Móvil real (MANUAL01): panel como tarjetas en pantallas angostas (INC-05) y mensaje de perfil por campo (INC-06) |
| b1f5fff | 2026-12-08 | Unidad 3: expediente (informe, matriz de trazabilidad, indicadores, incidencias, índice de evidencias, bitácora); protocolo 1.1 |
| dacddcf | 2026-12-08 | Documentación: resultados de la validación sobre el sistema real (48/48, RUN02 26/26, carga real) |
| f75bf73 | 2026-12-08 | Resultados de la validación sobre el sistema real (2026-12-08) |
| b446ebb | 2026-12-08 | Resultados de la validación sobre el sistema real (2026-12-08) |
| 60193fc | 2026-12-08 | Pruebas reales: bloqueo 5 s, frontend same-origin, P05 cuenta pedidos activos; P10: sesión vencida abre el acceso |
| a3eadf7 | 2026-12-07 | Evaluación 2 (reentrega): pruebas contra el sistema real, TLS, persistencia y carga real |
| 8b61576 | 2026-11-29 | Unidad 3: protocolo y ejecutor de validación contra el sistema real |
| 29cc037 | 2026-11-23 | Codespaces: aceptar el Origin reescrito por el reenvío de puertos |
| fe2a4a3 | 2026-11-23 | Evaluación 2: ejecución con Docker en GitHub Codespaces |
| 99dc29e | 2026-11-22 | Retira el guion de presentación del repositorio |
| 19290ae | 2026-11-22 | Evaluación 2: registros legibles por paso y guion del video de demostración |
| de0acd5 | 2026-11-16 | dev_local: compatible con Windows (sin signal.pause) |
| 542a8ee | 2026-11-16 | Evaluación 2: estructura y puertos como el material del curso, STOMP, Bearer, paleta única y cita APA 7 |
| 01f067b | 2026-11-10 | Evaluación 2: completa requisitos del enunciado (contratos con ejemplos, UML de servicios, matrices ampliadas, demo) |
| 68f6e57 | 2026-11-09 | Evaluación 2: README con decisiones, ejecución y tabla de entregables |
| 34bd9ba | 2026-11-09 | Evaluaciones 1 y 2: front-end dinámico, backend seguro completo, informe y evidencias |

## Contribuciones

Matías Palma Santana — único integrante: todas las tareas, commits y ejecuciones (campo «ejecutor» de cada `ejecucion.json`). Asistencia de IA declarada: Claude (Anthropic).