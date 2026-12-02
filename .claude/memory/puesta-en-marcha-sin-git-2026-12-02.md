---
name: puesta-en-marcha-sin-git
description: La puesta en marcha se hace solo desde la web: un workflow abre una vez un issue con enlaces a la página de secretos del repo y a un formulario de corrección ya rellenado con el ejemplo
type: project
updated: 2026-12-02
---
- Decisión: configurar la app sin tocar git. `primeros-pasos.yml` abre una sola vez un issue «Empieza aquí» con enlaces directos a la página de secretos del repo y a un formulario de corrección ya rellenado con el ejemplo (prellenado por el id de los campos).
- Por qué no un formulario para la clave: lo escrito en un issue lo ve todo el que tiene acceso al repo, llega en las notificaciones y queda en el historial de ediciones; además, `GITHUB_TOKEN` no tiene permiso para crear secretos.
- Los errores de clave enlazan a la página donde se crea o se cambia `IA_CLAVE`; el README explica la puesta en marcha solo desde la web.
- Código nuevo: `corrector/bienvenida.py` y `tests/test_bienvenida.py`; `corrector/corregir.py` y `tests/test_corregir.py` ampliados; `.gitignore` ignora los borradores de la memoria.
