---
layout: doc
title: "3. Crea la práctica"
description: Tercer paso del uso - el formulario Nueva práctica, con el enunciado, la solución, la rúbrica y las skills.
sidebar: true
outline: [2, 3]
aside: true
---

# 3. Crea la práctica

Una práctica por actividad, creada antes de subir sus entregas.

## Paso a paso

1. **Issues → New issue → Nueva práctica**.
2. Rellena los campos:

| Campo | Qué poner |
|---|---|
| Nombre de la práctica | Corto, en minúsculas y con guiones: `dwes-ut2-primos`. Será el nombre de su carpeta |
| Skills de la práctica | Marca en el desplegable las que tocan, por ejemplo `revisar-php`. `corregir-con-rubrica` no aparece porque se aplica siempre |
| Agentes | Déjalo en `corrector` o marca varios para que corrijan juntos y se publique su [consenso](./2-agente#varios-agentes-el-consenso) |
| Enunciado | Lo que se pidió al alumnado |
| Solución de referencia | Una solución correcta. No tiene por qué ser la única válida |
| Rúbrica | Cada criterio con su puntuación máxima |

3. Pulsa **Create**.

## Cómo escribir la rúbrica

Un criterio por línea, con sus puntos. La nota final será la suma.

```md
- Funciona con números primos y compuestos mayores que 1 — 4 puntos
- Trata bien 0, 1 y los negativos — 3 puntos
- Muestra el resultado de 1, 2, 9 y 13 — 1 punto
- Código claro: nombres, tipos declarados y sin repeticiones — 2 puntos
```

Cuanto más concreto sea cada criterio, más fácil es revisar la nota que propone la IA.

## Qué pasa después

En menos de un minuto la práctica queda en `practicas/<nombre>/`, con una carpeta `entregas/` vacía, y el issue se cierra con un comentario que trae **el enlace para subir las entregas**. Guarda ese enlace o vuelve al issue cuando lo necesites: es el [paso 4](./4-entregas).

## Cambiar una práctica

Vuelve a enviar el formulario con el **mismo nombre**. Se reemplazan el enunciado, la solución, la rúbrica, las skills y los agentes. Las entregas ya subidas no se tocan.

## Enunciado o rúbrica en PDF o Word

El formulario guarda los tres como texto (`enunciado.md`, `solucion.md` y `rubrica.md`), y ese texto es el que se usa. Para que cuente tu PDF o tu Word:

1. Crea la práctica con el formulario. En ese campo basta una frase.
2. Sube tu fichero a `practicas/<nombre>/` con el mismo nombre: `rubrica.pdf`, `enunciado.docx`.
3. Borra el de texto: ábrelo y pulsa **⋯ → Delete file**.

Si vuelves a enviar el formulario, el texto se crea otra vez y hay que borrarlo de nuevo.
