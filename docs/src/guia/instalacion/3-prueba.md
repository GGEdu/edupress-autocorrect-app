---
layout: doc
title: "3. Haz una corrección de prueba"
description: Tercer paso de la instalación - corregir el ejemplo que trae el repo para comprobar que todo funciona.
sidebar: true
outline: [2, 3]
aside: true
---

# 3. Haz una corrección de prueba

El repo trae un ejemplo completo, [`ejemplos/primo`](https://github.com/GGEdu/edupress-autocorrect-app/tree/main/ejemplos/primo): una práctica de PHP (una función que dice si un número es primo) con su enunciado, su solución, su rúbrica y la entrega de un alumno ficticio, `A99`.

## Paso a paso

1. En el issue «Empieza aquí», abre el enlace **este formulario, ya relleno con un ejemplo**. Se abre el formulario «Nueva corrección» con todos los textos escritos.
2. Pulsa **Create**.
3. El issue recibe la reacción 👀: la corrección está en marcha.
4. En unos minutos aparece un comentario con la nota.

## Qué tienes que ver

Un comentario como este:

> **Corrección de A99: 7,5 / 10**
>
> **Alertas para el docente**, si las hay
>
> | Criterio | Puntos | Evidencia | Justificación |
> |---|---|---|---|
> | Funciona con números primos y compuestos | 4 / 4 | `for ($i = 2; …)` | Prueba los divisores… |
> | Trata bien 0, 1 y los negativos | 1,5 / 3 | `if ($n <= 0) …` | Con 1 devuelve true… |
> | … | | | |
>
> **Comentario para el alumno**

Las cifras dependen del modelo; lo importante es que llegue el comentario.

## Si llega un aviso de error

El comentario explica el motivo y enlaza al registro de la ejecución. Los más habituales:

| El aviso dice | Qué hacer |
|---|---|
| Falta la clave de IA | Repite el [paso 2](./2-clave): el nombre tiene que ser exactamente `IA_CLAVE` |
| El proveedor rechaza la clave | La clave está mal copiada o caducada. Crea otra y reemplaza el secreto |
| El proveedor ha limitado las peticiones (HTTP 429) | Espera unos minutos y vuelve a probar |
| No se pudo hablar con … TimeoutError | El modelo tardó más de 5 minutos en responder, tres veces seguidas. Vuelve a probar más tarde o usa otro modelo ([paso 4](./4-proveedor)) |

Para volver a probar, crea el issue de nuevo desde el mismo enlace.

## Listo

Cierra el issue «Empieza aquí». La instalación ha terminado: sigue con [el recorrido de uso](../uso/). Si prefieres otro proveedor de IA, antes mira el [paso 4](./4-proveedor).
