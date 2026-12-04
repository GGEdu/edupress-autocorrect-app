---
layout: doc
title: "4. Otro proveedor y ajustes (opcional)"
description: Paso opcional de la instalación - usar Gemini, Groq, OpenAI u otro proveedor en lugar de NVIDIA.
sidebar: true
outline: [2, 3]
aside: true
---

# 4. Otro proveedor y ajustes (opcional)

**Solo si** no quieres usar NVIDIA. Sirve cualquier proveedor compatible con la API de OpenAI.

## Paso a paso

1. Saca una clave del proveedor (enlace de la columna **Clave**) y pégala en el secreto `IA_CLAVE` en lugar de la de NVIDIA: *Settings → Secrets and variables → Actions*, editar `IA_CLAVE`.
2. En la misma página, pestaña **Variables**, crea dos variables con los valores de la tabla:
   - `IA_URL`: la dirección de la API.
   - `IA_MODELO`: el modelo, con el nombre exacto que da el proveedor en su web.
3. Repite la [corrección de prueba](./3-prueba).

| Proveedor | `IA_URL` | `IA_MODELO` (ejemplo) | Gratis | Clave |
|---|---|---|---|---|
| NVIDIA (por defecto) | `https://integrate.api.nvidia.com/v1` | `z-ai/glm-5.3-flash` | ~40 peticiones/min | [Crear](https://build.nvidia.com/settings/api-keys) |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash-lite` | Con límites por modelo | [Crear](https://aistudio.google.com/apikey) |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<ID>/ai/v1` | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 10.000 *neurons*/día | [Crear](https://dash.cloudflare.com/profile/api-tokens) |
| Groq | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` | Con límites | [Crear](https://console.groq.com/keys) |
| OpenRouter | `https://openrouter.ai/api/v1` | modelos terminados en `:free` | 50 peticiones/día | [Crear](https://openrouter.ai/keys) |
| Anthropic | `https://api.anthropic.com/v1` | `claude-haiku-5-5` | No | [Crear](https://platform.claude.com/settings/keys) |
| OpenAI | `https://api.openai.com/v1` | `gpt-5-mini` | No | [Crear](https://platform.openai.com/api-keys) |

### Ejemplo: Cloudflare Workers AI

| Dónde | Nombre | Valor |
|---|---|---|
| Secreto | `IA_CLAVE` | Token de Cloudflare (`cfut_…` o `cfat_…`) con el permiso *Workers AI* |
| Variable | `IA_URL` | `https://api.cloudflare.com/client/v4/accounts/<ID>/ai/v1` |
| Variable | `IA_MODELO` | `@cf/openai/gpt-oss-120b` (más fiable) o `@cf/meta/llama-3.3-70b-instruct-fp8-fast` (gasta menos) |

### Ejemplo: Claude (Anthropic)

| Dónde | Nombre | Valor |
|---|---|---|
| Secreto | `IA_CLAVE` | Clave de Anthropic (`sk-ant-…`) |
| Variable | `IA_URL` | `https://api.anthropic.com/v1` |
| Variable | `IA_MODELO` | `claude-haiku-5-5` |

El pie de cada corrección indica el modelo y los tokens gastados. Si el proveedor lo anuncia (OpenAI, Groq o Anthropic, por ejemplo), añade lo que queda de su límite de uso: es el límite por minuto o por día, que se renueva solo, no el saldo de la cuenta. Cloudflare y NVIDIA no lo anuncian; el consumo está en su panel.

Con **Anthropic (Claude)** la clave empieza por `sk-ant-`. El corrector lo detecta por la `IA_URL` y no envía `temperature` ni el modo JSON, que Claude rechaza. Con **Cloudflare** el token empieza por `cfut_` (o por `cfat_` si es un token de la cuenta; los antiguos no llevan prefijo) y necesita el permiso *Workers AI*. El corrector le pide hasta 4096 tokens de salida, porque por defecto Workers AI corta en 256 y el JSON llegaría roto. Sustituye `<ID>` por tu *Account ID*.

Con cualquier otro proveedor, si el modelo no admite `temperature` o el modo JSON (le pasa, por ejemplo, a `gpt-5-mini` de OpenAI), el corrector repite la petición sin ellos. No hay que configurar nada.

## Ajustes

Todo funciona sin crear ninguna variable. Para cambiar algo, crea la variable en *Settings → Secrets and variables → Actions*, pestaña **Variables**:

| Variable | Por defecto | Para qué |
|---|---|---|
| `IA_URL` | `https://integrate.api.nvidia.com/v1` | La dirección de la API del proveedor (tabla de arriba) |
| `IA_MODELO` | `z-ai/glm-5.3-flash` | El modelo, con el nombre exacto que da el proveedor |
| `IA_PARALELO` | `4` | Entregas que se corrigen a la vez. Súbela si el proveedor aguanta más; bájala si responde con HTTP 429 |
| `IA_AGENTES_MAX` | `5` | Agentes que puede tener una práctica ([consenso](../uso/2-agente#varios-agentes-el-consenso)) |

Con varios agentes, cada entrega los lanza a todos a la vez: con 4 entregas y 3 agentes van 12 peticiones a la vez.
