# edupress-autocorrect-app

**Documentación:** <https://ggedu.github.io/edupress-autocorrect-app/>: qué hace cada formulario, cómo está hecha la app y por qué. Sale de `docs/`.

Corrección de actividades con IA dentro de GitHub, sin servidor. El docente usa formularios de issue y la página de subida de ficheros de GitHub:

- **Nueva práctica:** guarda el enunciado, la solución, la rúbrica y las skills. Después se suben las entregas (ficheros, una carpeta por alumno o un ZIP con todas) y cada subida se corrige sola: llega un issue con la tabla de notas y un comentario por alumno.
- **Nueva corrección:** para una entrega suelta. Se pega el enunciado, la solución, la rúbrica y la entrega, y la nota por criterio llega como comentario.

En los formularios, las skills y el agente se eligen en desplegables que se actualizan solos.
- **Nueva skill:** guarda en el repo cómo se corrige un tipo de práctica (revisar PHP, montaje de PC…). Un workflow la escribe en `skills/`, hace commit y cierra el issue.
- **Nuevo agente:** lo mismo para un agente corrector propio, en `agentes/`.

Todo corre en GitHub Actions del repo privado de cada docente, gratis dentro de los minutos de GitHub Free. La IA es cualquier API compatible con OpenAI: NVIDIA, Google Gemini, Cloudflare, Groq y OpenRouter tienen capa gratuita. La formación asociada («Prompt, skill, agente y pipeline») está en [GGEdu/edupress-autocorrect](https://github.com/GGEdu/edupress-autocorrect). El porqué de este diseño está en [docs/investigacion-stack-2026-12-02.md](docs/investigacion-stack-2026-12-02.md).

## Puesta en marcha (10 minutos, sin git)

Todo se hace desde la web de GitHub.

1. **Tu copia privada.** Pulsa el botón verde **Use this template → Create a new repository** y elige **Private**. Las entregas quedarán en los issues de ese repo.
2. **Empieza aquí.** En un minuto aparece en *Issues* un issue «Empieza aquí: configura la corrección», con enlaces directos a tu repo. Si no aparece, ve a *Actions → Primeros pasos → Run workflow*.
3. **Clave de IA.** Sigue el issue: saca una clave gratuita en [build.nvidia.com](https://build.nvidia.com/) y pégala en la página de secretos de tu repo con el nombre `IA_CLAVE`. La clave va solo ahí: nunca en un issue ni en un comentario, que quedan a la vista y en el historial. Un formulario no puede guardarla, porque los workflows no tienen permiso para crear secretos.
4. **Prueba.** El issue trae un enlace al formulario «Nueva corrección» ya relleno con el ejemplo. Pulsa **Create** y en uno o dos minutos aparece la nota. Si falla, el comentario explica por qué y enlaza al registro y, si falta la clave, a la página donde se crea.

Por defecto se usa NVIDIA con `mistralai/mistral-large-4-1t-a52b`. Para otro proveedor, crea en *Settings → Secrets and variables → Actions → Variables* las variables `IA_URL` e `IA_MODELO` con los valores de la tabla.

Si proteges la rama principal contra pushes, los formularios de skill y de agente no podrán guardar: permite que `github-actions[bot]` haga push.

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

## Corregir muchas entregas

1. Crea la práctica con el formulario **Nueva práctica**. El workflow la guarda en `practicas/<nombre>/` y te responde con un enlace a la página de subida de `practicas/<nombre>/entregas/`.
2. En esa página arrastra las entregas y pulsa **Commit changes**:
   - un fichero por alumno, con su seudónimo como nombre (`A07.php`, `A08.pdf`);
   - una carpeta por alumno (`A07/`) si la entrega tiene varios ficheros;
   - un ZIP por alumno (`A07.zip`), con sus ficheros sueltos o dentro de una carpeta;
   - un ZIP con varias entregas, con una carpeta o un ZIP por alumno dentro (como la descarga de Moodle). Para que cuente como varias, tiene que haber al menos dos carpetas o ZIP; si no, el ZIP entero es la entrega de un solo alumno.
3. En unos minutos aparece un issue «Corrección: <práctica>» con la tabla de notas y un comentario por alumno. Las notas en CSV (separado por `;`, con coma decimal, para Excel) están en el artefacto «notas» del registro de la ejecución.

Se lee el texto de código, Markdown, texto plano, PDF con texto, Word (`.docx`) y OpenDocument (`.odt`). Las imágenes y los PDF escaneados no se leen. GitHub admite hasta 25 MB por fichero en la página de subida. Si subes dos cosas con el mismo nombre de alumno (`A07.php` y `A07.pdf`), se corrigen juntas como una entrega. Si vuelves a subir un fichero, se vuelve a corregir. Un ZIP dañado o protegido solo da error a su alumno. Para volver a corregir una práctica entera: *Actions → Corregir entregas subidas → Run workflow*. También puedes subir el enunciado, la solución o la rúbrica como PDF o Word (`enunciado.pdf`, `rubrica.docx`) a la carpeta de la práctica. Por defecto se corrigen 4 entregas a la vez; la variable `IA_PARALELO` lo cambia.

## Datos del alumnado

La entrega se envía al proveedor que elijas, y las entregas subidas quedan en el historial del repo privado. **Las capas gratuitas pueden usar lo que envías para entrenar o revisarlo con personas**: Google, por ejemplo, pide no enviar datos personales a su capa gratuita. Identifica al alumno con un código (A07), nunca con su nombre, también en los nombres de ficheros y carpetas (los ZIP de Moodle traen el nombre del alumno: renómbralos). Quita los datos personales de la entrega antes de subirla. Para trabajos de menores, valora un proveedor de pago con condiciones comerciales. La corrección es una propuesta: revísala antes de dar la nota.

## ¿Skill o agente?

- **Skill: cómo se corrige un tipo de práctica.** Qué comprobar, en qué orden y qué errores son típicos. Es lo que cambia de un día a otro: `revisar-php`, `montaje-pc`, `redes-subnetting`. Haz una por tipo de práctica, no por asignatura: un tipo sirve a varias asignaturas, y una asignatura tiene varios tipos. Si es muy de un módulo, ponle un prefijo (`smr-montaje-pc`).
- **Agente: quién corrige y cómo trabaja.** Su papel, su tono y las skills que usa siempre. Con `corrector` suele bastar. Crea uno propio solo si tu forma de corregir es distinta.
- **La rúbrica va en cada corrección.** Es de la actividad, no de la skill.

Las skills y los agentes que guardas aparecen solos en los desplegables de los formularios: los regenera `corrector/formularios.py` cada vez que se guarda uno, también si lo subes a mano a `skills/` o `agentes/`.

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

Subida a practicas/<p>/entregas/ → .github/workflows/corregir-entregas.yml
  corrector/corregir_entregas.py  qué entró en el push (git diff) → una corrección por alumno, en paralelo
  corrector/entregas.py           ficheros, carpetas y ZIP → entregas por alumno
  corrector/ficheros.py           texto de código, PDF, Word y OpenDocument
                                  → issue por práctica, comentario por alumno y notas.csv

Issue «Nueva skill» / «Nuevo agente» / «Nueva práctica» → .github/workflows/guardar.yml
  corrector/guardar.py      skills/<nombre>/, agentes/<nombre>.md o practicas/<nombre>/ → commit y push → cierra el issue
Push a la rama principal → .github/workflows/primeros-pasos.yml
  corrector/bienvenida.py   issue «Empieza aquí» con enlaces directos (solo si no existe)
Push a docs/ en main (solo en el repo original) → .github/workflows/docs.yml
  VitePress con la plantilla EduPress → GitHub Pages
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
2. ✅ Prácticas con entregas subidas como ficheros, carpetas o ZIP, corregidas en paralelo.
3. Pipelines: varios agentes en serie o en paralelo (por ejemplo, extraer las piezas → verificar → poner nota).
4. Plantilla pública para que otros docentes la usen.
