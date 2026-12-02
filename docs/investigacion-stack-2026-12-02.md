# Investigación: stack gratuito para la app (2026-12-02)

Estado: **decidida** el 2026-12-02 y **revisada** esa misma tarde. Nota: `.claude/memory/stack-github-actions-api-openai.md`.

> **Revisión (tarde):** el usuario quiere proveedores gratuitos y que cada docente suba sus skills y agentes. El motor pasa de Claude Code a una petición directa a cualquier API compatible con OpenAI: NVIDIA (~40 peticiones/min gratis, según el foro), Gemini, Cloudflare, Groq u OpenRouter. Las skills y los agentes se guardan con formularios de issue que hacen commit y push. Descartado el CLI de opencode con modelos Zen gratuitos: su tope diario se agotó a mitad de una corrección, y un agente con herramientas gasta 6–8 peticiones por corrección frente a 1. La conclusión 2 de abajo queda sustituida.

## Requisitos

- El docente rellena un formulario con el enunciado, la solución, la rúbrica y las entregas, más sus skills y uno o varios agentes. El pipeline corre en serie o en paralelo y devuelve el resultado de cada alumno.
- Cada docente clona el proyecto, pone sus variables y despliega su propia instancia **gratis**.
- Hay que decidir entre API con clave y CLI con suscripción.

## Conclusión

1. **Dónde corre:** en GitHub Actions del repo privado de cada docente, y el formulario es un formulario de issue. Es la única opción verificada que es gratis, no pide tarjeta y ejecuta un CLI durante varios minutos.
2. **Con qué IA:** con el CLI de Claude Code. El mismo código acepta `ANTHROPIC_API_KEY` o `CLAUDE_CODE_OAUTH_TOKEN` (suscripción, generado con `claude setup-token`), y el docente elige según el secreto que configure. Carga de forma nativa las skills de `.claude/skills/` y los agentes de `.claude/agents/`.
3. **No hay IA gratuita apta para entregas del alumnado.** Las capas gratuitas que quedan entrenan con los datos o los revisan personas. La opción limpia es la API de pago, del orden de 1–3 $/mes con el uso previsto.

## Hosting

| Opción | Gratis | Tarjeta | Ejecuta un CLI | Corrección de 5 min | Veredicto |
|---|---|---|---|---|---|
| GitHub Actions + formulario de issue | Repo privado: cómputo incluido en GitHub Free (unos 2.000 min/mes con 2 núcleos). Repo público: sin límite | No | Sí (`npm i -g` en el runner) | Sí (tope de 6 h por job) | **Elegida** |
| Render (servicio web gratis) | 512 MB, 0,1 CPU, se duerme a los 15 min | Solo para excesos | Justo con 512 MB | Timeout sin verificar | Alternativa si hace falta web propia, solo con API |
| Railway (gratis) | 1 $/mes de crédito, 0,5 GB | No | Justo | Sin verificar | Insuficiente |
| Hugging Face Spaces | Docker y Gradio exigen plan de pago desde jul. 2026 | — | Solo con PRO | — | Descartada |
| Cloudflare Workers | 10 ms de CPU por petición | No | No (sin `child_process`) | — | Descartada |
| Vercel Hobby | Funciones de 300 s como máximo | No | Sin verificar | Al límite | Descartada (uso no comercial) |
| Koyeb, Fly.io, Oracle | Sí | **Sí** | Sí | Sí | Descartadas por la tarjeta |
| Deno Deploy | Sí | Sin verificar | Probablemente no | — | Descartada (cierra en abril de 2027) |

## IA por API

| Proveedor | Gratis | Apto para datos del alumnado |
|---|---|---|
| Gemini API (gratuita) | Sí | **No.** Los datos se usan para mejorar productos y pueden revisarlos personas. Sus condiciones piden no enviar datos personales a la capa gratuita |
| GitHub Models | Retirado el 2026-07-30 | — |
| Groq | Sí, con límites sin verificar | Sin verificar. No guarda datos por defecto, pero un límite de 12k TPM no da para prompts de 15k–30k tokens |
| Mistral, Cerebras, HF Inference | Ya no (piden prepago o tarjeta) | — |
| Cloudflare Workers AI | 10k *neurons*/día | Sin verificar |
| **De pago** (Claude Haiku, Gemini Flash-Lite, GPT mini) | ~1–3 $/mes con 30 correcciones/semana | Sí, con condiciones comerciales |

## IA por CLI con suscripción

