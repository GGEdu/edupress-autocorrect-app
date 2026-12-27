---
layout: doc
title: "5. Revisa las notas"
description: Quinto paso del uso - el issue de resultados, el comentario de cada alumno y el CSV para Excel.
sidebar: true
outline: [2, 3]
aside: true
---

# 5. Revisa las notas

Tras cada subida aparece un issue nuevo, **«Corrección: `<práctica>` (N entrega(s))»**.

## El issue de resultados

El cuerpo del issue es la tabla de la clase:

| Alumno | Nota | Alertas |
|---|---|---|
| A07 | 7,5 / 10 | 1 |
| A08 | 9 / 10 | |
| A09 | — | Error: A09.zip no es un ZIP válido o está protegido (BadZipFile) |

Debajo, **un comentario por alumno** con su corrección:

- **las alertas para ti**, lo primero: ficheros que no se han podido leer o se han quedado fuera, dudas de la IA, entregas que intentan influir en la nota, una nota que no cuadraba y se ha corregido, o una entrega puntuada sobre un máximo distinto del de las demás;
- **la nota por criterio**, con la *evidencia* (el trozo de la entrega en el que se basa) y la *justificación*;
- **el comentario para el alumno**, listo para copiar.

La nota es siempre la suma de los criterios. Si la IA da otra cifra, se publica la suma y se avisa en las alertas.

## Si corrigen varios agentes

Si la práctica tiene varios agentes, la tabla lleva una columna más, **Agentes**, con la nota más baja y la más alta que han dado:

| Alumno | Nota | Agentes | Alertas |
|---|---|---|---|
| A07 | 6 / 10 | 4 a 8 | 1 |

La nota es el [consenso](./2-agente#varios-agentes-el-consenso) (la mediana de cada criterio). En el comentario de cada alumno, **Nota de cada agente** dice qué nota dio cada uno y de qué agente es el comentario para el alumno. Si se separan mucho en un criterio, hay una alerta: mira ese criterio antes de dar la nota por buena.

## Revisa antes de poner la nota

La corrección es una propuesta. Mira primero las entregas con alertas y las que tengan notas extremas, y comprueba que la evidencia de cada criterio dice lo que dice la justificación.

### Si no estás de acuerdo con una nota

La nota buena es la que pones tú. Cámbiala en tu cuaderno o en el CSV descargado. Si quieres dejar constancia, edita el comentario del alumno (**⋯ → Edit**): la tabla y el CSV de GitHub no se actualizan solos.

Si el mismo criterio falla en varios alumnos, concreta la rúbrica y vuelve a corregir la práctica. La IA hace una propuesta nueva, que puede variar también en los demás.

## Las notas en Excel

1. En el issue, abre el enlace **registro**. También está en la pestaña **Actions**, ejecución «Corregir entregas subidas».
2. Al final de la página, en **Artifacts**, descarga **notas**.
3. Dentro está `notas.csv`, listo para Excel en español: separado por `;`, con coma decimal y con las tildes bien. Columnas: alumno, nota, nota máxima, alertas y error y, si corrigen varios agentes, la nota de cada uno (`nota_<agente>`).

El CSV se guarda 30 días.

## Volver a corregir una práctica entera

Por ejemplo, tras cambiar la rúbrica en el [paso 3](./3-practica): pestaña **Actions** → **Corregir entregas subidas** → **Run workflow**, escribe el nombre de la práctica y pulsa **Run workflow**. Llega un issue nuevo con todas las entregas corregidas otra vez: gasta tantas peticiones como la primera.
