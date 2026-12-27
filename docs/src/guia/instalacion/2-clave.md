---
layout: doc
title: "2. Pon la clave de IA"
description: Segundo paso de la instalación - una clave gratuita de NVIDIA guardada como secreto del repo.
sidebar: true
outline: [2, 3]
aside: true
---

# 2. Pon la clave de IA

La corrección la hace un modelo de IA de un proveedor externo; por defecto, NVIDIA, que tiene una capa gratuita. Su clave se guarda en tu repo como **secreto**: la app puede usarla, pero nadie puede volver a leerla, tampoco tú.

## Consigue la clave

1. Abre [la página de claves de NVIDIA](https://build.nvidia.com/settings/api-keys) e inicia sesión o crea una cuenta.
2. Genera una clave y cópiala. Empieza por `nvapi-`.

## Guárdala en tu repo

1. En el issue «Empieza aquí», abre el enlace **la página de secretos de este repo**. También está en *Settings → Secrets and variables → Actions → New repository secret*.
2. En **Name** escribe `IA_CLAVE`, tal cual.
3. En **Secret** pega la clave.
4. Pulsa **Add secret**.

## Comprueba que ha ido bien

`IA_CLAVE` aparece en la lista **Repository secrets**, sin su valor. Es normal que GitHub no lo enseñe; para cambiarlo, se reemplaza por otro.

La clave va solo ahí: ni en un issue, ni en un fichero, ni en la pestaña **Variables**, que está al lado y se puede leer. Si se te escapa, bórrala en la página de claves de NVIDIA, crea otra y reemplaza `IA_CLAVE`.

Siguiente: [la corrección de prueba](./3-prueba).
