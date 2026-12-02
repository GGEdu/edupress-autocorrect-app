---
layout: doc
title: Decisiones y motivos
description: Qué se eligió en cada punto del diseño, por qué y qué se descartó.
sidebar: true
outline: [2, 3]
aside: true
---

# Decisiones y motivos

Cada decisión dice qué se eligió, por qué y qué alternativas se descartaron. Salen de la [investigación del stack](./investigacion), de las notas de diseño del repo (`.claude/memory/`) y de las revisiones de código. Todas son del 2 de diciembre de 2026.

Los requisitos de partida:

- El docente sube el enunciado, la solución, la rúbrica y las entregas, y recibe el resultado de cada alumno.
- Sube también sus propias skills y agentes.
- **Gratis.** Cada docente clona el proyecto, pone sus variables y tiene su propia instancia.
- Sin git, porque los docentes no lo saben usar.

## GitHub Actions en lugar de un servidor

**Elegido:** la app corre en GitHub Actions del repo privado de cada docente, y la interfaz son formularios de issue.

**Por qué:** era la única opción comprobada que es gratis, no pide tarjeta y puede ejecutar un trabajo de varios minutos. En un repo privado, el cómputo está incluido en GitHub Free (unos 2.000 minutos al mes) y cada trabajo puede durar hasta 6 horas.

**Descartado:**

| Opción | Motivo |
|---|---|
| Laravel con Codex en Render | El plan gratuito no tiene worker ni disco |
| Render, servicio web gratuito | 512 MB y 0,1 CPU, y se duerme a los 15 minutos. Quedó como alternativa solo si hiciera falta una web propia |
| Railway | 1 $ al mes de crédito y 0,5 GB: insuficiente |
| Hugging Face Spaces | Docker y Gradio son de pago desde julio de 2026 |
| Cloudflare Workers | 10 ms de CPU por petición y sin procesos hijos |
| Vercel Hobby | Funciones de 300 segundos como máximo y solo uso no comercial |
| Koyeb, Fly.io, Oracle | Piden tarjeta |
| Deno Deploy | Cierra en abril de 2027 |

## Una API compatible con OpenAI en lugar de un CLI de agente

**Elegido:** una sola petición `chat/completions` por entrega, a cualquier API compatible con OpenAI, sin herramientas (`corrector/ia.py`).

**Por qué:** el requisito es usar proveedores gratuitos. Una petición directa sirve con cualquiera de ellos y gasta una petición por corrección. Un agente con herramientas gasta de 6 a 8: lee la skill, lee cada fichero y responde.

**Descartado:**

- **El CLI de Claude Code.** Fue la primera elección: el mismo código acepta una clave de API o el token de una suscripción, y carga skills y agentes de forma nativa. Se descartó porque pide clave o suscripción de pago. La investigación señaló además que el token de suscripción está en zona gris si el servicio atiende a terceros, como el alumnado.
- **El CLI de opencode con los modelos gratuitos de OpenCode Zen.** Esos modelos solo responden desde el CLI (por la API devuelven HTTP 429) y tienen un tope diario sin publicar. En la prueba se agotó tras unas 8 peticiones, a mitad de una corrección.
- **Codex CLI.** Con suscripción hay que copiar un fichero de sesión a un secreto, OpenAI recomienda la clave de API para automatizar, y ese fichero no se puede compartir entre trabajos en paralelo.
- **Gemini CLI.** Dejó de servir a cuentas gratuitas y de AI Pro el 18 de junio de 2026.

**Consecuencia:** el modelo no puede leer ficheros, ejecutar nada ni acceder a la red. Lo que puede hacer una entrega maliciosa se limita a influir en la nota.

## NVIDIA como proveedor por defecto

**Elegido:** `https://integrate.api.nvidia.com/v1` con `mistralai/mistral-large-4-1t-a52b`. Se cambia con las variables `IA_URL` e `IA_MODELO`, sin tocar código.

**Por qué:** las notas de diseño no dan un motivo explícito. Recogen que su capa gratuita da unas 40 peticiones por minuto, según su foro.

**Alternativas estudiadas:**

| Proveedor | Motivo |
|---|---|
| Gemini gratuito | Usa los datos para mejorar sus productos, puede revisarlos con personas y sus condiciones piden no enviar datos personales |
| Groq | Límites sin verificar; un tope de 12.000 tokens por minuto no da para prompts de 15.000 a 30.000 tokens |
| GitHub Models | Retirado el 30 de julio de 2026 |
| Mistral, Cerebras, Hugging Face Inference | Ya piden prepago o tarjeta |
| APIs de pago (Claude Haiku, Gemini Flash-Lite, GPT mini) | Son la opción limpia para datos del alumnado, de 1 a 3 $ al mes con 30 correcciones por semana, pero no son gratis |

