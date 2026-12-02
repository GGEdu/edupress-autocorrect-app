---
layout: doc
title: Qué formulario usar
description: Para qué sirve cada formulario de issue, cuándo usarlo y qué devuelve.
sidebar: true
outline: [2, 3]
aside: true
---

# Qué formulario usar

Los formularios están en *Issues → New issue*. Cada uno lanza un workflow de GitHub Actions al crear el issue. Las entregas de una práctica no van por formulario: se suben como ficheros a una carpeta del repo.

| Quiero… | Usa | Qué devuelve |
|---|---|---|
| Configurar la app la primera vez | El issue [«Empieza aquí»](./empieza-aqui), que se abre solo | Pasos con enlaces directos a tu repo |
| Corregir una entrega suelta pegando el texto | [Nueva corrección](./correccion) (`correccion.yml`) | Un comentario en el mismo issue con la nota por criterio |
| Corregir muchas entregas (ficheros, PDF, Word, ZIP) | [Nueva práctica](./practica) (`practica.yml`) | La práctica guardada en `practicas/<nombre>/` y el enlace para subir las entregas |
| Corregir las entregas de esa práctica | [Subir entregas](./entregas) a `practicas/<nombre>/entregas/` | Un issue con la tabla de notas y un comentario por alumno, y `notas.csv` como artefacto |
| Explicar cómo se corrige un tipo de práctica | [Nueva skill](./skill) (`skill.yml`) | La skill guardada en `skills/<nombre>/` y en los desplegables |
| Tener un corrector con otro papel o tono | [Nuevo agente](./agente) (`agente.yml`) | El agente guardado en `agentes/<nombre>.md` y en los desplegables |

Los tres formularios que guardan algo (práctica, skill y agente) hacen un commit en la rama principal, responden con un comentario y cierran el issue. «Nueva corrección» deja el issue abierto con la nota.

## Desplegables que se actualizan solos

En «Nueva corrección» y «Nueva práctica», las skills y el agente se eligen en desplegables. En «Nuevo agente», las skills que usa siempre. Esas listas las regenera la app cada vez que se guarda una skill o un agente, también si se sube a mano a `skills/` o `agentes/`. Cómo funciona: [Guardado y desplegables](../funcionamiento/guardado).

En el desplegable de skills de una práctica no aparecen las que el agente `corrector` ya aplica siempre (`corregir-con-rubrica`): se aplican igual.

## Quién puede usarlos

- Solo cuentan los issues de personas con acceso al repo (propietario, miembros y colaboradores). Un issue de otra persona no lanza nada.
- Para guardar una práctica, una skill o un agente hace falta además permiso de escritura en el repo. En una organización, un miembro con solo lectura figura como miembro; por eso el workflow consulta el permiso real antes de escribir.

## Si algo falla

Los workflows que atienden un formulario avisan en el propio issue: el motivo, citado sin formato, y el enlace al registro de la ejecución. Los fallos de la corrección por lote abren un issue «Fallo al corregir entregas».
