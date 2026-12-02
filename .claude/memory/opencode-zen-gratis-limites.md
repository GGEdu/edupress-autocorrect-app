---
name: opencode-zen-gratis-limites
description: Los modelos gratuitos de OpenCode Zen solo responden desde el CLI de opencode, con un tope diario sin publicar que se agota en pocas peticiones; no sirven de motor para corregir
type: reference
updated: 2026-12-02
---

Probado el 2026-12-02 con opencode v2.3.0.

- Por la API directa (`https://opencode.ai/zen/v1/chat/completions`), un modelo `-free` devuelve 429 `FreeUsageLimitError: Free models work in OpenCode`, con clave o sin ella.
- Desde `opencode run` sí responden, incluso con HOME vacío y sin clave. Coste 0.
- El tope diario no está publicado (FAQ de OpenCode Go). Aquí se agotó (`provider.free-limit`) tras unas 8 peticiones, a mitad de una corrección.
- Un agente con herramientas gasta 6–8 peticiones por corrección (skill + una lectura por fichero + respuesta). Una llamada directa a una API gasta 1.
- opencode v2 descubre `.opencode/agents/*.md` y `.opencode/skills/<id>/SKILL.md`. Por defecto el agente tiene permiso `"*" "*" allow`. Se limita con `permissions` (lista de `{action, resource, effect}`, ver `https://opencode.ai/config.json`) en `opencode.json` del proyecto.
