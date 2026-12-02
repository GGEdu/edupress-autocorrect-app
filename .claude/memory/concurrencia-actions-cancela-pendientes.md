---
name: concurrencia-actions-cancela-pendientes
description: Un grupo de concurrencia de GitHub Actions solo deja un trabajo en espera y cancela el anterior; en guardar.yml y corregir-entregas.yml eso perdía guardados y subidas, así que se quitó y el push reintenta desde la punta de la rama
type: incident
updated: 2026-12-02
---

Lo detectó la revisión de los desplegables automáticos (2026-12-02).

- Síntoma posible: con `concurrency` y `cancel-in-progress: false`, si hay un trabajo corriendo y llegan dos más, GitHub cancela el primero de los que esperan. Tres «Nueva skill» seguidas perdían la del medio, sin comentario en el issue (el job ni empieza). Tres subidas seguidas dejaban entregas sin corregir.
- También: en un evento `issues` o `push`, `actions/checkout` toma el commit del evento, no la punta de la rama al empezar. Un trabajo que esperó en cola partía de un árbol viejo y chocaba al hacer push.
- Arreglo: sin grupo de concurrencia en `.github/workflows/guardar.yml`, `formularios.yml` y `corregir-entregas.yml`. Guardar y regenerar los formularios va en un bucle: `git fetch` + `reset --hard origin/<rama>`, guardar, regenerar, commit, push; si el push falla, se repite. Probado con dos guardados a la vez contra un remoto local: uno fue rechazado, reintentó y el remoto quedó con las dos skills.
