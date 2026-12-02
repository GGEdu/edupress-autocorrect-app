---
layout: doc
title: "3. Crea la práctica"
description: Tercer paso del uso - el formulario Nueva práctica, con el enunciado, la solución, la rúbrica y las skills.
sidebar: true
outline: [2, 3]
aside: true
---

# 3. Crea la práctica

- **Formulario:** Nueva práctica.
- **Cuándo:** una vez por actividad, antes de subir sus entregas.

## Paso a paso

1. **Issues → New issue → Nueva práctica**.
2. Rellena los campos:

| Campo | Qué poner |
|---|---|
| Nombre de la práctica | Corto, en minúsculas y con guiones: `dwes-ut2-primos`. Será el nombre de su carpeta |
| Skills de la práctica | Marca en el desplegable las que tocan, por ejemplo `revisar-php`. `corregir-con-rubrica` no aparece porque se aplica siempre |
| Agente | Déjalo en `corrector` salvo que hayas creado otro |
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

En menos de un minuto el issue recibe un comentario con **el enlace para subir las entregas** y se cierra. Guarda ese enlace o vuelve al issue cuando lo necesites: es el [paso 4](./4-entregas).

La práctica queda en el repo, en `practicas/<nombre>/`, con una carpeta `entregas/` vacía esperando los trabajos.

## Cambiar una práctica

Vuelve a enviar el formulario con el **mismo nombre**. Se reemplazan el enunciado, la solución, la rúbrica, las skills y el agente. Las entregas ya subidas no se tocan.

::: tip Enunciado o rúbrica en PDF o Word
Si los tienes en un documento, también puedes subirlos a la carpeta de la práctica con los nombres `enunciado`, `solucion` o `rubrica` (`rubrica.pdf`, `enunciado.docx`). Si hay dos con el mismo nombre, gana el de texto que escribe el formulario.
:::
