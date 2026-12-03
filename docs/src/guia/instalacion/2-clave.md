---
layout: doc
title: "2. Pon la clave de IA"
description: Segundo paso de la instalación - una clave gratuita de NVIDIA guardada como secreto del fork.
sidebar: true
outline: [2, 3]
aside: true
---

# 2. Pon la clave de IA

La corrección la hace un modelo de IA de un proveedor externo; por defecto, NVIDIA, que tiene una capa gratuita. Su clave se guarda en tu fork como **secreto**.

## Consigue la clave

1. Abre [la página de claves de NVIDIA](https://build.nvidia.com/settings/api-keys) e inicia sesión o crea una cuenta.
2. Genera una clave y cópiala. Empieza por `nvapi-`.

## Guárdala en tu fork

1. En el issue «Empieza aquí», abre el enlace **la página de secretos de este repo**. En tu fork está en *Settings → Secrets and variables → Actions → New repository secret*.
2. En **Name** escribe `IA_CLAVE`, tal cual.
3. En **Secret** pega la clave.
4. Pulsa **Add secret**.

::: danger La clave va solo ahí
Nunca la pegues en un issue ni en un comentario: tu fork es público, los issues llegan en las notificaciones y guardan el historial de ediciones. En la página de secretos queda cifrada y nadie puede volver a leerla, ni siquiera tú. Si la pierdes, crea otra y reemplázala.
:::

Siguiente: [la corrección de prueba](./3-prueba).
