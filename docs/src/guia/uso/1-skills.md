---
layout: doc
title: "1. Sube tus skills"
description: Primer paso del uso - el formulario Nueva skill, que guarda cómo se corrige un tipo de práctica.
sidebar: true
outline: [2, 3]
aside: true
---

# 1. Sube tus skills

Una **skill** explica cómo se corrige un tipo de práctica: qué hay que comprobar, en qué orden, qué errores son típicos y qué no hay que penalizar. La IA la sigue en cada corrección de ese tipo.

Haz una skill por **tipo de práctica**, no por asignatura: `revisar-php`, `montaje-pc`, `redes-subnetting`. Un tipo sirve a varias asignaturas, y una asignatura tiene varios tipos. La rúbrica no va aquí: va en cada práctica. Si ya existe la skill que necesitas, salta al [paso 3](./3-practica).

## Las que ya vienen

| Skill | Para qué |
|---|---|
| [`corregir-con-rubrica`](https://github.com/GGEdu/edupress-autocorrect-app/blob/main/skills/corregir-con-rubrica/SKILL.md) | Puntuar criterio a criterio con la rúbrica. Se aplica siempre, en todas las correcciones |
| [`revisar-php`](https://github.com/GGEdu/edupress-autocorrect-app/blob/main/skills/revisar-php/SKILL.md) | Prácticas de programación en PHP |
| [`montaje-pc`](https://github.com/GGEdu/edupress-autocorrect-app/blob/main/skills/montaje-pc/SKILL.md) | Prácticas de montaje de equipos, con una tabla de compatibilidades |

## Paso a paso

1. En tu fork, **Issues → New issue → Nueva skill**.
2. Rellena los campos:

| Campo | Qué poner | Ejemplo |
|---|---|---|
| Nombre de la skill | Corto, en minúsculas y con guiones | `redes-subnetting` |
| Cuándo usarla | Una frase. Es lo que verás en los desplegables | «Comprueba el cálculo de subredes. Úsala en prácticas de direccionamiento IP» |
| Instrucciones de la skill | Qué comprobar y en qué orden, errores típicos, qué no penalizar. Admite Markdown | Una lista de comprobaciones |
| Material de referencia | Opcional. Tablas o datos que la skill debe consultar | Una tabla de máscaras |

3. Pulsa **Create**.

## Qué pasa después

En menos de un minuto:

- la skill queda guardada en el repo, en `skills/<nombre>/`;
- aparece en los desplegables de los formularios «Nueva práctica», «Nueva corrección» y «Nuevo agente»;
- el issue recibe un comentario de confirmación y se cierra solo.

Si algo falla (por ejemplo, un nombre que no sirve), el comentario explica el motivo y el issue queda abierto.

## Cambiar una skill

Vuelve a enviar el formulario con el **mismo nombre**. Se reemplazan sus instrucciones y su material de referencia.

## Un ejemplo de instrucciones

Un extracto de [`revisar-php`](https://github.com/GGEdu/edupress-autocorrect-app/blob/main/skills/revisar-php/SKILL.md):

```md
## Qué comprobar

1. **Que haga lo que se pide.** Recorre el código con los casos del enunciado,
   y con los casos límite: vacío, cero, negativos, el primer y el último elemento.
2. **Que se ejecute.** Busca errores de sintaxis, funciones o variables que no existen.
3. **Que la salida sea la pedida.** Ojo con `echo` de booleanos y con el formato.

## Errores típicos que conviene nombrar

- `=` en lugar de `==` o `===` dentro de una condición.
- Bucles que se pasan o se quedan cortos por uno (`<` frente a `<=`).
```

Las skills siguen el formato estándar [Agent Skills](https://agentskills.io/) (`SKILL.md`), así que también sirven en Claude Code, Codex u opencode.
