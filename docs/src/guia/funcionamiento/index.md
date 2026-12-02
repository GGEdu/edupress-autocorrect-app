---
layout: doc
title: Flujo general
description: Formularios de issue, workflows de GitHub Actions, scripts de corrector/ y una llamada a una API compatible con OpenAI.
sidebar: true
outline: [2, 3]
aside: true
---

# Flujo general

La app no tiene servidor. Son cuatro capas, todas dentro del repo de cada docente:

1. **Formularios de issue** (`.github/ISSUE_TEMPLATE/*.yml`): la interfaz.
2. **Workflows de GitHub Actions** (`.github/workflows/*.yml`): se lanzan al abrir un issue o al hacer push, y hacen de servidor.
3. **Scripts de Python** (`corrector/`): leen el formulario o las entregas, montan el prompt, interpretan la respuesta y escriben el resultado. Solo usan la librería estándar, más `pdftotext` para los PDF.
4. **Una API compatible con OpenAI**: una petición por entrega, sin herramientas.

```mermaid
flowchart TB
    F["Nueva corrección"] -- "issue" --> W1["corregir.yml"]
    S["Subida de entregas"] -- "push" --> W2["corregir-entregas.yml"]
    G["Skill, agente o práctica"] -- "issue" --> W3["guardar.yml"]
    W1 --> C["Scripts de corrector/"]
    W2 --> C
    C <-- "una petición por entrega" --> IA[("API compatible con OpenAI")]
    C --> R["Comentario y notas.csv"]
    W3 --> R3["Commit y push al repo"]
```

Lo que guarda `guardar.yml` (skills, agentes y prácticas) vuelve a los formularios: sus desplegables se regeneran en el mismo commit.

## Una corrección, paso a paso

```mermaid
sequenceDiagram
    actor D as Docente
    participant GH as GitHub (issue)
    participant A as Actions: corregir.yml
    participant P as corrector/
    participant IA as API de IA
    D->>GH: Rellena «Nueva corrección» y pulsa Create
    GH->>A: Evento issues.opened
    A->>GH: Reacción 👀
    A->>P: leer_issue.py: campos → ficheros de trabajo
    A->>P: corregir.py: agente + skills + esquema → prompt
    P->>IA: Una petición (reintentos si hace falta)
    IA-->>P: JSON con criterios, comentario y alertas
    P->>P: resultado.py: recalcula la nota
    P->>P: informe.py: comentario saneado
    A->>GH: Publica el comentario
    GH-->>D: Notificación con la nota
```

## Workflows

- **«Corregir entrega»** (`corregir.yml`): se lanza con un issue cuyo cuerpo empieza por `### Alumno (seudónimo)`. Corrige y comenta en el issue. Token: `contents: read`, `issues: write`.
- **«Corregir entregas subidas»** (`corregir-entregas.yml`): se lanza con un push a `practicas/*/entregas/**` en la rama principal, o a mano con el nombre de una práctica. Corrige por alumno y abre un issue por práctica. Token: `contents: read`, `issues: write`.
- **«Guardar skill, agente o práctica»** (`guardar.yml`): se lanza con un issue cuyo cuerpo empieza por `### Nombre de la skill`, `### Nombre del agente` o `### Nombre de la práctica`. Escribe en el repo, regenera los desplegables, hace commit y push y cierra el issue. Token: `contents: write`, `issues: write`.
- **«Actualizar formularios»** (`formularios.yml`): se lanza con un push a `skills/**` o `agentes/**`, o a mano. Regenera los desplegables si han cambiado. Token: `contents: write`.
- **«Primeros pasos»** (`primeros-pasos.yml`): se lanza con cada push a la rama principal, o a mano. Abre el issue «Empieza aquí» si no existe. Token: `contents: read`, `issues: write`.
- **«Publicar la documentación»** (`docs.yml`): se lanza con un push a `docs/**` en `main`, solo en el repo original, o a mano. Construye y publica esta web. Token: `contents: read`, `pages: write`, `id-token: write`.

Los dos workflows que atienden formularios (`corregir.yml` y `guardar.yml`) distinguen el suyo por la primera etiqueta del cuerpo del issue. Los que leen issues solo aceptan autores con acceso al repo (`author_association` de propietario, miembro o colaborador). `guardar.yml`, que escribe en el repo, comprueba además el permiso real del autor con la API (`collaborators/<autor>/permission`) y exige `write` o `admin`.

Los workflows que no escriben en el repo (`corregir.yml`, `corregir-entregas.yml` y `primeros-pasos.yml`) hacen el checkout sin guardar las credenciales (`persist-credentials: false`): el token solo lo usa `gh` para comentar y abrir issues.

## Scripts de `corrector/`

| Script | Qué hace |
|---|---|
| `leer_issue.py` | Pasa las respuestas del formulario a ficheros de trabajo y comprueba los obligatorios |
| `catalogo.py` | Lee agentes y skills del repo y monta el prompt |
| `corregir.py` | Corrige una entrega: prompt, petición, interpretación y un segundo intento si el JSON no sirve |
| `ia.py` | Cliente mínimo de la API: una petición `chat/completions` con reintentos |
| `resultado.py` | Comprueba la respuesta y recalcula la nota |
| `informe.py` | Escribe el comentario saneado y frena las fugas de secretos |
| `corregir_entregas.py` | Corrige las entregas de un push o de una práctica entera, en paralelo |
| `entregas.py` | Agrupa ficheros, carpetas y ZIP por alumno |
| `ficheros.py` | Saca el texto de código, PDF, Word y OpenDocument |
| `guardar.py` | Escribe la skill, el agente o la práctica que llega por formulario |
| `formularios.py` | Regenera los desplegables de los formularios |
| `bienvenida.py` | Escribe el issue «Empieza aquí» |
| `esquema.json` | El esquema JSON de la respuesta del modelo |

## Cómo se lee un formulario

GitHub guarda las respuestas en el cuerpo del issue, cada una bajo un encabezado `### <etiqueta>`, en el orden del formulario. Un campo vacío aparece como `_No response_`, y un desplegable sin elegir puede aparecer como `None`.

`leer_issue.py` recorre el cuerpo esperando las etiquetas en ese orden: solo abre un apartado cuando llega la etiqueta que toca a continuación. Un `###` escrito dentro de un apartado se queda en él. En «Nueva corrección», la entrega es el último campo, así que nada de lo que escriba el alumno cambia la lectura de los demás.

Por eso las etiquetas de los formularios y las de `leer_issue.py` tienen que coincidir. Una prueba automática lo comprueba.
