---
layout: doc
title: Si algo falla
description: Los avisos de error más habituales y qué hacer con cada uno.
sidebar: true
outline: [2, 3]
aside: true
---

# Si algo falla

Cuando algo no sale, la app avisa. Dónde mirar:

- **Usaste un formulario:** en un comentario del propio issue.
- **Subiste entregas y falla un alumno:** en su fila de la tabla de notas, donde pone «Error». Si la clave o el modelo no valen, salen todos así.
- **Subiste entregas y falla la práctica entera:** en un issue nuevo, **«Fallo al corregir entregas»**.

El aviso explica el motivo y enlaza al **registro** de la ejecución, donde está el detalle. Cuando lo arregles, [vuelve a corregir](#volver-a-corregir).

## Qué dice el aviso

### La clave o el proveedor

| El aviso dice | Qué hacer |
|---|---|
| Falta la clave de IA | Crea el secreto `IA_CLAVE` ([paso 2 de la instalación](../instalacion/2-clave)) |
| El proveedor rechaza la clave (HTTP 401 o 403) | La clave está mal copiada o caducada: crea otra y reemplaza `IA_CLAVE` |
| El proveedor no encuentra el modelo (HTTP 404) | Revisa `IA_URL` e `IA_MODELO` ([proveedores](../instalacion/4-proveedor)) |
| El proveedor ha limitado las peticiones (HTTP 429) | Se acabó la cuota gratuita o hay demasiadas seguidas. Espera, cambia de modelo o baja `IA_PARALELO` ([ajustes](../instalacion/4-proveedor#ajustes)) |
| La clave de IA está mal guardada | Se copió con un espacio o un salto de línea en medio: vuelve a copiarla entera en `IA_CLAVE` |
| El proveedor respondió HTTP 500 o más | Falla el proveedor. La app ya lo ha intentado tres veces: prueba más tarde |
| No se pudo hablar con … TimeoutError | El modelo tardó más de 5 minutos en responder en los tres intentos: la capa gratuita va lenta. Prueba más tarde o usa otro modelo |
| La respuesta del modelo se ha cortado a medias | El modelo llegó a su límite de longitud, a menudo por razonar mucho antes de contestar. Vuelve a corregir o usa otro modelo en `IA_MODELO` |
| El modelo devolvió una respuesta vacía, o un JSON que no se entiende | Vuelve a corregir. Si se repite, usa otro modelo en `IA_MODELO` |

### El formulario o la práctica

| El aviso dice | Qué hacer |
|---|---|
| Faltan apartados del formulario | Vuelve a crear el issue con todos los campos obligatorios |
| No existe la skill o el agente | Créalo antes con su formulario ([paso 1](./1-skills), [paso 2](./2-agente)) |
| Tiene N agentes y el tope es M | Quita agentes con «Nueva práctica» (mismo nombre) o sube la variable `IA_AGENTES_MAX` ([ajustes](../instalacion/4-proveedor#ajustes)) |
| No sirve como nombre | Usa letras, números y guiones |
| La práctica no está completa | Falta el enunciado, la solución o la rúbrica en `practicas/<nombre>/`. Vuelve a enviar «Nueva práctica» |
| No se ha podido hacer push | Otra operación coincidió. Vuelve a crear el issue |

### Las entregas

| El aviso dice | Qué hacer |
|---|---|
| No es un ZIP válido o está protegido | Vuelve a comprimir la entrega sin contraseña y súbela de nuevo |
| No se ha podido leer ningún fichero de la entrega | Es una imagen, un PDF escaneado o un documento dañado. Súbela como texto, Word o PDF con texto, o corrígela a mano |
| La entrega es demasiado larga | Es una alerta: la nota no cuenta los ficheros que nombra. Sube solo lo que se corrige |
| La entrega ocupa más de 200 MB o tiene más de 3.000 ficheros | Quita del ZIP lo que no sea del alumno y súbelo de nuevo |
| No ha dado tiempo a corregirla | Eran demasiadas para una sola vez. Sube la variable `IA_PARALELO` ([ajustes](../instalacion/4-proveedor#ajustes)) o reparte la clase en dos prácticas |
| Esta entrega se ha puntuado sobre… | La IA se ha saltado o ha añadido un criterio. Compara la tabla con tu rúbrica y ajusta la nota |

## Volver a corregir

Subir otra vez los mismos ficheros no hace nada: solo se corrige lo que entra nuevo o cambia.

- **Entregas ya subidas:** pestaña **Actions** → **Corregir entregas subidas** → **Run workflow**, escribe el nombre de la práctica y pulsa **Run workflow**. Se corrige toda la clase otra vez.
- **Una sola entrega:** usa el formulario [Nueva corrección](./correccion-suelta) si cabe como texto.
- **Un formulario:** crea el issue de nuevo.

## Otros casos

- **No llega nada tras subir las entregas.** Comprueba que están en `practicas/<nombre>/entregas/`, no en otra carpeta, y mira en la pestaña **Actions** si «Corregir entregas subidas» sigue en marcha.
- **No llega nada tras crear un issue.** Comprueba en la pestaña **Actions** que la ejecución ha empezado. Solo cuentan los issues de personas con acceso al repo, y para guardar skills, agentes o prácticas hace falta permiso de escritura.
- **No aparece el issue «Empieza aquí».** Pestaña **Actions** → **Primeros pasos** → **Run workflow**.
- **Una skill nueva no sale en el desplegable.** Recarga la página del formulario. Si la subiste a mano, el nombre de su carpeta tiene que ir en minúsculas, con números y guiones.
- **Los formularios no guardan.** Si la rama principal está protegida, permite que `github-actions[bot]` haga push.
