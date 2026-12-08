# Reporte de carga sobre el sistema REAL (Módulo 9, reentrega)

**Tipo de dato: MEDICIÓN** · 2026-12-08T17:44:07-03:00 · mismos objetivos declarados antes de medir que en la entrega anterior.

## Entorno y método

- Máquina: Linux-6.8.0-1070-azure-x86_64-with-glibc2.39, 2 vCPU, 7.8 GiB RAM; Docker 29.9.2-2.
- Sistema: **docker compose** con un contenedor por servicio, **MongoDB 7 real** (volumen en disco), **Vault real** (secretos por servicio), RabbitMQ real y entrada por el **borde HTTPS** (Caddy, TLS) → gateway → servicios por la red privada de Docker.
- Generador de carga en la misma máquina, conectado por HTTPS: 25 clientes concurrentes con sesión propia; 12 s por fase.
- Ajustes solo para medir: límites de solicitudes del gateway desactivados y vigencia de pedidos de 1 hora. Todo lo demás, como en el despliegue.
- Reproducir: `python scripts/carga.py --docker --segundos 12 --concurrencia 25` (con el sistema levantado; scripts/validar_real.sh lo hace).

## Resultados vs objetivos

| Operación | n | req/s | p50 ms | p95 ms | p99 ms | errores | objetivo p95 | veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| GET /products (anónimo) | 822 | 67.9 | 302 | 855 | 1161 | 0 | 300 | NO cumple |
| POST /graphql pedidos+productos | 284 | 23.0 | 1080 | 1732 | 1787 | 0 | 500 | NO cumple |
| POST /orders | 84 | 6.1 | 930 | 1361 | 1401 | 0 | 800 | NO cumple |
| POST /orders/{id}/pay | 84 | 6.1 | 896 | 1464 | 1498 | 0 | 800 | NO cumple |
| POST sandbox-decision (webhook→payments→orders→inventory) | 84 | 6.1 | 2081 | 2595 | 2671 | 0 | 1500 | NO cumple |
| POST /graphql panelOperacion (agregación, ver volumen) | 30 | — | 32 | 50 | 61 | 0 | 1000 | cumple |

Pedidos totales en la base al medir el panel: **5030** (MongoDB real; la proyección anual de ~73 000 sigue siendo una extrapolación NO medida).

## CPU y memoria por contenedor (docker stats)

| Contenedor | CPU media % | CPU máx % | Memoria máx MiB |
|---|---:|---:|---:|
| auth | 20 | 130 | 105 |
| clients | 4 | 40 | 61 |
| frontend | 0 | 0 | 26 |
| gateway | 31 | 58 | 60 |
| graphql | 7 | 46 | 76 |
| inventory | 24 | 60 | 64 |
| mongo | 19 | 51 | 274 |
| orders | 22 | 48 | 75 |
| payments | 5 | 57 | 93 |
| rabbitmq | 10 | 91 | 168 |
| tls | 2 | 6 | 56 |
| vault | 4 | 24 | 251 |
| **suma** | 149 | 196 | — |

(100 % = un núcleo completo; incluye MongoDB, Vault, RabbitMQ y el proxy TLS; el generador de carga no está incluido.)

## Limitaciones

- Generador y sistema comparten la misma máquina (un Codespace): las latencias incluyen esa competencia por CPU.
- Una sola ejecución; no hay intervalos de confianza.
- Vault en modo desarrollo y una sola réplica de cada servicio: mide este despliegue, no uno de producción con réplicas.