## Capas gratuitas con seudónimos

**Elegido:** se admiten las capas gratuitas. El riesgo lo aceptó el propietario del proyecto, y se mitiga con seudónimos y sin datos personales en las entregas. El aviso está en el README, en esta documentación y en el formulario «Nueva corrección».

**Por qué:** el requisito es que sea gratis, y la investigación no encontró ninguna IA gratuita apta para entregas del alumnado: las capas gratuitas entrenan con los datos o los revisan personas.

**Descartado:** exigir una API de pago. Queda como recomendación para trabajos de menores. Ver [Datos del alumnado](../empezar/datos-alumnado).

## Skills por tipo de práctica y un agente genérico

**Elegido:** un agente genérico, `corrector`, y una skill por tipo de práctica (`revisar-php`, `montaje-pc`). La rúbrica va en cada corrección.

**Por qué:** la skill es lo que cambia de un día a otro: qué comprobar y qué errores son típicos en un tipo de práctica. Un tipo sirve a varias asignaturas, y una asignatura tiene varios tipos. El agente es quién corrige y cómo trabaja, y con uno suele bastar. La rúbrica es de la actividad, no de la skill.

**Descartado:** skills por asignatura.

Las skills siguen el formato estándar Agent Skills, así que también sirven en Claude Code, Codex u opencode.

## Skills y agentes por formulario, con commit y push

**Elegido:** «Nueva skill» y «Nuevo agente» guardan en el repo con un commit y un push hechos por el workflow. Solo la entrega lanza una corrección.

**Por qué:** cada docente sube sus propias skills y agentes, y el propietario del proyecto propuso hacerlo así.

Para escribir en el repo, el workflow exige permiso de escritura real, consultado con la API. `author_association` no basta: en una organización, un miembro con solo lectura figura como `MEMBER`.

## Entregas como ficheros en una carpeta del repo

**Elegido:** las entregas se suben desde la web a `practicas/<práctica>/entregas/`, y cada push lanza la corrección.

**Por qué:** los formularios de issue dejan adjuntar ficheros (PDF, ZIP, Office, hasta 25 MB), pero el workflow solo recibe el enlace al adjunto, no su contenido. Según informes de la comunidad, no oficiales y sin verificar, `GITHUB_TOKEN` recibe un 404 al descargar adjuntos de issues de repos privados. Se propuso subir los ficheros a una carpeta del repo y el propietario lo eligió.

**Descartado:**

- Adjuntar las entregas al formulario.
- Probar primero si el token descarga los adjuntos. Quedó como alternativa; se eligió la carpeta.

## Cautelas al leer ZIP y PDF

**Elegido**, en la revisión de código de la corrección por lote:

