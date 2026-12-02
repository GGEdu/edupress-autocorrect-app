---
layout: doc
title: "5. Revisa las notas"
description: Quinto paso del uso - el issue de resultados, el comentario de cada alumno y el CSV para Excel.
sidebar: true
outline: [2, 3]
aside: true
---

# 5. Revisa las notas

**Dónde:** en un issue nuevo, **«Corrección: `<práctica>` (N entrega(s))»**, que aparece tras cada subida.

## El issue de resultados

El cuerpo del issue es la tabla de la clase:

| Alumno | Nota | Alertas |
|---|---|---|
| A07 | 7,5 / 10 | 1 |
| A08 | 9 / 10 | |
| A09 | — | Error: A09.zip no es un ZIP válido o está protegido (BadZipFile) |

Debajo, **un comentario por alumno** con su corrección:

- **la nota por criterio**, con la *evidencia* (el trozo de la entrega en el que se basa) y la *justificación*;
- **el comentario para el alumno**, listo para copiar;
- **las alertas para ti**: dudas de la IA, entregas que intentan influir en la nota, o una nota que no cuadraba y se ha corregido.

La nota es siempre la suma de los criterios. Si la IA da otra cifra, se publica la suma y se avisa en las alertas.

## Revisa antes de poner la nota

La corrección es una propuesta. Mira primero las entregas con alertas y las que tengan notas extremas, y comprueba que la evidencia de cada criterio dice lo que dice la justificación.

## Las notas en Excel

1. En el issue, abre el enlace **registro**. También está en la pestaña **Actions**, ejecución «Corregir entregas subidas».
2. Al final de la página, en **Artifacts**, descarga **notas**.
3. Dentro está `notas.csv`, listo para Excel en español: separado por `;`, con coma decimal y con las tildes bien. Columnas: alumno, nota, nota máxima, alertas y error.

El CSV se guarda 30 días.

## Volver a corregir una práctica entera

Por ejemplo, tras cambiar la rúbrica en el [paso 3](./3-practica): pestaña **Actions** → **Corregir entregas subidas** → **Run workflow**, escribe el nombre de la práctica y pulsa **Run workflow**. Llega un issue nuevo con todas las entregas corregidas otra vez.
