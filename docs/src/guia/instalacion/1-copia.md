---
layout: doc
title: "1. Crea tu copia del repo"
description: Primer paso de la instalación - tu copia privada del repo, desde la web de GitHub.
sidebar: true
outline: [2, 3]
aside: true
---

# 1. Crea tu copia del repo

- **Necesitas:** una cuenta de GitHub y acceso al repo original de EduPress Autocorrect.
- **Tiempo:** dos minutos.

Todo lo que corrijas quedará en tu copia: las prácticas, las entregas y las notas. Por eso tiene que ser **privada**.

## Paso a paso

1. Abre el repo original en GitHub.
2. Pulsa el botón verde **Use this template** y elige **Create a new repository**.
3. Ponle un nombre, por ejemplo `correccion-daw1`.
4. Marca **Private**.
5. Pulsa **Create repository**.

::: tip Si no ves el botón «Use this template»
El botón solo aparece si el repo original está marcado como plantilla y tienes acceso a él. Pide al propietario que te invite o que lo marque como plantilla.
:::

## Comprueba que ha ido bien

En un minuto aparece en la pestaña **Issues** de tu copia un issue llamado **«Empieza aquí: configura la corrección»**. Es la guía de los dos pasos siguientes, con enlaces que llevan directamente a las páginas de tu repo.

Si no aparece en un par de minutos: pestaña **Actions** → **Primeros pasos** → **Run workflow**.

::: info Si proteges la rama principal
Los formularios guardan las skills y las prácticas en el repo. Si activas una protección de rama que impida los pushes, permite que `github-actions[bot]` haga push o no podrán guardar.
:::
