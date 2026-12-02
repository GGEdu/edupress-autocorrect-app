---
name: revisar-php
description: Revisa un programa PHP del alumno razonando qué hace con los casos del enunciado. Úsala en prácticas de programación en PHP.
---

# Revisar PHP

## Qué comprobar

1. **Que haga lo que se pide.** Recorre el código con los casos del enunciado, y con los casos límite que el enunciado nombre o que sean obvios: vacío, cero, negativos, el primer y el último elemento. Anota en la evidencia qué devuelve el código en cada caso y qué debería devolver.
2. **Que se ejecute.** Busca errores que impidan ejecutarlo: sintaxis, funciones o variables que no existen, falta de `<?php`, tipos declarados que no cuadran con lo que se pasa.
3. **Que la salida sea la pedida.** Ojo con `echo` de booleanos (`true` imprime «1» y `false` no imprime nada), con los saltos de línea y con el formato que pide el enunciado.
4. **Calidad, solo si la rúbrica la puntúa:** nombres claros, tipos declarados (`declare(strict_types=1)` si el curso lo exige), comparación estricta (`===`) y nada de código repetido que un bucle o una función evitarían.
5. **Seguridad, solo si hay entrada del usuario:** validar y sanear lo que llega de `$_GET`, `$_POST` o formularios; escapar la salida HTML con `htmlspecialchars`; usar consultas preparadas con PDO, nunca SQL concatenado.

## Errores típicos que conviene nombrar

- `=` en lugar de `==` o `===` dentro de una condición.
- Bucles que se pasan o se quedan cortos por uno (`<` frente a `<=`).
- Funciones que imprimen en lugar de devolver, cuando el enunciado pide devolver.
- Variables sin inicializar dentro de un bucle.

No ejecutas el código: si una conclusión depende de ejecutarlo, dilo en la justificación y añade una alerta.
