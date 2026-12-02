---
name: zip-un-alumno
description: Un ZIP subido a entregas/ es siempre la práctica completa de un solo alumno y se llama como el ZIP; no hay ZIP de lote
type: decision
updated: 2026-12-02
---
- Decisión del usuario: cada ZIP que se sube a `practicas/<p>/entregas/` es de un único alumno; para varios, el docente sube un ZIP por alumno (`corrector/entregas.py`, `expandir`).
- El alumno se llama como el ZIP (`A12.zip` -> `A12`), no como la carpeta que lo envuelve (suele llevar el nombre real o el del proyecto). Las carpetas envoltorio solo se quitan de las rutas; los ZIP de dentro no se abren.
- **Por qué:** la regla anterior (2+ carpetas o ZIP dentro = lote) partía proyectos de un alumno con varias carpetas en la raíz (`src/` y `docs/`, Laravel con `app/`, `routes/`), el caso normal en DWES.
- **Descartado:** lote por nombre `lote*.zip`, por nombres de dentro con forma de seudónimo, o solo si dentro hay ZIP.
- Documentado en `docs/src/guia/formularios/entregas.md` («La regla del ZIP») y `docs/src/guia/decisiones/index.md` («Un ZIP, un alumno»). Ver [[entregas-como-ficheros]].
