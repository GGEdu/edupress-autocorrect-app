# edupress-autocorrect-app

**Documentación:** <https://ggedu.github.io/edupress-autocorrect-app/>: qué es, cómo se instala y cómo se usa, paso a paso. Sale de `docs/`.

Corrección de actividades con IA dentro de GitHub, sin servidor. El docente usa formularios de issue y la página de subida de ficheros de GitHub:

- **Nueva práctica:** guarda el enunciado, la solución, la rúbrica y las skills. Después se suben las entregas (un fichero, una carpeta o un ZIP por alumno) y cada subida se corrige sola: llega un issue con la tabla de notas y un comentario por alumno.
- **Nueva corrección:** para una entrega suelta. Se pega el enunciado, la solución, la rúbrica y la entrega, y la nota por criterio llega como comentario.

En los formularios, las skills y el agente se eligen en desplegables que se actualizan solos.
- **Nueva skill:** guarda en el repo cómo se corrige un tipo de práctica (revisar PHP, montaje de PC…). Un workflow la escribe en `skills/`, hace commit y cierra el issue.
- **Nuevo agente:** lo mismo para un agente corrector propio, en `agentes/`.

Todo corre en GitHub Actions del fork de cada docente, gratis dentro de los minutos de GitHub Free. La IA es cualquier API compatible con OpenAI: NVIDIA, Google Gemini, Cloudflare, Groq y OpenRouter tienen capa gratuita. La formación asociada («Prompt, skill, agente y pipeline») está en [GGEdu/edupress-autocorrect](https://github.com/GGEdu/edupress-autocorrect).

## Puesta en marcha (sin git)

Todo se hace desde la web de GitHub.

1. **Tu fork.** Abre la [página de fork](https://github.com/GGEdu/edupress-autocorrect-app/fork) y pulsa **Create fork**. Las prácticas, las entregas y las notas quedarán en ese repo, que es público como el original: usa siempre seudónimos.
2. **Issues y Actions.** GitHub las apaga en los forks. En tu fork, marca **Issues** en *Settings → General → Features* y pulsa **I understand my workflows, go ahead and enable them** en la pestaña *Actions*.
3. **Empieza aquí.** En *Actions → Primeros pasos → Run workflow*. En un minuto aparece en *Issues* el issue «Empieza aquí: configura la corrección», con enlaces directos a tu fork.
4. **Clave de IA.** Sigue el issue: saca una clave gratuita en [build.nvidia.com](https://build.nvidia.com/settings/api-keys) y pégala en la página de secretos de tu repo con el nombre `IA_CLAVE`. La clave va solo ahí: nunca en un issue ni en un comentario, que quedan a la vista y en el historial. Un formulario no puede guardarla, porque los workflows no tienen permiso para crear secretos.
5. **Prueba.** El issue trae un enlace al formulario «Nueva corrección» ya relleno con el ejemplo. Pulsa **Create** y en unos minutos aparece la nota. Si falla, el comentario explica por qué y enlaza al registro y, si falta la clave, a la página donde se crea.

Por defecto se usa NVIDIA con `z-ai/glm-5.3-flash`. Para otro proveedor, crea en *Settings → Secrets and variables → Actions → Variables* las variables `IA_URL` e `IA_MODELO` con los valores de la tabla.

Si proteges la rama principal contra pushes, los formularios de skill y de agente no podrán guardar: permite que `github-actions[bot]` haga push.

## Proveedores

| Proveedor | `IA_URL` | `IA_MODELO` (ejemplo) | Gratis | Clave |
|---|---|---|---|---|
| NVIDIA (por defecto) | `https://integrate.api.nvidia.com/v1` | `z-ai/glm-5.3-flash`, `mistralai/mistral-large-4-1t-a52b` (más lento) | ~40 peticiones/min | [build.nvidia.com](https://build.nvidia.com/settings/api-keys) |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash-lite` | Con límites por modelo | [AI Studio](https://aistudio.google.com/apikey) |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/<ID>/ai/v1` | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | 10.000 *neurons*/día | [Cloudflare](https://dash.cloudflare.com/profile/api-tokens) |
| Groq | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` | Con límites | [console.groq.com](https://console.groq.com/keys) |
| OpenRouter | `https://openrouter.ai/api/v1` | modelos terminados en `:free` | 50 peticiones/día | [openrouter.ai](https://openrouter.ai/keys) |
| Anthropic (de pago) | `https://api.anthropic.com/v1` | `claude-haiku-5-5` | No | [platform.claude.com](https://platform.claude.com/settings/keys) |
| OpenAI (de pago) | `https://api.openai.com/v1` | `gpt-5-mini` | No | [platform.openai.com](https://platform.openai.com/api-keys) |

Los catálogos cambian a menudo: comprueba el nombre exacto del modelo en la lista del proveedor. Cada corrección es una sola petición.

## Corregir muchas entregas

1. Crea la práctica con el formulario **Nueva práctica**. El workflow la guarda en `practicas/<nombre>/` y te responde con un enlace a la página de subida de `practicas/<nombre>/entregas/`.
2. En esa página arrastra las entregas y pulsa **Commit changes**:
   - un fichero por alumno, con su seudónimo como nombre (`A07.php`, `A08.pdf`);
   - una carpeta por alumno (`A07/`) si la entrega tiene varios ficheros;
   - un ZIP por alumno (`A07.zip`) con su práctica completa, tenga las carpetas que tenga (un proyecto Laravel entero, por ejemplo). Un ZIP es siempre de un solo alumno y se llama como el ZIP, no como la carpeta de dentro. Para corregir a varios, sube un ZIP por alumno.
3. En unos minutos aparece un issue «Corrección: <práctica>» con la tabla de notas y un comentario por alumno. Las notas en CSV (separado por `;`, con coma decimal, para Excel) están en el artefacto «notas» del registro de la ejecución.

Se lee el texto de código, Markdown, texto plano, PDF con texto, Word (`.docx`) y OpenDocument (`.odt`). Las imágenes y los PDF escaneados no se leen. GitHub admite hasta 25 MB por fichero en la página de subida. Si subes dos cosas con el mismo nombre de alumno (`A07.php` y `A07.pdf`), se corrigen juntas como una entrega. Si vuelves a subir un fichero, se vuelve a corregir. Un ZIP dañado o protegido solo da error a su alumno. Para volver a corregir una práctica entera: *Actions → Corregir entregas subidas → Run workflow*. También puedes subir el enunciado, la solución o la rúbrica como PDF o Word (`enunciado.pdf`, `rubrica.docx`) a la carpeta de la práctica. Por defecto se corrigen 4 entregas a la vez; la variable `IA_PARALELO` lo cambia.

## Datos del alumnado

La entrega se envía al proveedor que elijas, y las entregas subidas quedan en el historial del fork, que es público: cualquiera puede verlas, igual que los issues con las notas y los registros de Actions. **Las capas gratuitas pueden usar lo que envías para entrenar o revisarlo con personas**: Google, por ejemplo, pide no enviar datos personales a su capa gratuita. Identifica al alumno con un código (A07), nunca con su nombre, también en los nombres de ficheros y carpetas (los ZIP de Moodle traen el nombre del alumno: renómbralos). Quita los datos personales de la entrega antes de subirla. Para trabajos de menores, valora un proveedor de pago con condiciones comerciales. La corrección es una propuesta: revísala antes de dar la nota.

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
Run workflow o push a la rama principal → .github/workflows/primeros-pasos.yml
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
4. ✅ Repo público: cada docente hace su fork.
