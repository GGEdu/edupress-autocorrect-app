---
name: documentacion-pages
description: La documentación de la app es un sitio VitePress con la plantilla EduPress en docs/, publicado en GitHub Pages solo desde el repo original por una condición en docs.yml
type: decision
updated: 2026-12-02
---

Decidido el 2026-12-02, al pedir el usuario que el Pages de la app explique los formularios, cómo está hecha y por qué.

- Sitio en `docs/` con EduPress (`GGEdu/EduPress`, commit `2f9b049`), igual que el repo de la formación. Páginas en `docs/src/guia/`, menú en `docs/src/.vitepress/config/units.json`, base `/edupress-autocorrect-app/`. Construir: `npm ci --legacy-peer-deps` y `npm run build` en `docs/` (salida en `docs/docs/`, ignorada).
- `docs/investigacion-stack-2026-12-02.md` no se mueve: la citan el README y [[stack-github-actions-api-openai]]. La página `guia/decisiones/investigacion.md` la incluye con `<!--@include: …{1,1}-->` y `{3,}`.
- Publica `.github/workflows/docs.yml` en cada push a `docs/**` en `main`. El job lleva `if: github.repository == 'GGEdu/edupress-autocorrect-app'`: en las copias de los docentes se salta sin fallar y sin configurar nada. Descartada una variable de activación (`PUBLICAR_DOCS`): hay que crearla y deja publicar a cualquier copia, que no lo necesita.
- Grupo de concurrencia `pages` con cancelación: aquí sí, porque solo importa la última publicación. No contradice [[concurrencia-actions-cancela-pendientes]], que va de trabajos que no se pueden perder.
- Pages activado el 2026-12-02 con `gh api -X POST repos/GGEdu/edupress-autocorrect-app/pages -f build_type=workflow`: GitHub lo aceptó en este repo privado. El sitio es público: nada de datos del alumnado ni configuración privada.
- Logos de la plantilla ocultos (`logos.ts`, `visible`) y marca de agua a 0: eran de ejemplo.
- Convención: los motivos de `docs/src/guia/decisiones/index.md` salen solo de las notas, el README, la investigación, `.asork/estado.md` o el código.
