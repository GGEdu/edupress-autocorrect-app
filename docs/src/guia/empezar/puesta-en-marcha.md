---
layout: doc
title: Puesta en marcha
description: La copia privada del repo, la clave de IA y la primera corrección, todo desde la web de GitHub.
sidebar: true
outline: [2, 3]
aside: true
---

# Puesta en marcha

Diez minutos y sin git. Todo se hace desde la web de GitHub.

## 1. La copia privada

En el repo original, pulsa el botón verde **Use this template → Create a new repository** y elige **Private**. Las entregas y las correcciones quedarán en los issues y en el historial de esa copia, que solo ves tú y quien invites.

::: warning El botón «Use this template»
Aparece cuando el repo original está marcado como plantilla (*Settings → General → Template repository*) y tienes acceso a él. Mientras el original sea privado, hace falta que su propietario te invite. Publicarlo como plantilla pública está en la hoja de ruta.
:::

## 2. El issue «Empieza aquí»

En un minuto aparece en *Issues* un issue titulado «Empieza aquí: configura la corrección», con enlaces que llevan directamente a las páginas de tu copia. Lo abre el workflow «Primeros pasos» con el primer commit del repo. Si no aparece, ve a *Actions → Primeros pasos → Run workflow*.

Detalles en [Empieza aquí](../formularios/empieza-aqui).

## 3. La clave de IA

Sigue el issue:

1. Saca una clave gratuita en [build.nvidia.com](https://build.nvidia.com/) con **Get API Key**. Empieza por `nvapi-`.
2. Abre la página de secretos de tu repo (el issue trae el enlace), escribe `IA_CLAVE` en **Name**, pega la clave en **Secret** y pulsa **Add secret**.

La clave va solo ahí. Nunca en un issue ni en un comentario: los issues los ve todo el que tiene acceso al repo, llegan en las notificaciones y guardan el historial de ediciones. En la página de secretos queda cifrada y nadie puede volver a leerla. Si la pierdes, crea otra.

## 4. La primera corrección

El issue trae un enlace al formulario «Nueva corrección» con un ejemplo ya escrito: un programa PHP que dice si un número es primo, con su enunciado, su solución y su rúbrica. Pulsa **Create**. En uno o dos minutos aparece la nota como comentario del issue.

Si algo falla, el comentario explica el motivo y enlaza al registro de la ejecución. Si falta la clave o el proveedor la rechaza, enlaza también a la página donde se crea o se cambia `IA_CLAVE`.

## Después

| Para | Usa |
|---|---|
| Corregir muchas entregas a la vez (ficheros, PDF, Word o un ZIP) | [Nueva práctica](../formularios/practica) y la [subida de entregas](../formularios/entregas) |
| Corregir una entrega pegando el texto | [Nueva corrección](../formularios/correccion) |
| Explicar cómo se corrige un tipo de práctica | [Nueva skill](../formularios/skill) |
| Tener un corrector propio (pocas veces hace falta) | [Nuevo agente](../formularios/agente) |
| Usar otro proveedor de IA | Las variables `IA_URL` e `IA_MODELO`: ver [Proveedores de IA](./proveedores) |

## Rama protegida

Los formularios «Nueva skill», «Nuevo agente» y «Nueva práctica» guardan en el repo con un commit y un push a la rama principal. Si proteges esa rama contra pushes, permite que `github-actions[bot]` haga push o esos formularios no podrán guardar.
