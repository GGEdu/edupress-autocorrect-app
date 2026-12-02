---
layout: doc
title: "4. Otro proveedor (opcional)"
description: Paso opcional de la instalación - usar Gemini, Groq, OpenAI u otro proveedor en lugar de NVIDIA.
sidebar: true
outline: [2, 3]
aside: true
---

# 4. Otro proveedor (opcional)

**Solo si** no quieres usar NVIDIA. Sirve cualquier proveedor compatible con la API de OpenAI.

## Paso a paso

1. Saca una clave del proveedor y pégala en el secreto `IA_CLAVE` en lugar de la de NVIDIA (*Settings → Secrets and variables → Actions*, editar `IA_CLAVE`).
2. En la misma página, pestaña **Variables**, crea dos variables con los valores de la tabla:
   - `IA_URL`: la dirección de la API.
   - `IA_MODELO`: el modelo.
3. Repite la [corrección de prueba](./3-prueba).

| Proveedor | `IA_URL` | `IA_MODELO` (ejemplo) | Gratis |
|---|---|---|---|
| NVIDIA (por defecto) | `https://integrate.api.nvidia.com/v1` | `mistralai/mistral-large-4-1t-a52b` | ~40 peticiones/min |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash-lite` | Con límites por modelo |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<ID>/ai/v1` | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 10.000 *neurons*/día |
| Groq | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` | Con límites |
| OpenRouter | `https://openrouter.ai/api/v1` | modelos terminados en `:free` | 50 peticiones/día |
| Anthropic | `https://api.anthropic.com/v1` | `claude-haiku-5-5` | No |
| OpenAI | `https://api.openai.com/v1` | `gpt-5-mini` | No |

Los catálogos cambian a menudo: comprueba el nombre exacto del modelo en la web del proveedor.

## Velocidad

Por defecto se corrigen 4 entregas a la vez. Para cambiarlo, crea la variable `IA_PARALELO`: súbela si el proveedor aguanta más, bájala si responde con HTTP 429.

::: warning Capas gratuitas y datos del alumnado
Las capas gratuitas pueden usar lo que envías para entrenar o revisarlo con personas; Google, por ejemplo, pide no enviar datos personales a la de Gemini. Usa seudónimos y quita los datos personales de las entregas. Para trabajos de menores, valora un proveedor de pago con condiciones comerciales.
:::