| CLI | Headless con suscripción | Condiciones para uso propio del docente | Skills y agentes en modo `-p` |
|---|---|---|---|
| **Claude Code** | `claude setup-token` genera un token de un año (`CLAUDE_CODE_OAUTH_TOKEN`). Hay acción oficial `anthropics/claude-code-action` | Zona gris: el token OAuth es para el «uso ordinario de Claude Code». No vale si sirve a terceros (alumnado como usuarios finales) | **Sí**, desde `.claude/skills/` y `.claude/agents/` (no con `--bare`) |
| Codex CLI | Copiando `~/.codex/auth.json` a un secreto | Zona gris: OpenAI dice que para automatizar lo correcto es la API key. El mismo fichero no se puede compartir entre jobs concurrentes, así que rompe el paralelo | Sin verificar |
| Gemini CLI | Con cuenta personal ya no: dejó de servir a usuarios gratuitos y AI Pro el 2026-06-18 | Solo con API key de pago | Sin verificar |
| Copilot CLI | Con un PAT de grano fino con permiso «Copilot Requests». Copilot Pro es gratis para docentes verificados | Sin verificar | Sin verificar |

## Riesgos y pendientes

- **RGPD (interpretación, sin verificar con la AEPD):** una suscripción de consumo no trae contrato de encargado del tratamiento. Con entregas de menores es preferible la API con condiciones comerciales y seudonimizar las entregas (sin nombres) antes de enviarlas.
- **Adjuntos del formulario:** queda por verificar si el workflow descarga con `GITHUB_TOKEN` los adjuntos de un issue de repo privado. Por eso el primer paso usa campos de texto.
- **Plantilla:** para que otros docentes usen «Use this template», necesitan acceso al repo plantilla. Las entregas nunca van en la plantilla, sino en la copia privada de cada docente.
- **Skills del docente:** sin `--bare`, `claude -p` ejecuta los hooks de `.claude/settings.json` del repo. Es aceptable porque el repo es del propio docente.
- Las sesiones en paralelo con suscripción comparten los límites del plan.

## Fuentes

Hosting: [GitHub Actions, facturación](https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions) · [límites de Actions](https://docs.github.com/en/actions/reference/limits) · [sintaxis de formularios de issue](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema) · [subida de ficheros en formularios (2026-03-05)](https://github.blog/changelog/2026-03-05-hierarchy-view-improvements-and-file-uploads-in-issue-forms/) · [adjuntos privados](https://github.blog/changelog/2023-05-08-more-secure-private-attachments) · [Render free](https://render.com/docs/free) · [Railway](https://railway.com/pricing) · [HF Spaces](https://huggingface.co/docs/hub/en/spaces-overview) · [foro HF: Docker de pago](https://discuss.huggingface.co/t/docker-sdk-now-marked-as-paid-when-creating-a-new-space/177580) · [Cloudflare Workers, límites](https://developers.cloudflare.com/workers/platform/limits/) · [Vercel Hobby](https://vercel.com/docs/plans/hobby) · [Koyeb](https://www.koyeb.com/docs/faqs/pricing) · [Fly.io](https://docs.fly.io/about/pricing) · [Deno Deploy](https://deno.com/deploy/pricing)

API: [Gemini, condiciones](https://aistudio.google.com/docs/terms) · [Gemini, límites](https://aistudio.google.com/docs/rate-limits) · [Gemini, precios](https://aistudio.google.com/docs/pricing) · [GitHub Models retirado](https://blog.github.com/changelog/2026-07-30-github-models-is-now-retired/) · [Groq, datos](https://console.groq.com/docs/your-data) · [Mistral](https://docs.mistral.ai/deployment/ai-studio/tier) · [Cerebras](https://www.cerebras.ai/pricing) · [Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [HF Inference](https://huggingface.co/docs/inference-providers/pricing) · [Anthropic, precios](https://platform.claude.com/docs/en/about-claude/pricing) · [OpenAI, precios](https://developers.openai.com/api/docs/pricing)

CLI: [Claude Code, legal](https://code.claude.com/docs/en/legal-and-compliance) · [Claude Code, autenticación](https://code.claude.com/docs/en/authentication) · [Claude Code, headless](https://code.claude.com/docs/en/headless) · [Claude Code, skills](https://code.claude.com/docs/en/skills.md) · [Claude Code, subagentes](https://code.claude.com/docs/en/sub-agents.md) · [Claude Code, GitHub Actions](https://code.claude.com/docs/en/github-actions) · [Anthropic, condiciones de consumo](https://www.anthropic.com/legal/consumer-terms) · [soporte Anthropic 15036540](https://support.claude.com/en/articles/15036540) · [Codex, CI/CD](https://learn.chatgpt.com/docs/auth/ci-cd-auth) · [Codex, modo no interactivo](https://learn.chatgpt.com/docs/non-interactive-mode) · [Gemini CLI → Antigravity](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) · [Copilot CLI programático](https://docs.github.com/en/copilot/how-tos/copilot-cli/automate-copilot-cli/run-cli-programmatically) · [Copilot, planes](https://docs.github.com/en/copilot/get-started/plans) · [Copilot para docentes](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-teachers-and-os-maintainers)
