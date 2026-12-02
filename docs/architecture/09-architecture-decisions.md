---
title: Architecture Decisions
arc42-section: "09"
description: Índice de las decisiones de arquitectura de IA-metrics y las vistas a las que afectan.
---

# Decisiones de arquitectura

Los motivos, alternativas y consecuencias están en cada ADR ([índice](../adr/README.md)).

| Decisión | ADR | Vistas afectadas |
| --- | --- | --- |
| Una sola pila Docker Compose con perfiles por herramienta | [0001](../adr/0001-pila-unica-docker-compose-con-perfiles.md) | [04](04-solution-strategy.md), [05](05-building-block-view.md), [07](07-deployment-view.md) |
| Registro por petición en cada colector y API JSON `/data` para Grafana; series por día retiradas | [0002](../adr/0002-registro-por-peticion-y-api-de-datos.md) | [04](04-solution-strategy.md), [05](05-building-block-view.md), [06](06-runtime-view.md), [08](08-crosscutting-concepts.md) |
| Estrategia de pruebas automáticas | [0004](../adr/0004-estrategia-de-pruebas.md) | [10](10-quality-requirements.md) |
| Coste de OpenCode a precio de API cuando OpenCode guarda 0 | [0005](../adr/0005-coste-de-opencode-a-precio-de-api.md) | [05](05-building-block-view.md), [06](06-runtime-view.md), [08](08-crosscutting-concepts.md) |
| models.dev como respaldo de los precios de Claude Code | [0006](../adr/0006-precios-de-claude-code-desde-models-dev.md) | [02](02-constraints.md), [03](03-context-and-scope.md), [05](05-building-block-view.md), [08](08-crosscutting-concepts.md) |
| Tareas de la app de Claude con un colector propio (retirada: sin acceso de administrador para activar la telemetría) | [0007](../adr/0007-telemetria-de-la-app-de-claude.md) | — |
| Instalador único en Python, multiplataforma (sustituye a install.ps1) | [0008](../adr/0008-instalador-unico-en-python-multiplataforma.md) | [01](01-introduction-and-goals.md), [02](02-constraints.md), [05](05-building-block-view.md), [06](06-runtime-view.md), [07](07-deployment-view.md), [10](10-quality-requirements.md) |
| Sin Python en el equipo, el instalador corre en un contenedor (modo delegado) | [0009](../adr/0009-instalador-sin-python-en-el-equipo.md) | [01](01-introduction-and-goals.md), [02](02-constraints.md), [05](05-building-block-view.md), [07](07-deployment-view.md), [10](10-quality-requirements.md) |
| Eficacia por modelo a partir del resultado de cada turno (columnas de `prompts`) | [0011](../adr/0011-eficacia-por-modelo.md) | [05](05-building-block-view.md) |

Decisiones tomadas sin ADR propio, registradas en `CLAUDE.md` y en la auditoría de seguridad del
20-11-2026: no publicar Prometheus ni Loki, healthchecks con `/health`, y no persistir el índice de Claude
Code por privacidad.
