---
layout: doc
title: Empieza aquí
description: El issue que abre la app la primera vez, con los pasos de configuración y enlaces directos al repo.
sidebar: true
outline: [2, 3]
aside: true
---

# El issue «Empieza aquí»

- **Cuándo:** la primera vez, justo después de crear la copia privada del repo.
- **Qué hace:** explica la configuración con enlaces que llevan directamente a las páginas de tu repo.

No es un formulario que rellenes: lo abre solo el workflow «Primeros pasos» (`.github/workflows/primeros-pasos.yml`), con el título «Empieza aquí: configura la corrección».

## Cuándo aparece

El workflow corre en cada push a la rama principal, también en el primer commit de un repo creado con «Use this template». Antes de abrir el issue busca uno con el mismo título, abierto o cerrado, y si lo encuentra no hace nada. Así sale una sola vez.

Si no aparece en un par de minutos: *Actions → Primeros pasos → Run workflow*.

## Qué contiene

Lo escribe `corrector/bienvenida.py` con la dirección de tu repo:

1. **Consigue una clave gratuita** en build.nvidia.com.
2. **Guárdala en tu repo:** un enlace a la página de nuevo secreto (`/settings/secrets/actions/new`) y qué escribir en cada campo.
3. **Prueba con el ejemplo:** un enlace al formulario «Nueva corrección» con el alumno, el enunciado, la solución, la rúbrica y la entrega del ejemplo de `ejemplos/primo/` ya escritos. El agente se queda en `corrector`, el valor por defecto. GitHub rellena un formulario desde la URL con el `id` de cada campo (`?template=correccion.yml&alumno=A99&…`).
4. **Y después:** enlaces a los demás formularios y a la página de variables, para cambiar de proveedor.

Cierra el issue cuando hayas terminado. No vuelve a abrirse.

## Por qué la clave no se pide en un formulario

Lo que se escribe en un issue lo ve todo el que tiene acceso al repo, llega en las notificaciones y queda en el historial de ediciones. Además, el token de los workflows (`GITHUB_TOKEN`) no tiene permiso para crear secretos. Por eso el issue lleva a la página de secretos de GitHub, que guarda la clave cifrada.

Los mensajes de error de la corrección siguen la misma idea: si falta la clave o el proveedor la rechaza, el comentario enlaza a la página donde se crea o se cambia `IA_CLAVE`.
