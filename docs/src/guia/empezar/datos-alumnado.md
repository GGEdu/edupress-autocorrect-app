---
layout: doc
title: Datos del alumnado
description: Qué se envía al proveedor de IA, dónde quedan las entregas y cómo proteger al alumnado.
sidebar: true
outline: [2, 3]
aside: true
---

# Datos del alumnado

## Adónde van las entregas

- **Al proveedor de IA que elijas.** Cada corrección le envía el enunciado, la solución, la rúbrica y la entrega.
- **Al historial del repo privado.** Las entregas subidas a `practicas/<práctica>/entregas/` quedan en los commits. Las pegadas en «Nueva corrección» quedan en el issue.
- **A los issues y artefactos de resultados.** La nota, los comentarios y `notas.csv` (este se borra a los 30 días).

## Capas gratuitas

**Las capas gratuitas pueden usar lo que envías para entrenar o revisarlo con personas.** Google, por ejemplo, pide no enviar datos personales a la capa gratuita de Gemini. La [investigación del stack](../decisiones/investigacion) no encontró ninguna capa gratuita apta para datos del alumnado: la opción limpia es una API de pago con condiciones comerciales, del orden de 1 a 3 dólares al mes con unas 30 correcciones por semana. Para trabajos de menores, valora esa opción.

## Cómo proteger al alumnado

1. **Seudónimo siempre.** Identifica al alumno con un código (`A07`), nunca con su nombre. También en los nombres de los ficheros y las carpetas que subes: es lo que aparece como alumno.
2. **Renombra las descargas de Moodle.** Los ZIP de Moodle traen el nombre del alumno en cada carpeta.
3. **Quita los datos personales de la entrega** antes de subirla o pegarla: nombre en la portada, correo, DNI.
4. **Revisa la corrección.** Es una propuesta. El pie de cada comentario lo recuerda: «Corrección generada con IA: revísala antes de darla por buena».

El formulario «Nueva corrección» repite el aviso: la entrega se envía al proveedor configurado.
