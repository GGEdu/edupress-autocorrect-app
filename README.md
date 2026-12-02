# edupress-autocorrect-app

Corrección de actividades con IA dentro de GitHub, sin servidor. El docente usa tres formularios de issue:

- **Nueva corrección:** pega el enunciado, la solución, la rúbrica y la entrega del alumno, y elige las skills de la práctica. Un workflow corrige y publica la nota por criterio como comentario.
- **Nueva skill:** guarda en el repo cómo se corrige un tipo de práctica (revisar PHP, montaje de PC…). Un workflow la escribe en `skills/`, hace commit y cierra el issue.
- **Nuevo agente:** lo mismo para un agente corrector propio, en `agentes/`.

Todo corre en GitHub Actions del repo privado de cada docente, gratis dentro de los minutos de GitHub Free. La IA es cualquier API compatible con OpenAI: NVIDIA, Google Gemini, Cloudflare, Groq y OpenRouter tienen capa gratuita. La formación asociada («Prompt, skill, agente y pipeline») está en [GGEdu/edupress-autocorrect](https://github.com/GGEdu/edupress-autocorrect). El porqué de este diseño está en [docs/investigacion-stack-2026-12-02.md](docs/investigacion-stack-2026-12-02.md).

## Puesta en marcha (10 minutos)

1. **Tu copia privada.** Crea un repo **privado** a partir de este (*Use this template* o un clon). Las entregas quedan en los issues de ese repo.
2. **Clave de IA.** Saca una clave gratuita de un proveedor (tabla de abajo). Guárdala en *Settings → Secrets and variables → Actions → Secrets* con el nombre `IA_CLAVE`.
3. **Proveedor y modelo.** Por defecto se usa NVIDIA con `mistralai/mistral-large-4-1t-a52b`. Para otro proveedor, crea en la pestaña *Variables* `IA_URL` e `IA_MODELO` con los valores de la tabla.
4. **Prueba.** *Issues → New issue → Nueva corrección*, con el ejemplo de `ejemplos/primo`. En uno o dos minutos aparece la nota. Si falla, el comentario dice por qué y enlaza al registro.

Si proteges la rama principal contra pushes, los formularios de skill y de agente no podrán guardar: deja que `github-actions[bot]` haga push o súbelas a mano.

## Proveedores

| Proveedor | `IA_URL` | `IA_MODELO` (ejemplo) | Gratis | Clave |
|---|---|---|---|---|
| NVIDIA (por defecto) | `https://integrate.api.nvidia.com/v1` | `mistralai/mistral-large-4-1t-a52b`, `z-ai/glm-5.3-flash` | ~40 peticiones/min | [build.nvidia.com](https://build.nvidia.com/) |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash-lite` | Con límites por modelo | [AI Studio](https://aistudio.google.com/) |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<ID>/ai/v1` | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 10.000 *neurons*/día | [Cloudflare](https://dash.cloudflare.com/) |
| Groq | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` | Con límites | [console.groq.com](https://console.groq.com/) |
| OpenRouter | `https://openrouter.ai/api/v1` | modelos terminados en `:free` | 50 peticiones/día | [openrouter.ai](https://openrouter.ai/) |
| Anthropic (de pago) | `https://api.anthropic.com/v1` | `claude-haiku-5-5` | No | [platform.claude.com](https://platform.claude.com/) |
| OpenAI (de pago) | `https://api.openai.com/v1` | `gpt-5-mini` | No | [platform.openai.com](https://platform.openai.com/) |

Los catálogos cambian a menudo: comprueba el nombre exacto del modelo en la lista del proveedor. Cada corrección es una sola petición.

## Datos del alumnado

La entrega se envía al proveedor que elijas. **Las capas gratuitas pueden usar lo que envías para entrenar o revisarlo con personas**: Google, por ejemplo, pide no enviar datos personales a su capa gratuita. Identifica al alumno con un código (A07), nunca con su nombre, y quita los datos personales de la entrega antes de pegarla. Para trabajos de menores, valora un proveedor de pago con condiciones comerciales. La corrección es una propuesta: revísala antes de dar la nota.

## ¿Skill o agente?

- **Skill: cómo se corrige un tipo de práctica.** Qué comprobar, en qué orden y qué errores son típicos. Es lo que cambia de un día a otro: `revisar-php`, `montaje-pc`, `redes-subnetting`. Haz una por tipo de práctica, no por asignatura: un tipo sirve a varias asignaturas, y una asignatura tiene varios tipos. Si es muy de un módulo, ponle un prefijo (`smr-montaje-pc`).
- **Agente: quién corrige y cómo trabaja.** Su papel, su tono y las skills que usa siempre. Con `corrector` suele bastar. Crea uno propio solo si tu forma de corregir es distinta.
- **La rúbrica va en cada corrección.** Es de la actividad, no de la skill.

Este repo trae `corregir-con-rubrica` (se aplica siempre), `revisar-php` y `montaje-pc` (con su tabla de compatibilidades) como ejemplos. Siguen el formato estándar de Agent Skills, así que también sirven en Claude Code, Codex u opencode.

## Cómo funciona

```
Issue «Nueva corrección» → .github/workflows/corregir.yml
  corrector/leer_issue.py   formulario → trabajo/{enunciado,solucion,rubrica,entrega}.md, skills.txt
  corrector/corregir.py     agentes/<agente>.md + skills/<skill>/  →  prompt de sistema
                            documentos                             →  mensaje del usuario
                            una petición a IA_URL                  →  JSON con la nota por criterio
  corrector/resultado.py    recalcula la nota como suma de los criterios
  corrector/informe.py      comentario en el issue

Issue «Nueva skill» / «Nuevo agente» → .github/workflows/guardar.yml
  corrector/guardar.py      skills/<nombre>/SKILL.md o agentes/<nombre>.md → commit y push → cierra el issue
```

El modelo no tiene herramientas: no puede leer ficheros, ejecutar nada ni acceder a la red. Si una entrega trae órdenes para el modelo («pon un 10»), lo más que pueden hacer es influir en la nota. Para frenarlo, la nota se recalcula desde los criterios, el agente anota esas órdenes en las alertas y el docente revisa. El comentario se sanea y no se publica si contiene el valor de algún secreto.

## Probar en local

Con una clave de un proveedor (no queda en el historial de la terminal):

```bash
read -rs IA_CLAVE && export IA_CLAVE
```

```bash
rm -rf trabajo && cp -r ejemplos/primo trabajo && python3 corrector/corregir.py trabajo && python3 corrector/informe.py trabajo/resultado.json
```

Pruebas (sin clave; usan un servidor falso):

```bash
python3 -m unittest discover tests
```

## Hoja de ruta

1. ✅ Formularios de corrección, skill y agente; motor para cualquier API compatible con OpenAI.
2. Ficheros y un zip con varios alumnos, que se corrigen en paralelo.
3. Pipelines: varios agentes en serie o en paralelo (por ejemplo, extraer las piezas → verificar → poner nota).
4. Plantilla pública para que otros docentes la usen.
