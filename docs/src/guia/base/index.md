---
layout: doc
title: Piezas y estándares
description: En qué se basa la app - GitHub Issue Forms, GitHub Actions, el formato Agent Skills y las APIs compatibles con OpenAI.
sidebar: true
outline: [2, 3]
aside: true
---

# Piezas y estándares

La app junta cuatro piezas de terceros con los scripts de Python de `corrector/`. Ninguna necesita instalar nada en el equipo del docente.

## GitHub Issue Forms

Los formularios son plantillas de issue en YAML (`.github/ISSUE_TEMPLATE/*.yml`) con campos de tipo `input`, `textarea`, `dropdown` y `markdown`. GitHub los muestra como un formulario web y guarda las respuestas en el cuerpo del issue, cada una bajo `### <etiqueta>`.

La app usa además:

- **Desplegables múltiples y con opción por defecto** (`multiple: true`, `default: 0`) para las skills y el agente.
- **Formularios rellenos desde la URL:** `issues/new?template=correccion.yml&<id del campo>=<valor>`. Así funciona el enlace al ejemplo del issue «Empieza aquí».

Documentación: [sintaxis de los formularios](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema) · [crear un issue desde una URL](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue).

## GitHub Actions

Los workflows hacen de servidor. La app usa:

- **Eventos:** `issues` (`opened`) para los formularios, `push` con filtro de rutas para las entregas y los desplegables, y `workflow_dispatch` para lanzar a mano.
- **`GITHUB_TOKEN` con permisos mínimos por workflow:** `contents: read` donde solo se lee, `contents: write` donde se guarda e `issues: write` para comentar.
- **Secretos y variables** del repo: `IA_CLAVE` como secreto; `IA_URL`, `IA_MODELO` e `IA_PARALELO` como variables.
- **Artefactos** para `resultado.json` y `notas.csv`.
- **La CLI `gh`**, que viene en los runners, para reacciones, comentarios e issues.

En un repo privado, el cómputo de Actions está incluido en GitHub Free: unos 2.000 minutos al mes. Cada trabajo puede durar hasta 6 horas; los de la app tienen límites de 5 a 45 minutos.

Documentación: [facturación de Actions](https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions) · [límites de Actions](https://docs.github.com/en/actions/reference/limits).

## Agent Skills (`SKILL.md`)

Una skill es una carpeta con un `SKILL.md`: un frontmatter YAML con `name` y `description`, y las instrucciones en Markdown. Puede llevar más ficheros de referencia. Es el formato estándar de [Agent Skills](https://agentskills.io/), el que cargan Claude Code, Codex u opencode, así que las skills de este repo sirven también allí.

Los agentes (`agentes/<nombre>.md`) siguen la misma idea: frontmatter con `name`, `description` y `skills`, e instrucciones en Markdown.

La app no usa ninguno de esos programas. `corrector/catalogo.py` lee el frontmatter con un intérprete propio de YAML sencillo y copia las instrucciones en el prompt. Ver [El prompt](../funcionamiento/prompt).

## API compatible con OpenAI

El formato `POST /v1/chat/completions` de OpenAI lo ofrecen muchos proveedores: NVIDIA, Google Gemini, Cloudflare Workers AI, Groq, OpenRouter y la propia Anthropic, además de OpenAI. La app solo usa lo común a todos:

- `model`, `messages` (sistema y usuario) y `temperature`;
- `response_format: {"type": "json_object"}` si el proveedor lo admite;
- la respuesta en `choices[0].message.content` y el gasto en `usage`.

Por defecto, NVIDIA (`https://integrate.api.nvidia.com/v1`). Los demás, en [Proveedores de IA](../empezar/proveedores).

## Python sin dependencias

`corrector/` usa solo la librería estándar de Python: `urllib` para la API, `zipfile` para ZIP, Word y OpenDocument, `csv`, `json` y `concurrent.futures`. La única herramienta externa es `pdftotext` (paquete `poppler-utils`), que el workflow instala si el runner no la trae. No hay `requirements.txt` ni paso de instalación.

## Esta documentación

[VitePress](https://vitepress.dev/) con la plantilla [EduPress](https://github.com/GGEdu/EduPress), publicada en GitHub Pages con un workflow. Los diagramas son [Mermaid](https://mermaid.js.org/).

## Formación asociada

El temario sobre prompts, skills, agentes y pipelines que acompaña a la app está en [GGEdu/edupress-autocorrect](https://github.com/GGEdu/edupress-autocorrect).
