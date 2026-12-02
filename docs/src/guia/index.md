---
layout: doc
title: Documentación
description: Qué hace EduPress Autocorrect, cómo se usa, cómo está hecha y por qué.
sidebar: true
outline: [2, 3]
aside: true
---

# Documentación

EduPress Autocorrect corrige actividades con IA sin salir de GitHub. El docente rellena formularios de issue o sube las entregas a una carpeta del repo. Un workflow de GitHub Actions las corrige con una API compatible con OpenAI y devuelve la nota por criterio de cada alumno.

Cada docente trabaja en su copia privada del repo, con su propia clave de IA. No hay servidor que mantener y no hace falta git: todo se hace desde la web de GitHub.

## Empezar

| Página | Contenido |
|---|---|
| [Puesta en marcha](./empezar/puesta-en-marcha) | La copia privada, la clave de IA y la primera corrección, en diez minutos |
| [Proveedores de IA](./empezar/proveedores) | NVIDIA por defecto y cómo cambiar a otro proveedor |
| [Datos del alumnado](./empezar/datos-alumnado) | Qué se envía al proveedor y cómo proteger al alumnado |

## Formularios

| Página | Contenido |
|---|---|
| [Qué formulario usar](./formularios/) | Tabla para elegir según lo que haya que hacer, y qué devuelve cada uno |
| [Empieza aquí](./formularios/empieza-aqui) | El issue que guía la configuración |
| [Nueva corrección](./formularios/correccion) | Una entrega suelta, pegando el texto |
| [Nueva práctica](./formularios/practica) | Una práctica para corregir muchas entregas |
| [Subir entregas](./formularios/entregas) | Ficheros, carpetas, PDF, Word, ZIP y la regla del ZIP |
| [Nueva skill](./formularios/skill) | Cómo se corrige un tipo de práctica |
| [Nuevo agente](./formularios/agente) | Un corrector propio |

## Cómo está hecha

| Página | Contenido |
|---|---|
| [Flujo general](./funcionamiento/) | Formulario → workflow → scripts de `corrector/` → API, con diagramas |
| [El prompt](./funcionamiento/prompt) | Cómo se juntan el agente, las skills, las referencias y el esquema JSON |
| [Nota y comentario](./funcionamiento/nota-y-comentario) | El recálculo de la nota y el saneado del comentario |
| [Entregas por lote](./funcionamiento/lote) | Del push a la carpeta de entregas al issue de resultados |
| [Guardado y desplegables](./funcionamiento/guardado) | Commit y push con reintentos, y los desplegables generados |
| [Pruebas y esta web](./funcionamiento/pruebas) | Las pruebas automáticas y cómo se publica esta documentación |

## En qué se basa y por qué

| Página | Contenido |
|---|---|
| [Piezas y estándares](./base/) | GitHub Issue Forms, GitHub Actions, Agent Skills y la API de OpenAI |
| [Decisiones y motivos](./decisiones/) | Qué se eligió, por qué y qué se descartó |
| [Investigación del stack](./decisiones/investigacion) | El estudio de hosting e IA del que salieron las decisiones |

## Hoja de ruta

1. ✅ Formularios de corrección, skill y agente; motor para cualquier API compatible con OpenAI.
2. ✅ Prácticas con entregas subidas como ficheros, carpetas o ZIP, corregidas en paralelo.
3. Pipelines: varios agentes en serie o en paralelo (por ejemplo, extraer las piezas → verificar → poner nota).
4. Plantilla pública para que otros docentes la usen.
