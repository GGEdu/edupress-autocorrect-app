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
| Agentes | Déjalo en `corrector` salvo que hayas creado otros. Si marcas varios, cada entrega se corrige con todos y la nota es su consenso (ver abajo) |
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

## Varios agentes: el consenso

Si marcas varios agentes, por ejemplo `corrector`, uno más estricto y otro más flexible, cada entrega se corrige con todos a la vez y en el issue se publica su **consenso**:

- la nota de cada criterio es la **mediana** de los agentes (con tres, la del medio), y la nota es la suma;
- la evidencia de cada criterio y el comentario para el alumno son los del agente más cercano al consenso;
- si los agentes se separan en un criterio la mitad de su máximo o más, una **alerta** te lo dice: suele ser un criterio de la rúbrica que se puede leer de varias formas.

Hay un tope de **5 agentes** por práctica. Para cambiarlo, crea la variable `IA_AGENTES_MAX` ([velocidad](../instalacion/4-proveedor#velocidad)). Cada agente es una petición más por entrega: con tres agentes se gasta el triple de cuota.

## Cambiar una práctica

Vuelve a enviar el formulario con el **mismo nombre**. Se reemplazan el enunciado, la solución, la rúbrica, las skills y los agentes. Las entregas ya subidas no se tocan.

## Enunciado o rúbrica en PDF o Word

Súbelos a la carpeta de la práctica con los nombres `enunciado`, `solucion` o `rubrica` (`rubrica.pdf`, `enunciado.docx`). Si hay dos con el mismo nombre, gana el de texto que escribe el formulario.
