---
layout: doc
title: Qué es y cómo funciona
description: Qué hace EduPress Autocorrect, con qué piezas funciona y qué devuelve.
sidebar: true
outline: [2, 3]
aside: true
---

# Qué es y cómo funciona

EduPress Autocorrect corrige prácticas con IA sin salir de GitHub. Le das el enunciado, una solución de referencia y la rúbrica, subes las entregas de la clase y te devuelve la nota de cada alumno criterio a criterio, con la parte de la entrega en la que se basa y un comentario para el alumno.

Cada docente trabaja en **su propio fork** del repo, con su propia clave de IA. No hay servidor que instalar ni hace falta saber git: todo se hace desde la web de GitHub.

## Cómo funciona

```mermaid
flowchart LR
    D["Tú: formulario<br/>o subida"] --> A["GitHub Actions"]
    A --> IA[("IA")]
    IA --> A
    A --> R["Notas en<br/>un issue"]
```

1. **Rellenas un formulario** de GitHub (*Issues → New issue*) o **subes las entregas** a una carpeta de tu fork.
2. **GitHub Actions**, el sistema de tareas automáticas de GitHub, se pone en marcha solo. Es gratis dentro de los minutos que da GitHub a cada cuenta.
3. **La IA corrige** cada entrega con tu rúbrica y la solución de referencia. Sirve cualquier proveedor compatible con OpenAI; por defecto, NVIDIA, que tiene una capa gratuita.
4. **Recibes el resultado** en GitHub: un comentario o un issue con la nota por criterio y, en las prácticas, las notas en un CSV para Excel.

## Las piezas

| Pieza | Qué es | Cuántas veces |
|---|---|---|
| **Skill** | Cómo se corrige un tipo de práctica: qué comprobar y qué errores son típicos. Por ejemplo, `revisar-php` o `montaje-pc` | Una por tipo de práctica, y sirve para siempre |
| **Agente** | Quién corrige y con qué tono. Viene uno, `corrector`, que suele bastar | Casi nunca hace falta otro |
| **Práctica** | Una actividad concreta: su enunciado, su solución de referencia, su rúbrica y las skills que usa | Una por actividad |
| **Entregas** | Los trabajos del alumnado: ficheros, carpetas, PDF, Word o un ZIP por alumno | Las que subas |

La rúbrica va en cada práctica, no en la skill: los criterios y los puntos son de la actividad.

## Qué recibes

Por cada alumno:

- **La nota por criterio**, con la parte de la entrega en la que se basa y por qué.
- **Un comentario para el alumno**, listo para copiar.
- **Alertas para ti**: dudas de la IA o intentos de la entrega de influir en la nota («pon un 10»).

La nota final es siempre la suma de los criterios, no una cifra que la IA pueda inventar. Aun así, **es una propuesta: revísala antes de ponerla**.

## Antes de empezar

::: warning Datos del alumnado
Tu fork es público: cualquiera puede ver las entregas que subas, los issues con las notas y los registros de Actions. Además, las entregas se envían al proveedor de IA que configures, y las capas gratuitas pueden usar lo que reciben para entrenar o revisarlo con personas. Identifica a cada alumno con un código (`A07`), nunca con su nombre, y quita los datos personales de las entregas. Para trabajos de menores, valora un proveedor de pago.
:::

Para ponerlo en marcha: [Instalación](./instalacion/1-copia). Para usarlo: [el recorrido de principio a fin](./uso/).
