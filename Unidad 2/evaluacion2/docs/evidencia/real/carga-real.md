# Reporte de carga sobre el sistema REAL (Módulo 9, reentrega)

**Tipo de dato: MEDICIÓN** · 2026-12-08T18:14:01-03:00 · mismos objetivos declarados antes de medir que en la entrega anterior.

## Entorno y método

- Máquina: Linux-6.8.0-1070-azure-x86_64-with-glibc2.39, 2 vCPU, 7.8 GiB RAM; Docker 29.9.2-2.
- Sistema: **docker compose** con un contenedor por servicio, **MongoDB 7 real** (volumen en disco), **Vault real** (secretos por servicio), RabbitMQ real y entrada por el **borde HTTPS** (Caddy, TLS) → gateway → servicios por la red privada de Docker.
- Generador de carga en la misma máquina, conectado por HTTPS: 25 clientes concurrentes con sesión propia; 12 s por fase.
- Ajustes solo para medir: límites de solicitudes del gateway desactivados y vigencia de pedidos de 1 hora. Todo lo demás, como en el despliegue.
- Reproducir: `python scripts/carga.py --docker --segundos 12 --concurrencia 25` (con el sistema levantado; scripts/validar_real.sh lo hace).

## Resultados vs objetivos

| Operación | n | req/s | p50 ms | p95 ms | p99 ms | errores | objetivo p95 | veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| GET /products (anónimo) | 742 | 60.7 | 367 | 774 | 1521 | 0 | 300 | NO cumple |
| POST /graphql pedidos+productos | 257 | 20.4 | 1110 | 2372 | 2488 | 0 | 500 | NO cumple |
| POST /orders | 82 | 5.8 | 1070 | 1590 | 1607 | 0 | 800 | NO cumple |
| POST /orders/{id}/pay | 82 | 5.8 | 911 | 1376 | 1533 | 0 | 800 | NO cumple |
| POST sandbox-decision (webhook→payments→orders→inventory) | 82 | 5.8 | 2142 | 3065 | 3217 | 0 | 1500 | NO cumple |
| POST /graphql panelOperacion (agregación, ver volumen) | 30 | — | 53 | 112 | 113 | 0 | 1000 | cumple |

Pedidos totales en la base al medir el panel: **5030** (MongoDB real; la proyección anual de ~73 000 sigue siendo una extrapolación NO medida).

## CPU y memoria por contenedor (docker stats)

| Contenedor | CPU media % | CPU máx % | Memoria máx MiB |
|---|---:|---:|---:|
| auth | 20 | 161 | 111 |
| clients | 5 | 41 | 60 |
| frontend | 0 | 0 | 17 |
| gateway | 32 | 65 | 60 |
| graphql | 6 | 52 | 75 |
| inventory | 23 | 58 | 64 |
| mongo | 18 | 54 | 277 |
| orders | 23 | 55 | 77 |
| payments | 6 | 69 | 88 |
| rabbitmq | 10 | 37 | 165 |
| tls | 2 | 7 | 26 |
| vault | 4 | 21 | 309 |
| **suma** | 148 | 187 | — |

(100 % = un núcleo completo; incluye MongoDB, Vault, RabbitMQ y el proxy TLS; el generador de carga no está incluido.)

## Limitaciones

- Generador y sistema comparten la misma máquina (un Codespace): las latencias incluyen esa competencia por CPU.
- Una sola ejecución; no hay intervalos de confianza.
- Vault en modo desarrollo y una sola réplica de cada servicio: mide este despliegue, no uno de producción con réplicas.