- Regla del ZIP: un ZIP es la entrega completa de un solo alumno (ver [Un ZIP, un alumno](#un-zip-un-alumno)).
- Un ZIP dañado da error solo a su alumno.
- Un tope común de 200 MB y 3.000 ficheros por subida, sumando todos sus ficheros, carpetas y ZIP.
- Enlaces simbólicos ignorados.
- `pdftotext` sin el entorno del runner y con `prlimit`.
- `notas.csv` con BOM y sin fórmulas.
- Las entregas de un mismo alumno, unidas.

**Por qué**, según el propio código:

- `pdftotext` no necesita ver `IA_CLAVE` ni `GH_TOKEN`, y el PDF lo sube un alumno.
- El BOM hace que Excel en español lea bien las tildes. El apóstrofo delante de `=`, `+`, `-` o `@` evita que Excel ejecute la celda como fórmula.
- Un fallo raro de un alumno no tumba a los demás.

## Un ZIP, un alumno

**Elegido:** un ZIP subido a `entregas/` es siempre la práctica completa de un solo alumno, tenga dentro las carpetas que tenga, y el alumno se llama como el ZIP. Para corregir a varios, el docente sube un ZIP por alumno. Lo decidió el propietario del proyecto: cada ZIP que se sube es de un único alumno, y el docente repite la subida las veces que haga falta.

**Por qué:** la primera regla tomaba un ZIP con dos o más carpetas o ZIP dentro como un lote, un alumno por carpeta. Partía en trozos el proyecto de un solo alumno con varias carpetas en la raíz: `src/` y `docs/`, o `app/`, `routes/` y `artisan` en Laravel, que en DWES es el caso normal. Además, si todo iba dentro de una carpeta, el alumno se llamaba como ella, y esa carpeta suele llevar el nombre real del alumno o el del proyecto en lugar del seudónimo que el docente pone al ZIP.

**Descartado:**

- tratar como lote solo los ZIP con un nombre reservado (`lote*.zip`);
- adivinar el lote por si los nombres de dentro parecen seudónimos (`A07`, `AL12`), que impone un formato y confunde carpetas como `v1/` o `p2/`;
- tratar como lote solo el ZIP que trae ZIP dentro, que deja fuera la descarga de Moodle con una carpeta por alumno.

## Sin grupos de concurrencia

**Elegido:** `guardar.yml`, `formularios.yml` y `corregir-entregas.yml` no tienen grupo de concurrencia. Los que hacen push reintentan desde la punta de la rama: `fetch`, `reset --hard`, guardar, regenerar, commit y push, y si el push falla, otra vuelta.

**Por qué:** un grupo de concurrencia de GitHub Actions solo deja un trabajo en espera y cancela el que ya esperaba. Con tres «Nueva skill» seguidas se perdía la del medio, sin comentario en el issue, porque el trabajo ni empieza. Con tres subidas seguidas quedaban entregas sin corregir. Además, en un evento de issue o de push el checkout toma el commit del evento: un trabajo que esperó en cola partía de un árbol viejo y chocaba al hacer push.

Se probó con dos guardados a la vez contra un remoto local: uno fue rechazado, reintentó y el remoto quedó con las dos skills.

**Descartado:** `concurrency` con `cancel-in-progress: false` para ponerlos en fila.

## La clave como secreto, puesta desde la web

**Elegido:** el docente crea el secreto `IA_CLAVE` en la página de secretos de su repo. El issue «Empieza aquí» lleva un enlace directo a esa página, y los errores de clave también.

**Por qué:** los docentes no usan git, así que la configuración tenía que hacerse desde la web.

**Descartado:** pedir la clave en un formulario de issue. Lo escrito en un issue lo ve todo el que tiene acceso al repo, llega en las notificaciones y queda en el historial de ediciones. Además, `GITHUB_TOKEN` no tiene permiso para crear secretos.

## Formularios de issue con desplegables, sin web propia

**Elegido:** los formularios de GitHub, con las skills y el agente en desplegables que regenera `corrector/formularios.py`. Lo eligió el propietario del proyecto entre tres opciones.

**Por qué:** una página estática no puede crear issues ni subir ficheros sin un token del docente; lo más que puede hacer es abrir el formulario de GitHub ya relleno. Y Pages desde un repo privado exige un plan de pago (Pro o Team), con el sitio público salvo en Enterprise Cloud.

**Descartado:**

- Una página lanzadora en el Pages del repo público de la formación.
- Una página que use un token personal del docente (desaconsejada).

## La nota es la suma de los criterios

**Elegido:** la nota publicada se recalcula desde los criterios, cada uno acotado entre 0 y su máximo. Si el modelo dio otra cifra, se avisa en las alertas. El comentario se sanea y no se publica si contiene un secreto.

**Por qué:** el texto viene del modelo y cita la entrega del alumno, así que no es de fiar. Una entrega con órdenes para el modelo puede influir en la nota; el recálculo, las alertas y la revisión del docente lo frenan.

**Riesgo aceptado:** la nota máxima sale de los máximos que da el modelo, sin cotejarla con la rúbrica. El docente revisa.

## Esta documentación en Pages, solo desde el repo original

**Elegido:** un sitio VitePress con la plantilla EduPress en `docs/`, publicado en GitHub Pages por `.github/workflows/docs.yml`. El trabajo solo corre si `github.repository == 'GGEdu/edupress-autocorrect-app'`.

**Por qué:**

- **EduPress en `docs/`:** la plantilla la pidió el propietario del proyecto, y es la misma estructura con la que ya publica el repo de la formación.
- **La investigación se queda en `docs/investigacion-stack-2026-12-02.md`**, donde la citan el README y las notas de diseño. La web la incluye tal cual, así que no hay dos copias.
- **La condición por repo** hace que el trabajo se salte en las copias de los docentes, que no tienen Pages activado. Se salta sin fallar y sin pedir ninguna configuración. Las copias no necesitan su propia web: la documentación es la misma para todos.
- **Grupo de concurrencia `pages` con cancelación.** Aquí sí conviene: de dos publicaciones seguidas solo importa la última.
- Este repo es privado y GitHub aceptó activar Pages con publicación por workflow. La web es pública, así que no lleva datos del alumnado ni configuración privada.

**Descartado:**

- **Una variable que active la publicación** (por ejemplo `PUBLICAR_DOCS`). Obliga a crearla en el original y deja que cualquier copia publique su propia web, que no hace falta.
- **Mover la investigación dentro del sitio.** Rompería los enlaces del README y de las notas.
