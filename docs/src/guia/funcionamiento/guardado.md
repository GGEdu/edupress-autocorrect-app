---
layout: doc
title: Guardado y desplegables
description: Cómo los formularios guardan skills, agentes y prácticas con commit y push, y cómo se regeneran los desplegables.
sidebar: true
outline: [2, 3]
aside: true
---

# Guardado y desplegables

## Guardar desde un formulario

«Nueva skill», «Nuevo agente» y «Nueva práctica» los atiende el mismo workflow, «Guardar skill, agente o práctica» (`.github/workflows/guardar.yml`):

1. **Comprueba el permiso de escritura** del autor del issue con la API (`collaborators/<autor>/permission`). `author_association` no basta: en una organización, un miembro con solo lectura figura como `MEMBER`.
2. **Lee el formulario** con `corrector/leer_issue.py`.
3. **Guarda, regenera, hace commit y push**, con reintentos (abajo).
4. **Comenta y cierra el issue.** Si falla, comenta el motivo y el enlace al registro.

`corrector/guardar.py` escribe:

| Formulario | Ficheros |
|---|---|
| Nueva skill | `skills/<nombre>/SKILL.md` y `referencia.md` si hay material |
| Nuevo agente | `agentes/<nombre>.md` |
| Nueva práctica | `practicas/<nombre>/{enunciado,solucion,rubrica}.md`, `skills.txt`, `agente.txt` y `entregas/.gitkeep` |

El nombre se normaliza (sin tildes, minúsculas, guiones, hasta 50 caracteres) y tiene que cumplir `^[a-z0-9](?:[a-z0-9-]{0,48}[a-z0-9])?$`. Las skills y el agente que se citan tienen que existir. El mensaje del commit dice qué se guardó y cita el issue: «feat: skill montaje-pc creada desde el formulario», con «Issue #12» debajo.

## Push con reintentos

Dos formularios enviados casi a la vez lanzan dos ejecuciones en paralelo, y la segunda en hacer push choca con la primera. Además, en un evento de issue el checkout toma el commit del evento, no la punta de la rama: una ejecución que esperó en cola parte de un árbol viejo.

Por eso cada intento parte de la punta de la rama. Simplificado de `guardar.yml`:

```bash
for intento in 1 2 3 4; do
  git fetch -q origin "$RAMA"
  git reset -q --hard "origin/$RAMA"
  python3 corrector/guardar.py "$TIPO" trabajo
  python3 corrector/formularios.py
  git add -A -- skills agentes practicas .github/ISSUE_TEMPLATE
  git diff --cached --quiet && exit 0      # nada que guardar
  git commit -q -F trabajo/commit.txt
  git push -q origin "HEAD:$RAMA" && exit 0
  sleep $((intento * 5))                   # otro guardado llegó antes
done
```

Si el push falla, se vuelve a la punta (que ya incluye el otro guardado), se guarda otra vez encima y se reintenta. No hay conflictos que resolver, porque se reescribe desde los ficheros de trabajo. Tras cuatro intentos, el issue recibe «No se ha podido hacer push tras varios intentos. Vuelve a crear el issue».

Se probó con dos guardados a la vez contra un remoto local: uno fue rechazado, reintentó y el remoto quedó con las dos skills.

## Desplegables generados

Los formularios de GitHub no pueden leer el repo: sus opciones están escritas en el YAML. `corrector/formularios.py` las reescribe a partir de lo que hay en `skills/` y `agentes/`.

En cada `.github/ISSUE_TEMPLATE/*.yml`, reescribe solo lo que va entre dos marcas:

```yaml
  # <generado:skills-practica>
  - type: dropdown
    id: skills
    attributes:
      label: Skills de la práctica
      description: |
        Cómo se corrige este tipo de práctica. Las del agente (`corregir-con-rubrica`) se aplican siempre; elige aquí las demás.
        - `montaje-pc`: Comprueba si la lista de componentes de un PC que propone el alumno…
        - `revisar-php`: Revisa un programa PHP del alumno razonando qué hace…
      multiple: true
      options:
        - "montaje-pc"
        - "revisar-php"
    validations:
      required: false
  # </generado:skills-practica>
```

| Marca | Opciones | Dónde |
|---|---|---|
| `skills-practica` | Todas las skills menos las que el agente `corrector` aplica siempre | «Nueva corrección» y «Nueva práctica» |
| `skills-agente` | Todas las skills | «Nuevo agente» |
| `agente` | Todos los agentes, con `corrector` por defecto | «Nueva corrección» y «Nueva práctica» |

Detalles:

- **Solo cuentan los nombres válidos.** Un `README.md` en `agentes/` o una carpeta `Mi Skill` no aparecen.
- **La descripción** sale del `description` del frontmatter, recortada a 140 caracteres, y va en un bloque literal de YAML: ningún texto puede romper el fichero. Un `SKILL.md` que no esté en UTF-8 no rompe nada.
- **Sin opciones,** el campo se escribe como texto libre: GitHub no admite un desplegable vacío.
- **Los `id` y las etiquetas no cambian**, así que `leer_issue.py` sigue leyendo igual. Un desplegable sin elegir puede llegar como `None`, que cuenta como vacío.

### Cuándo se regeneran

- **Al guardar por formulario:** en el mismo commit que la skill o el agente (`guardar.yml`).
- **Al subir o borrar a mano** en `skills/` o `agentes/`: el workflow «Actualizar formularios» (`formularios.yml`) los regenera y hace commit solo si han cambiado, con el mismo bucle de reintentos.

Una prueba automática comprueba que los formularios del repo están al día. Si se edita una skill a mano en local, hay que ejecutar `python3 corrector/formularios.py` antes del commit o la prueba falla.
