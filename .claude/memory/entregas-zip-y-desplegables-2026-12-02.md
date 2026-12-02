---
name: entregas-zip-y-desplegables
description: Cautelas al leer ZIP de entregas y regeneración automática de skills y agente de formularios
type: project
updated: 2026-12-02
---
- Los ZIP se leen en memoria con un tope común y sin enlaces simbólicos; un ZIP dañado solo afecta a su alumno; `pdftotext` se ejecuta sin entorno y con `prlimit`.
- `corrector/formularios.py` regenera las skills y el agente de los formularios desde `skills/` y `agentes/`; lo llaman `guardar.yml` y `formularios.yml`.
- `guardar` y `regenerar` reintentan el push desde la punta de la rama al no usar grupos de concurrencia. Ver [[concurrencia-actions-cancela-pendientes]].
