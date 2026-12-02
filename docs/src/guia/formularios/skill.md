---
layout: doc
title: Nueva skill
description: Guarda en el repo cómo se corrige un tipo de práctica, en el formato estándar SKILL.md.
sidebar: true
outline: [2, 3]
aside: true
---

# Nueva skill

- **Cuándo:** cuando un tipo de práctica tiene su forma de corregirse: qué comprobar, en qué orden, qué errores son típicos y qué no hay que penalizar.
- **Formulario:** `.github/ISSUE_TEMPLATE/skill.yml`. **Workflow:** «Guardar skill, agente o práctica» (`guardar.yml`).
- **Devuelve:** la skill guardada en `skills/<nombre>/`, añadida a los desplegables, un comentario de confirmación y el issue cerrado.

## Skill, agente y rúbrica

| Pieza | Qué es | Ejemplo |
|---|---|---|
| **Skill** | Cómo se corrige un tipo de práctica. Es lo que cambia de un día a otro | `revisar-php`, `montaje-pc`, `redes-subnetting` |
| **Agente** | Quién corrige y cómo trabaja: su papel, su tono y las skills que usa siempre | `corrector` |
| **Rúbrica** | Los criterios y la puntuación de una actividad concreta | Va en cada corrección o práctica |

Haz una skill por tipo de práctica, no por asignatura: un tipo sirve a varias asignaturas, y una asignatura tiene varios tipos. Si es muy de un módulo, ponle un prefijo (`smr-montaje-pc`). La rúbrica no va en la skill: es de la actividad.

## Campos

| Campo | Obligatorio | Qué poner |
|---|---|---|
| Nombre de la skill | Sí | Corto, en minúsculas y con guiones: `montaje-pc` |
| Cuándo usarla | Sí | Una frase. Es la descripción que se ve en los desplegables |
| Instrucciones de la skill | Sí | Qué comprobar y en qué orden, qué errores son típicos y qué no penalizar. En Markdown |
| Material de referencia | No | Tablas o datos que la skill debe consultar, como una tabla de compatibilidades |

## Qué se guarda

```
skills/montaje-pc/
├── SKILL.md          frontmatter (name, description) + instrucciones
└── referencia.md     el material de referencia, si lo hay
```

```md
---
name: montaje-pc
description: "Comprueba si la lista de componentes de un PC que propone el alumno es compatible y adecuada al uso que pide el enunciado. Úsala en prácticas de montaje y configuración de equipos."
---

# Montaje de PC: compatibilidad de componentes

Revisa la lista de piezas del alumno con la tabla de comprobaciones de `compatibilidad.md`. …
```

El formulario escribe la descripción entre comillas y en una línea. Las skills escritas a mano pueden usar cualquier frontmatter YAML sencillo, también descripciones en bloque (`description: >-`).

En el mismo commit se regeneran los desplegables de los formularios, así que la skill aparece enseguida en «Nueva corrección», «Nueva práctica» y «Nuevo agente».

Si la skill ya existe, se reemplazan sus instrucciones y su material de referencia. Si esta vez no traes material, se borra el `referencia.md` anterior.

## Subirla a mano

Una skill es una carpeta con un `SKILL.md`. También se puede subir desde la web a `skills/<nombre>/`, con más ficheros de referencia: la app lee los `.md`, `.txt` y `.csv` de la carpeta, hasta 60.000 caracteres por skill. El workflow «Actualizar formularios» pone los desplegables al día con cada push a `skills/`.

El nombre de la carpeta tiene que ser válido (minúsculas, números y guiones). Una carpeta con otro nombre, como `Mi Skill`, no aparece en los desplegables.

## Formato estándar

Las skills siguen el formato [Agent Skills](https://agentskills.io/): las mismas carpetas sirven en Claude Code, Codex u opencode. En esta app no hay agente con herramientas que las cargue: la app las copia en el prompt. Ver [El prompt](../funcionamiento/prompt).

## Las skills que trae el repo

| Skill | Qué hace |
|---|---|
| `corregir-con-rubrica` | Puntúa criterio a criterio con la rúbrica. La aplica siempre el agente `corrector` |
| `revisar-php` | Revisa un programa PHP razonando qué hace con los casos del enunciado |
| `montaje-pc` | Comprueba si los componentes de un PC son compatibles y adecuados al uso. Trae `compatibilidad.md` como referencia |
