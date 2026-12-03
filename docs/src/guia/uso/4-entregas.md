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

## Antes de subir: nombra cada entrega con un seudónimo

El nombre del fichero, de la carpeta o del ZIP es lo que aparece como alumno en las notas. Usa un código (`A07`), nunca el nombre real, y quita los datos personales de dentro: portada, correo, DNI. Las descargas de Moodle traen el nombre del alumno; renómbralas antes de subirlas. Tu fork es público: lo que subas lo puede ver cualquiera.

## Paso a paso

1. Abre el enlace del comentario de la práctica. En tu fork también se llega desde la pestaña **Code** → `practicas/<nombre>/entregas/` → **Add file → Upload files**.
2. Arrastra las entregas a la página.
3. Pulsa **Commit changes**.
4. Espera unos minutos: llega un issue nuevo con las notas. Lo verás en el [paso 5](./5-notas).

## Qué puedes subir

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

Las imágenes y los PDF escaneados no se leen. GitHub admite hasta 25 MB por fichero en la página de subida.

## Casos que conviene saber

- **Dos ficheros con el mismo nombre de alumno** (`A07.php` y `A07.pdf`) se corrigen juntos, como una sola entrega.
- **Si vuelves a subir una entrega**, se vuelve a corregir. Solo se corrige lo que entra nuevo o cambia en cada subida.
- **Un ZIP dañado o con contraseña** da error solo a su alumno; los demás se corrigen.
- **Velocidad:** se corrigen 4 entregas a la vez.
