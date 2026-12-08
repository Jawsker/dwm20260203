# Reporte de carga sobre el sistema REAL (Módulo 9, reentrega)

**Tipo de dato: MEDICIÓN** · 2026-12-08T20:00:19-03:00 · mismos objetivos declarados antes de medir que en la entrega anterior.

## Entorno y método

- Máquina: Linux-6.8.0-1070-azure-x86_64-with-glibc2.39, 2 vCPU, 7.8 GiB RAM; Docker 29.9.2-2.
- Sistema: **docker compose** con un contenedor por servicio, **MongoDB 7 real** (volumen en disco), **Vault real** (secretos por servicio), RabbitMQ real y entrada por el **borde HTTPS** (Caddy, TLS) → gateway → servicios por la red privada de Docker.
- Generador de carga en la misma máquina, conectado por HTTPS: 25 clientes concurrentes con sesión propia; 12 s por fase.
- Ajustes solo para medir: límites de solicitudes del gateway desactivados y vigencia de pedidos de 1 hora. Todo lo demás, como en el despliegue.
- Reproducir: `python scripts/carga.py --docker --segundos 12 --concurrencia 25` (con el sistema levantado; scripts/validar_real.sh lo hace).

## Resultados vs objetivos

| Operación | n | req/s | p50 ms | p95 ms | p99 ms | errores | objetivo p95 | veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| GET /products (anónimo) | 644 | 52.0 | 436 | 785 | 998 | 0 | 300 | NO cumple |
| POST /graphql pedidos+productos | 206 | 16.5 | 1372 | 3231 | 3589 | 0 | 500 | NO cumple |
| POST /orders | 75 | 5.6 | 1025 | 1398 | 1808 | 0 | 800 | NO cumple |
| POST /orders/{id}/pay | 75 | 5.6 | 787 | 1683 | 1812 | 0 | 800 | NO cumple |
| POST sandbox-decision (webhook→payments→orders→inventory) | 75 | 5.6 | 2444 | 4248 | 4722 | 0 | 1500 | NO cumple |
| POST /graphql panelOperacion (agregación, ver volumen) | 30 | — | 37 | 77 | 80 | 0 | 1000 | cumple |

Pedidos totales en la base al medir el panel: **5030** (MongoDB real; la proyección anual de ~73 000 sigue siendo una extrapolación NO medida).

## CPU y memoria por contenedor (docker stats)

| Contenedor | CPU media % | CPU máx % | Memoria máx MiB |
|---|---:|---:|---:|
| auth | 18 | 120 | 111 |
| clients | 4 | 35 | 60 |
| frontend | 0 | 0 | 16 |
| gateway | 29 | 62 | 61 |
| graphql | 6 | 64 | 72 |
| inventory | 22 | 46 | 65 |
| mongo | 18 | 55 | 286 |
| orders | 21 | 42 | 81 |
| payments | 6 | 54 | 90 |
| rabbitmq | 10 | 40 | 175 |
| tls | 2 | 8 | 29 |
| vault | 4 | 22 | 292 |
| **suma** | 141 | 182 | — |

(100 % = un núcleo completo; incluye MongoDB, Vault, RabbitMQ y el proxy TLS; el generador de carga no está incluido.)

## Limitaciones

- Generador y sistema comparten la misma máquina (un Codespace): las latencias incluyen esa competencia por CPU.
- Una sola ejecución; no hay intervalos de confianza.
- Vault en modo desarrollo y una sola réplica de cada servicio: mide este despliegue, no uno de producción con réplicas.
