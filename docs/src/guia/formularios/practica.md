---
layout: doc
title: Nueva práctica
description: Guarda el enunciado, la solución, la rúbrica y las skills de una práctica para corregir después las entregas que se suban.
sidebar: true
outline: [2, 3]
aside: true
---

# Nueva práctica

- **Cuándo:** para corregir las entregas de toda una clase, o entregas en PDF, Word, OpenDocument o ZIP.
- **Formulario:** `.github/ISSUE_TEMPLATE/practica.yml`. **Workflow:** «Guardar skill, agente o práctica» (`guardar.yml`).
- **Devuelve:** la práctica guardada en `practicas/<nombre>/`, un comentario con el **enlace para subir las entregas** y el issue cerrado.

La corrección no empieza aquí: empieza cuando subes las entregas. Ver [Subir entregas](./entregas).

## Campos

| Campo | Obligatorio | Qué poner |
|---|---|---|
| Nombre de la práctica | Sí | Corto, en minúsculas y con guiones: `dwes-ut2-primos`. Es el nombre de la carpeta |
| Skills de la práctica | No | Desplegable múltiple con las skills del repo |
| Agente | No | Por defecto `corrector` |
| Enunciado | Sí | Lo que se pidió al alumnado |
| Solución de referencia | Sí | Una solución correcta |
| Rúbrica | Sí | Criterios con su puntuación máxima |

El nombre se normaliza: sin tildes, en minúsculas, con guiones en lugar de espacios y 50 caracteres como máximo. «Montaje de PC» queda `montaje-de-pc`. Si no queda un nombre válido, el issue explica por qué.

Las skills y el agente elegidos tienen que existir en el repo. Los desplegables solo ofrecen los que existen.

## Qué se guarda

```
practicas/dwes-ut2-primos/
├── enunciado.md
├── solucion.md
├── rubrica.md
├── skills.txt        las skills elegidas (si hay)
├── agente.txt        el agente elegido (si hay)
└── entregas/
    └── .gitkeep      para que la carpeta exista desde el principio
```

El workflow hace un commit («feat: práctica dwes-ut2-primos creada desde el formulario») y un push a la rama principal, responde en el issue y lo cierra. El comentario trae un enlace a la página de subida de GitHub de `practicas/<nombre>/entregas/`, con un resumen de qué se puede subir.

## Cambiar una práctica

Crea otra vez el formulario con el mismo nombre. Se reemplazan el enunciado, la solución, la rúbrica, las skills y el agente. Las entregas no se tocan.

## Enunciado, solución o rúbrica en PDF o Word

También se pueden subir como ficheros a la carpeta de la práctica: `enunciado.pdf`, `solucion.php`, `rubrica.docx`. La app busca `enunciado.*`, `solucion.*` y `rubrica.*`. Si hay varios con el mismo nombre, gana el `.md` o el `.txt`. El formulario escribe `.md`.
