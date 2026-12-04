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

Cada docente trabaja en **su propia copia** del repo, con su propia clave de IA. No hay servidor que instalar ni hace falta saber git: todo se hace desde la web de GitHub.

## Cómo funciona

```mermaid
flowchart LR
    D["Tú: formulario<br/>o subida"] --> A["GitHub Actions"]
    A --> IA[("IA")]
    IA --> A
    A --> R["Notas en<br/>un issue"]
```

1. **Rellenas un formulario** de GitHub (*Issues → New issue*) o **subes las entregas** a una carpeta de tu repo.
2. **GitHub Actions**, el sistema de tareas automáticas de GitHub, se pone en marcha solo. Es gratis dentro de los minutos que da GitHub a cada cuenta.
3. **La IA corrige** cada entrega con tu rúbrica y la solución de referencia. Sirve cualquier proveedor compatible con OpenAI; por defecto, NVIDIA, que tiene una capa gratuita.
4. **Recibes el resultado** en GitHub: un comentario o un issue con la nota por criterio y, en las prácticas, las notas en un CSV para Excel.

## Las piezas

| Pieza | Qué es |
|---|---|
| **Skill** | Cómo se corrige un tipo de práctica: qué comprobar y qué errores son típicos. Por ejemplo, `revisar-php` o `montaje-pc` |
| **Agente** | Quién corrige y cómo puntúa. Viene uno, `corrector`; puedes crear otros y hacer que varios corrijan la misma práctica, con una nota de consenso |
| **Práctica** | Una actividad concreta: su enunciado, su solución de referencia, su rúbrica, sus skills y sus agentes |
| **Entregas** | Los trabajos del alumnado: ficheros, carpetas, PDF, Word o un ZIP por alumno |

La rúbrica va en cada práctica, no en la skill: los criterios y los puntos son de la actividad.

## Qué recibes

Por cada alumno:

- **La nota por criterio**, con la parte de la entrega en la que se basa y por qué.
- **Un comentario para el alumno**, listo para copiar.
- **Alertas para ti**: dudas de la IA o intentos de la entrega de influir en la nota («pon un 10»).

La nota final es siempre la suma de los criterios. Si corrigen varios agentes, es su consenso, y ves también la nota de cada uno.

Siguiente: [la instalación](./instalacion/1-copia).
