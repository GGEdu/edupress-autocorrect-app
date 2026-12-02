---
name: stack-github-actions-api-openai
description: La app corre en GitHub Actions del repo privado de cada docente, con formularios de issue y una petición a cualquier API compatible con OpenAI; skills y agentes se suben por formulario con commit y push
type: decision
updated: 2026-12-02
---

Decidido el 2026-12-02. Requisitos: gratis, que cada docente clone el repo y ponga sus variables, y que suba sus propias skills y agentes.

- Hosting: GitHub Actions. `.github/workflows/corregir.yml` corrige los issues del formulario `correccion.yml`. `.github/workflows/guardar.yml` (`contents: write`) guarda en `skills/` o `agentes/` lo que llega por `skill.yml` o `agente.yml`, hace commit y push y cierra el issue. Cada workflow distingue su formulario por la primera etiqueta del cuerpo (`startsWith`). `author_association` no basta para `guardar.yml`: un miembro de la organización con solo lectura figura como `MEMBER`. Por eso el primer paso exige permiso `write` o `admin` con `gh api repos/<repo>/collaborators/<autor>/permission`.
- Motor: `corrector/corregir.py` + `corrector/ia.py`, solo librería estándar. Hace una petición a `IA_URL/chat/completions` con el agente y las skills en el prompt de sistema y sin herramientas. Por defecto usa NVIDIA (`integrate.api.nvidia.com/v1`, ~40 peticiones/min gratis según el foro) con `mistralai/mistral-large-4-1t-a52b`, sin probar con clave real.
- Entregas como ficheros: el docente las sube por la web a `practicas/<p>/entregas/` y `.github/workflows/corregir-entregas.yml` corrige lo que entra en cada push (`corrector/corregir_entregas.py`, `entregas.py` y `ficheros.py`). Se descartó adjuntarlas al formulario porque, según la comunidad (no verificado), `GITHUB_TOKEN` recibe 404 al descargar adjuntos de issues de repos privados.
- Organización: un agente genérico (`agentes/corrector.md`) y skills por tipo de práctica, no por asignatura. La rúbrica va en cada corrección.
- Descartados:
  - Laravel + Codex en Render: el plan gratuito no tiene worker ni disco.
  - Hugging Face Spaces: Docker y Gradio son de pago desde julio de 2026.
  - El CLI de Claude Code como motor: pide clave o suscripción de pago y el usuario quiere proveedores gratuitos. Si vuelve, `tools` en el agente rompe `--json-schema`, y con `dontAsk` Read es libre dentro del repo (`.git/` incluido).
  - El CLI de opencode con Zen: ver [[opencode-zen-gratis-limites]].
  - GitHub Models: retirado el 2026-07-30.
- Riesgo aceptado por el usuario: las capas gratuitas pueden entrenar con las entregas. Se mitiga con seudónimo y sin datos personales, y queda avisado en el README y en el formulario.

Fuentes y tablas en `docs/investigacion-stack-2026-12-02.md`.
