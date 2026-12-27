---
layout: doc
title: "4. Sube las entregas"
description: Cuarto paso del uso - subir los trabajos del alumnado a la carpeta de la práctica para que se corrijan solos.
sidebar: true
outline: [2, 3]
aside: true
---

# 4. Sube las entregas

Las entregas se suben a la carpeta de la práctica, con el enlace que te dio el [paso 3](./3-practica). Cada subida se corrige sola.

## Paso a paso

1. Abre el enlace del comentario de la práctica. También se llega desde la pestaña **Code** → `practicas/<nombre>/entregas/` → **Add file → Upload files**.
2. Nombra cada entrega con un código de alumno (`A07`), nunca con su nombre, y quita los datos personales de dentro: el texto se envía al proveedor de IA y el fichero se queda en el historial del repo.
3. Arrastra las entregas a la página.
4. Pulsa **Commit changes**.
5. Espera unos minutos: llega un issue nuevo con las notas. Lo verás en el [paso 5](./5-notas). Mientras tanto, la pestaña **Actions** enseña «Corregir entregas subidas» en marcha.

## Qué puedes subir

El nombre del fichero, de la carpeta o del ZIP es el alumno en las notas.

| Si la entrega es… | Súbela como | Alumno |
|---|---|---|
| Un solo fichero | `A07.php`, `A08.pdf` | `A07`, `A08` |
| Varios ficheros | Una carpeta por alumno: `A09/` | `A09` |
| Un proyecto entero | Un ZIP por alumno: `A10.zip` | `A10` |

**Un ZIP es siempre de un solo alumno**, tenga dentro las carpetas que tenga: un proyecto Laravel completo cuenta como una entrega. El alumno se llama como el ZIP, no como la carpeta de dentro. Para varios alumnos, sube un ZIP por alumno; puedes arrastrarlos todos a la vez.

Se lee el texto de:

- código, Markdown y texto plano;
- PDF con texto;
- Word (`.docx`) y OpenDocument (`.odt`).

Las imágenes y los PDF escaneados no se leen. Si la entrega trae más ficheros, se corrige con los demás y una alerta dice cuáles faltan. Si no trae nada que se pueda leer, sale como error y no se le pone nota.

## Límites

- **60.000 caracteres por alumno.** Es lo que le llega a la IA. Si la entrega es más larga, una alerta dice qué ficheros se han quedado fuera: sube solo las carpetas que se corrigen.
- **Dependencias y ficheros generados.** `vendor/`, `node_modules/`, `.git/` y los ficheros de bloqueo (`composer.lock`, `package-lock.json`…) no se incluyen.
- **20 documentos PDF o Word, 3.000 ficheros y 200 MB descomprimidos por alumno.** Quien se pasa de ficheros o de tamaño sale con error; los demás se corrigen.
- **25 MB por fichero** en la página de subida de GitHub.

## Casos que conviene saber

- **Dos ficheros con el mismo nombre de alumno** (`A07.php` y `A07.pdf`) se corrigen juntos, como una sola entrega, también si los subes en días distintos. Si `A07.zip` sustituye a `A07.php`, borra antes el viejo.
- **Si subes una versión nueva de una entrega**, se vuelve a corregir. Subir el mismo fichero sin cambios no hace nada: para repetir la corrección, mira [Volver a corregir](./problemas#volver-a-corregir).
- **Un ZIP dañado o con contraseña** da error solo a su alumno; los demás se corrigen.
- **Velocidad:** se corrigen 4 entregas a la vez. A los 80 minutos no se empiezan más: se publican las que ya están y las demás salen con error.
