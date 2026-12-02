---
layout: doc
title: Proveedores de IA
description: NVIDIA por defecto y cómo usar cualquier otra API compatible con OpenAI con las variables IA_URL e IA_MODELO.
sidebar: true
outline: [2, 3]
aside: true
---

# Proveedores de IA

La app habla con cualquier API compatible con OpenAI: hace un `POST` a `<IA_URL>/chat/completions` con la clave como `Bearer`. Por defecto usa NVIDIA con el modelo `mistralai/mistral-large-4-1t-a52b`.

## Configuración

Todo está en *Settings → Secrets and variables → Actions* del repo.

| Nombre | Tipo | Para qué | Si no existe |
|---|---|---|---|
| `IA_CLAVE` | Secreto | La clave del proveedor | La corrección falla y el comentario enlaza a la página donde se crea |
| `IA_URL` | Variable | URL base de la API | `https://integrate.api.nvidia.com/v1` |
| `IA_MODELO` | Variable | Modelo del proveedor | `mistralai/mistral-large-4-1t-a52b` |
| `IA_PARALELO` | Variable | Entregas que se corrigen a la vez en una práctica | 4 |

Una variable vacía cuenta como no definida. Para cambiar de proveedor, crea `IA_URL` e `IA_MODELO` en la pestaña *Variables* y cambia el secreto `IA_CLAVE` por la clave del nuevo proveedor.

## Proveedores compatibles

| Proveedor | `IA_URL` | `IA_MODELO` (ejemplo) | Gratis | Clave |
|---|---|---|---|---|
| NVIDIA (por defecto) | `https://integrate.api.nvidia.com/v1` | `mistralai/mistral-large-4-1t-a52b`, `z-ai/glm-5.3-flash` | ~40 peticiones/min | [build.nvidia.com](https://build.nvidia.com/) |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash-lite` | Con límites por modelo | [AI Studio](https://aistudio.google.com/) |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<ID>/ai/v1` | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 10.000 *neurons*/día | [Cloudflare](https://dash.cloudflare.com/) |
| Groq | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` | Con límites | [console.groq.com](https://console.groq.com/) |
| OpenRouter | `https://openrouter.ai/api/v1` | modelos terminados en `:free` | 50 peticiones/día | [openrouter.ai](https://openrouter.ai/) |
| Anthropic (de pago) | `https://api.anthropic.com/v1` | `claude-haiku-5-5` | No | [platform.claude.com](https://platform.claude.com/) |
| OpenAI (de pago) | `https://api.openai.com/v1` | `gpt-5-mini` | No | [platform.openai.com](https://platform.openai.com/) |

Los catálogos cambian a menudo: comprueba el nombre exacto del modelo en la lista del proveedor.

## Cuántas peticiones gasta

Cada entrega es una petición. Hay una segunda solo si la primera respuesta no sirve (no trae un JSON válido, le faltan los criterios o el comentario, o un número no lo es): se repite la conversación diciéndole al modelo qué falló.

Los errores pasajeros se reintentan solos, hasta tres intentos: límite de peticiones (HTTP 429), errores del servidor (500, 502, 503 y 504), cortes de red y respuestas que no son JSON. La espera sale de la cabecera `Retry-After` del proveedor, con un máximo de 60 segundos, o crece con cada intento. Cada petición tiene un límite de 120 segundos.

Algunos proveedores no admiten el modo JSON (`response_format`). Si lo rechazan con un error 400 o 422, la petición se repite sin él, y eso no cuenta como intento.

## Mensajes de error

| Error | Qué significa |
|---|---|
| HTTP 401 o 403 | El proveedor rechaza la clave. Revisa `IA_CLAVE` |
| HTTP 404 | No encuentra el modelo o la ruta. Revisa `IA_URL` e `IA_MODELO` |
| HTTP 429 | Se agotó la cuota gratuita o hay demasiadas peticiones seguidas. Prueba más tarde, cambia de modelo o baja `IA_PARALELO` |

Antes de elegir proveedor, lee [Datos del alumnado](./datos-alumnado): las capas gratuitas tienen condiciones distintas.
