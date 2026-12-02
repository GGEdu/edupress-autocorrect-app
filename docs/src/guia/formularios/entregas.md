---
layout: doc
title: Subir entregas
description: Cómo subir las entregas de una práctica (ficheros, carpetas, PDF, Word, OpenDocument o ZIP), la regla del ZIP y qué se devuelve.
sidebar: true
outline: [2, 3]
aside: true
---

# Subir entregas

- **Cuándo:** después de crear la práctica con [Nueva práctica](./practica).
- **Dónde:** en `practicas/<práctica>/entregas/`, desde la página de subida de GitHub (el comentario de la práctica trae el enlace) o con *Add file → Upload files* dentro de esa carpeta.
- **Workflow:** «Corregir entregas subidas» (`corregir-entregas.yml`), que se lanza con cada push a esa carpeta.
- **Devuelve:** un issue por práctica con la tabla de notas y un comentario por alumno, y `notas.csv` como artefacto de la ejecución.

## Cómo subir

Arrastra las entregas a la página de subida y pulsa **Commit changes**. GitHub admite hasta 25 MB por fichero en esa página. En unos minutos aparece el issue de resultados.

| Formato | Ejemplo | Alumno |
|---|---|---|
| Un fichero por alumno | `A07.php`, `A08.pdf` | El nombre sin la extensión: `A07` |
| Una carpeta por alumno, si la entrega tiene varios ficheros | `A08/index.php`, `A08/memoria.pdf` | La carpeta: `A08` |
| Un ZIP por alumno, con su práctica completa | `A09.zip` | El nombre del ZIP: `A09` |

El nombre del fichero, de la carpeta o del ZIP es lo que aparece como alumno. Usa seudónimos: las descargas de Moodle traen el nombre del alumno y hay que renombrarlas.

## La regla del ZIP

Un ZIP es la práctica completa de **un solo alumno**, tenga dentro las carpetas que tenga: `src/` y `docs/`, o un proyecto Laravel con `app/`, `routes/` y `artisan`. Nunca se reparte entre varios alumnos. Para corregir a varios, sube un ZIP por alumno, todos en la misma subida o en varias.

- **El alumno se llama como el ZIP.** `A09.zip` es `A09`. Si el alumno lo metió todo en una carpeta con su nombre o el del proyecto (`garcia_p3/`), esa carpeta no cuenta: vale el nombre que le das al ZIP.
- **Las carpetas que lo envuelven todo se quitan de las rutas.** En `A09.zip` con `A09/src/index.php`, el fichero se lee como `src/index.php`.
- **Los ZIP que hay dentro no se abren.** Cuentan como un fichero que no se lee: sube el ZIP del alumno tal cual, sin meterlo en otro.

```
entregas/
├── A07.php              → A07
├── A08/                 → A08, con todos sus ficheros
│   ├── index.php
│   └── memoria.pdf
├── A09.zip              → A09, con todo lo de dentro
│   └── A09/             (envoltorio: se quita de las rutas)
│       ├── src/
│       └── docs/
└── A10.zip              → A10, aunque dentro todo vaya en garcia_p3/
```

::: warning Descargas con varios alumnos
Un ZIP con las entregas de varios alumnos, como la descarga de Moodle, se corrige como si fuera de uno solo, con todo junto. Descomprímelo y sube una carpeta o un ZIP por alumno, con su seudónimo como nombre.
:::

## Qué se lee

| Tipo | Cómo |
|---|---|
| Código, Markdown y texto plano | Tal cual (UTF-8, o Latin-1 si no es UTF-8) |
| PDF con texto | Con `pdftotext` |
| Word (`.docx`) y OpenDocument (`.odt`) | El texto de los párrafos |
| Imágenes, PDF escaneados, ejecutables | No se leen. La entrega lo indica y el modelo lo ve |

Cada fichero va al modelo con su ruta como encabezado. El texto de una entrega se recorta a 60.000 caracteres, con un aviso al final. Si se unen dos entregas del mismo alumno, el total también se recorta a 60.000, sin aviso.

## Casos particulares

- **Mismo alumno en dos sitios:** `A07.php` y `A07.pdf`, o `A07/` y `A07.zip`, se corrigen juntos como una sola entrega.
- **Volver a subir un fichero:** se vuelve a corregir. Solo se corrige lo que entra nuevo o cambia en cada push.
- **ZIP dañado o protegido con contraseña:** da error solo a su alumno. Los demás se corrigen.
- **Topes por subida:** 200 MB descomprimidos y 3.000 ficheros, sumando todos los ficheros, carpetas y ZIP de la subida.
- **Se ignoran:** enlaces simbólicos y basura del sistema (`.DS_Store`, `__MACOSX`, `Thumbs.db`, `desktop.ini`, ficheros `._*`).
- **Práctica incompleta:** si falta el enunciado, la solución o la rúbrica, esa práctica no se corrige y se abre un issue «Fallo al corregir entregas». Las demás prácticas del mismo push sí se corrigen.

## Resultados

**Un issue por práctica**, titulado «Corrección: `<práctica>` (N entrega(s))», con una tabla:

| Alumno | Nota | Alertas |
|---|---|---|
| A07 | 7,5 / 10 | 1 |
| A08 | 9 / 10 | |
| A09 | — | Error: A09.zip no es un ZIP válido o está protegido (BadZipFile) |

**Un comentario por alumno** en ese issue, igual que el de [Nueva corrección](./correccion#el-comentario), con la lista de ficheros leídos (hasta 20).

**`notas.csv`** en el artefacto «notas» del registro de la ejecución, junto con `resultados.json`. Se guarda 30 días. Está pensado para Excel en español:

- separado por `;` y con coma decimal;
- en UTF-8 con BOM, para que Excel lea bien las tildes;
- columnas `alumno;nota;nota_maxima;alertas;error`;
- una celda que empieza por `=`, `+`, `-` o `@` lleva un apóstrofo delante, para que Excel no la ejecute como fórmula.

## Volver a corregir una práctica entera

*Actions → Corregir entregas subidas → Run workflow*, con el nombre de la carpeta de la práctica. Corrige todas sus entregas otra vez y abre un issue nuevo.

## Velocidad

Por defecto se corrigen 4 entregas a la vez. La variable `IA_PARALELO` lo cambia: súbela si el proveedor lo aguanta, bájala si responde con HTTP 429. El trabajo tiene un límite de 45 minutos.
