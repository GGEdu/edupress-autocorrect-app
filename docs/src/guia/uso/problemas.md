---
layout: doc
title: Si algo falla
description: Los avisos de error más habituales y qué hacer con cada uno.
sidebar: true
outline: [2, 3]
aside: true
---

# Si algo falla

Cuando algo no sale, la app avisa: en el propio issue si usaste un formulario, o con un issue nuevo **«Fallo al corregir entregas»** si subiste entregas. El aviso explica el motivo y enlaza al **registro** de la ejecución, donde está el detalle.

| El aviso dice | Qué hacer |
|---|---|
| Falta la clave de IA | Crea el secreto `IA_CLAVE` ([paso 2 de la instalación](../instalacion/2-clave)) |
| El proveedor rechaza la clave (HTTP 401 o 403) | La clave está mal copiada o caducada: crea otra y reemplaza `IA_CLAVE` |
| El proveedor no encuentra el modelo (HTTP 404) | Revisa `IA_URL` e `IA_MODELO` ([proveedores](../instalacion/4-proveedor)) |
| El proveedor ha limitado las peticiones (HTTP 429) | Se acabó la cuota gratuita o hay demasiadas seguidas. Espera, cambia de modelo o baja `IA_PARALELO` ([ajustes](../instalacion/4-proveedor#ajustes)) |
| No se pudo hablar con … TimeoutError | El modelo tardó más de 5 minutos en responder en los tres intentos: la capa gratuita va lenta. Vuelve a corregir más tarde (en una práctica, *Actions → Corregir entregas subidas → Run workflow*) o usa otro modelo |
| La respuesta del modelo se ha cortado a medias | El modelo llegó a su límite de longitud, a menudo por razonar mucho antes de contestar. Vuelve a corregir o usa otro modelo en `IA_MODELO` |
| Faltan apartados del formulario | Vuelve a crear el issue con todos los campos obligatorios |
| No existe la skill o el agente | Créalo antes con su formulario ([paso 1](./1-skills), [paso 2](./2-agente)) |
| Tiene N agentes y el tope es M | Quita agentes con «Nueva práctica» (mismo nombre) o sube la variable `IA_AGENTES_MAX` ([ajustes](../instalacion/4-proveedor#ajustes)) |
| No sirve como nombre | Usa letras, números y guiones |
| La práctica no está completa | Falta el enunciado, la solución o la rúbrica en `practicas/<nombre>/`. Vuelve a enviar «Nueva práctica» |
| No es un ZIP válido o está protegido | Vuelve a comprimir la entrega sin contraseña y súbela de nuevo |
| No se ha podido hacer push | Otra operación coincidió. Vuelve a crear el issue |

## Otros casos

- **No llega nada tras crear un issue.** Comprueba en la pestaña **Actions** que la ejecución ha empezado. Solo cuentan los issues de personas con acceso al repo, y para guardar skills, agentes o prácticas hace falta permiso de escritura.
- **No aparece el issue «Empieza aquí».** Pestaña **Actions** → **Primeros pasos** → **Run workflow**.
- **Una skill nueva no sale en el desplegable.** Recarga la página del formulario. Si la subiste a mano, el nombre de su carpeta tiene que ir en minúsculas, con números y guiones.
- **Los formularios no guardan.** Si la rama principal está protegida, permite que `github-actions[bot]` haga push.
