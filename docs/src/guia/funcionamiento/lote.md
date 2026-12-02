---
layout: doc
title: Entregas por lote
description: Del push a la carpeta de entregas al issue de resultados, con la lectura segura de ZIP y PDF y la corrección en paralelo.
sidebar: true
outline: [2, 3]
aside: true
---

# Entregas por lote

Cuando se suben entregas a `practicas/<práctica>/entregas/`, el workflow «Corregir entregas subidas» (`.github/workflows/corregir-entregas.yml`) las corrige por alumno y publica un issue por práctica. El trabajo lo hace `corrector/corregir_entregas.py` con `entregas.py` y `ficheros.py`.

```mermaid
flowchart TB
    P["Push a entregas/"] --> D["git diff del push"]
    D --> K["Elementos tocados"]
    K --> X["Entregas por alumno"]
    X --> T["Texto de cada fichero"]
    T --> C["Corrección en paralelo"]
    C --> I["Issue por práctica"]
    C --> A["Artefacto notas.csv"]
```

## Qué se corrige en cada push

- **Push normal:** `git diff --name-only --diff-filter=AM` entre el commit anterior y el nuevo. Solo cuentan los ficheros añadidos o modificados; los borrados no se corrigen.
- **Primer push de la rama:** todos los ficheros de `practicas/`.
- **Force-push** (el commit anterior ya no existe): los ficheros del último commit.
- **A mano** (*Run workflow* con el nombre de la práctica): todas sus entregas.

De cada ruta se toma la práctica y el primer elemento dentro de `entregas/`: el fichero, la carpeta o el ZIP de ese alumno. Si cambia `A08/index.php`, se vuelve a corregir toda la carpeta `A08/`.

Solo corre en la rama principal, salvo cuando se lanza a mano.

## Agrupar por alumno

`entregas.py` convierte cada elemento (un fichero, una carpeta o un ZIP) en la entrega de un alumno, según la [regla del ZIP](../formularios/entregas#la-regla-del-zip), y después junta las del mismo alumno (`A07.php` y `A07.pdf`).

Lo que sube un alumno no es de fiar, así que la lectura tiene topes y cautelas:

- **Los ZIP se leen en memoria.** Nada de lo que traen se escribe en disco. Las rutas absolutas y las que contienen `..` se ignoran.
- **Un tope común por subida:** 200 MB descomprimidos y 3.000 ficheros, sumando todos los ficheros, carpetas y ZIP de la subida. Si se supera, esa práctica no se corrige y se avisa.
- **Enlaces simbólicos ignorados**, tanto en el repo como dentro de los ZIP.
- **Un ZIP dañado o protegido** da error solo a su alumno.
- **Texto recortado** a 60.000 caracteres por entrega, con aviso. Al unir dos entregas del mismo alumno, el total se recorta sin aviso.

## Sacar el texto

`ficheros.py` decide por la extensión y el contenido:

- **PDF:** `pdftotext`, que el workflow instala si falta (paquete `poppler-utils`). Se ejecuta sin el entorno del runner, solo con `PATH` y `LANG`: no necesita ver `IA_CLAVE` ni `GH_TOKEN`. Si está `prlimit`, con topes de 1 GB de memoria y 60 segundos de CPU, porque el PDF lo sube un alumno. Límite de 120 segundos.
- **Word y OpenDocument:** son ZIP con XML dentro. Se lee `word/document.xml` o `content.xml`, hasta 20 MB, y se saca el texto de los párrafos.
- **Binarios** (imágenes, audio, vídeo, ejecutables, ZIP, bases de datos) o ficheros con bytes nulos: no se leen y la entrega lo indica.
- **Lo demás:** texto en UTF-8, o en Latin-1 si no lo es.

## Corregir en paralelo

Cada alumno se corrige con `corregir.py`, igual que una [Nueva corrección](../formularios/correccion), en un directorio temporal con los documentos de la práctica y su entrega. Van `IA_PARALELO` a la vez (4 por defecto) con un `ThreadPoolExecutor`. El error de un alumno se anota en su fila y no para a los demás.

## Publicar

Por cada práctica quedan `titulo.txt`, `resumen.md` (cuerpo del issue), `alumnos/*.md` (un comentario por alumno), `notas.csv` y `resultados.json`. Antes de escribirlos se comprueba que ninguno contiene el valor de un secreto.

GitHub limita cuántos issues y comentarios se publican por minuto. El workflow reintenta cada publicación tras 30 y 90 segundos, espera 2 segundos entre comentarios y, si uno no sale, sigue con los demás y lo anota. Al final:

1. Sube el artefacto «notas» (`notas.csv` y `resultados.json` de cada práctica) con 30 días de retención. Se sube aunque haya fallos.
2. Si hubo errores (una práctica incompleta, un comentario que no salió), el trabajo falla y abre un issue «Fallo al corregir entregas» con el motivo y el enlace al registro.

## Sin grupo de concurrencia

Dos subidas seguidas lanzan dos ejecuciones a la vez. No hay grupo de concurrencia, porque GitHub solo deja una ejecución en espera por grupo y cancela la anterior: se quedarían entregas sin corregir. Si dos subidas coinciden, los reintentos de `ia.py` absorben los límites del proveedor. Ver [Decisiones](../decisiones/#sin-grupos-de-concurrencia).

El trabajo tiene un límite de 45 minutos.
