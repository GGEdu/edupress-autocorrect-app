---
layout: doc
title: Nueva corrección
description: Corrige una entrega suelta pegando el enunciado, la solución, la rúbrica y la entrega.
sidebar: true
outline: [2, 3]
aside: true
---

# Nueva corrección

- **Cuándo:** para corregir una entrega suelta cuyo texto puedes pegar, o para probar una rúbrica o una skill antes de usarla con toda la clase.
- **Formulario:** `.github/ISSUE_TEMPLATE/correccion.yml`. **Workflow:** «Corregir entrega» (`corregir.yml`).
- **Devuelve:** un comentario en el mismo issue con la nota por criterio, en uno o dos minutos.

Para muchas entregas, o para entregas en PDF, Word o ZIP, usa [Nueva práctica](./practica).

## Campos

| Campo | Obligatorio | Qué poner |
|---|---|---|
| Alumno (seudónimo) | Sí | Un código, nunca el nombre: `A07` |
| Skills de la práctica | No | Cómo se corrige este tipo de práctica. Desplegable múltiple con las skills del repo |
| Agente | No | Quién corrige. Por defecto `corrector` |
| Enunciado | Sí | Lo que se pidió al alumnado |
| Solución de referencia | Sí | Una solución correcta. No tiene por qué ser la única válida |
| Rúbrica | Sí | Criterios con su puntuación máxima, por ejemplo «Funciona con los casos del enunciado — 5 puntos» |
| Entrega del alumno | Sí | El código o el texto que entregó el alumno |

La entrega va la última a propósito. GitHub guarda cada respuesta bajo su etiqueta (`### Entrega del alumno`), y la app solo abre un apartado cuando llega la etiqueta que espera a continuación: nada de lo que escriba el alumno, ni siquiera un `###`, cambia cómo se leen los demás campos.

## Qué pasa al pulsar Create

1. El issue recibe la reacción 👀: la corrección está en marcha.
2. `corrector/leer_issue.py` pasa cada campo a un fichero de trabajo. Si falta uno obligatorio, se avisa en el issue.
3. `corrector/corregir.py` junta el agente, sus skills y las de la práctica en el prompt y hace la petición a la API. Detalles en [El prompt](../funcionamiento/prompt).
4. `corrector/informe.py` convierte la respuesta en el comentario, saneado. Detalles en [Nota y comentario](../funcionamiento/nota-y-comentario).
5. El comentario se publica en el issue. La corrección en bruto (`resultado.json`) queda siete días como artefacto `correccion-<número>` del registro de la ejecución.

El trabajo tiene un límite de 20 minutos. Si falla o se cancela, el issue recibe un comentario con el motivo y el enlace al registro.

## El comentario

```md
## Corrección de A07: 7,5 / 10

| Criterio | Puntos | Evidencia | Justificación |
|---|---|---|---|
| Funciona con primos y compuestos | 4 / 4 | `for ($i = 2; $i * $i <= $n; $i++)` | Prueba los divisores hasta la raíz cuadrada. |
| Trata bien 0, 1 y negativos | 1,5 / 3 | `if ($n <= 0) return false;` | Con 1 devuelve true, y 1 no es primo. |
| … | | | |

### Comentario para el alumno

…

### Alertas para el docente

- …

---
_Corrección generada con IA: revísala antes de darla por buena. Agente: corrector. Skills: corregir-con-rubrica, revisar-php. Modelo: … Tokens: … de entrada y … de salida._
```

- **Evidencia:** el fragmento de la entrega en el que se basa el criterio, como código literal.
- **Comentario para el alumno:** el texto que puedes copiarle.
- **Alertas para el docente:** dudas del modelo, órdenes dirigidas al corrector que haya en la entrega y avisos de la app, como una nota del modelo que no cuadraba con la suma de los criterios.
- **Pie:** el agente, las skills, el modelo y los tokens gastados.
