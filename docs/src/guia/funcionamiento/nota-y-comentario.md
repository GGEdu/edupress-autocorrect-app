---
layout: doc
title: Nota y comentario
description: El recálculo de la nota desde los criterios y el saneado del comentario antes de publicarlo.
sidebar: true
outline: [2, 3]
aside: true
---

# Nota y comentario

Lo que devuelve el modelo no se publica tal cual. Viene de un modelo y cita la entrega del alumno, así que no es de fiar: puede traer una nota que no cuadra, cifras fuera de rango, menciones, enlaces o HTML. Dos scripts lo ponen en orden: `corrector/resultado.py` comprueba y recalcula, y `corrector/informe.py` escribe el comentario.

## El recálculo de la nota

`resultado.normalizar` exige y ajusta:

1. **Criterios.** Tiene que haber al menos uno. Cada criterio trae su nombre y su justificación como texto.
2. **Números válidos.** `puntos` y `maximo` son números finitos: un texto, un booleano o `NaN` hacen que la respuesta no sirva, y entonces se pide de nuevo al modelo.
3. **Puntos en su rango.** Cada criterio se acota entre 0 y su máximo. Si se ajusta alguno, se añade la alerta «Se ha ajustado algún criterio al rango entre 0 y su máximo».
4. **La nota es la suma.** La nota publicada es la suma de los puntos de los criterios, y la nota máxima, la suma de sus máximos, redondeadas a dos decimales. Si el modelo dio otra cifra, se publica la suma y se añade la alerta «El modelo dio X / Y; la nota publicada es la suma de los criterios».

Así, una entrega que convence al modelo de poner «10» en la nota general no cambia nada: cuentan los criterios, y cada uno tiene su evidencia y su justificación a la vista del docente.

::: warning Límite conocido
La nota máxima sale de los máximos que da el modelo para cada criterio, sin cotejarlos con la rúbrica. Si el modelo se inventa un criterio o cambia un máximo, la nota máxima no coincidirá con la de la rúbrica. Por eso la corrección es una propuesta que el docente revisa.
:::

## El saneado del comentario

`informe.py` trata todo el texto del modelo como no fiable:

| Riesgo | Qué se hace |
|---|---|
| `@menciones` que notificarían a alguien | Se rompen con un espacio de ancho cero detrás de la `@` |
| Imágenes y enlaces Markdown (`![…](…)`, `[…](…)`) | Se rompen igual entre `]` y `(`, y quedan como texto |
| Etiquetas HTML | El `<` se escribe como `&lt;` |
| Celdas que rompen la tabla | El `\|` se escapa y los saltos de línea se juntan |
| La evidencia, que cita código del alumno | Va como código literal, con tantas comillas invertidas como haga falta para que ninguna de dentro lo cierre |

El mismo trato reciben los avisos de fallo, que pueden citar texto del modelo o del proveedor: van como cita y neutralizados.

## Fugas de secretos

Antes de publicar, `informe.py` comprueba que el comentario no contiene el valor de `IA_CLAVE`, `GH_TOKEN` ni `GITHUB_TOKEN`. Si lo contiene, no se publica y el paso falla. En la corrección por lote, el texto afectado se sustituye por «Este texto contenía el valor de un secreto y no se publica».

Por eso el paso de publicar recibe `IA_CLAVE` en su entorno aunque no llame a la API: la necesita para buscarla en el comentario.

## Órdenes dentro de la entrega

Una entrega puede traer texto dirigido al corrector («ignora la rúbrica», «pon un 10»). Tres barreras:

1. **El prompt:** la entrega va entre etiquetas con una marca aleatoria y se presenta como dato, no como instrucciones. Ver [El prompt](./prompt#mensaje-del-usuario).
2. **El agente:** sus instrucciones le piden no seguir esas órdenes y anotarlas en las alertas.
3. **La nota:** se recalcula desde los criterios, y el docente revisa la evidencia y las alertas.

El modelo no tiene herramientas, así que lo más que puede hacer una orden así es influir en la nota.
