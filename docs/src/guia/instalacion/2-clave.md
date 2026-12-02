---
layout: doc
title: "2. Pon la clave de IA"
description: Segundo paso de la instalación - una clave gratuita de NVIDIA guardada como secreto del repo.
sidebar: true
outline: [2, 3]
aside: true
---

# 2. Pon la clave de IA

- **Necesitas:** el issue «Empieza aquí» de tu copia abierto.
- **Tiempo:** cinco minutos.

La corrección la hace un modelo de IA de un proveedor externo. Por defecto, NVIDIA, que tiene una capa gratuita. Necesitas una clave suya, guardada en tu repo como **secreto**.

## Consigue la clave

1. Entra en [build.nvidia.com](https://build.nvidia.com/) e inicia sesión o crea una cuenta.
2. Pulsa **Get API Key**.
3. Copia la clave. Empieza por `nvapi-`.

## Guárdala en tu repo

1. En el issue «Empieza aquí», abre el enlace **la página de secretos de este repo**. También se llega por *Settings → Secrets and variables → Actions → New repository secret*.
2. En **Name** escribe `IA_CLAVE`, tal cual.
3. En **Secret** pega la clave.
4. Pulsa **Add secret**.

::: danger La clave va solo ahí
Nunca la pegues en un issue ni en un comentario: los issues los ve todo el que tiene acceso al repo, llegan en las notificaciones y guardan el historial de ediciones. En la página de secretos queda cifrada y nadie puede volver a leerla, ni siquiera tú. Si la pierdes, crea otra y reemplázala.
:::

Siguiente: comprobar que todo funciona con una corrección de prueba.
