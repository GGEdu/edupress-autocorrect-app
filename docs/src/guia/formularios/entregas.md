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
| Un ZIP por alumno, con los ficheros sueltos o dentro de una carpeta | `A09.zip` | El ZIP o su carpeta raíz: `A09` |
| Un ZIP con varias entregas, una carpeta o un ZIP por alumno dentro (como la descarga de Moodle) | `lote.zip` | Cada carpeta o ZIP de dentro |

El nombre del fichero o de la carpeta es lo que aparece como alumno. Usa seudónimos: los ZIP de Moodle traen el nombre del alumno y hay que renombrarlos.

## La regla del ZIP

Dentro de un ZIP:

- **Si hay dos o más carpetas o ZIP**, cada uno es un alumno, y cada fichero suelto que haya junto a ellos también.
- **Si no**, el ZIP entero es la entrega de un solo alumno. Se llama como la carpeta raíz si todo va dentro de una (`A09/…`), o como el ZIP (`A09.zip`).

Las carpetas que envuelven todo el contenido se quitan antes de aplicar la regla. Un `lote.zip` que solo contiene `DAW1/` con las carpetas de los alumnos dentro se lee igual que si las carpetas estuvieran en la raíz.

```
entregas/
├── A07.php              → A07
├── A08/                 → A08, con todos sus ficheros
│   ├── index.php
│   └── memoria.pdf
├── A09.zip              → A09: dentro solo hay una carpeta, es un alumno
└── lote.zip             → un alumno por cada carpeta o ZIP de dentro
    └── DAW1/            (envoltorio: se quita)
        ├── A10/         → A10
        ├── A11/         → A11
        └── A12.zip      → A12
```

Para que un ZIP cuente como varias entregas tiene que haber al menos dos carpetas o ZIP dentro.

::: warning Proyectos con varias carpetas
La regla mira la raíz del ZIP, quitados los envoltorios. Un ZIP de un solo alumno cuyo proyecto tiene dos o más carpetas en la raíz (`src/` y `docs/`, o un proyecto Laravel con `app/`, `routes/`…) se toma como varias entregas, una por carpeta. Para esas entregas:

- sube la carpeta del alumno (`A09/`) en lugar del ZIP, o
- mete los ZIP de los alumnos dentro de un ZIP de lote: cada ZIP de dentro es un alumno, tenga la estructura que tenga.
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
- **Topes por subida:** 200 MB descomprimidos y 3.000 ficheros, sumando los ZIP de dentro de otros ZIP.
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
