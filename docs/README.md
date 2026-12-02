# Documentación de EduPress Autocorrect

Sitio [VitePress](https://vitepress.dev/) hecho con la plantilla [EduPress](https://github.com/GGEdu/EduPress) (commit `2f9b049`). Se publica en <https://ggedu.github.io/edupress-autocorrect-app/> con `.github/workflows/docs.yml`, solo desde el repo original.

| Ruta | Contenido |
|---|---|
| `src/index.md` | Portada |
| `src/guia/` | Las páginas: empezar, formularios, funcionamiento, base y decisiones |
| `src/.vitepress/config/` | Ruta base (`project.ts`), colores, logos y menú (`units.json`) |
| `investigacion-stack-2026-12-02.md` | El estudio del stack. La página `guia/decisiones/investigacion` lo incluye tal cual |

## Construir

```bash
npm ci --legacy-peer-deps
```

```bash
npm run dev
```

```bash
npm run build
```

`npm run dev` sirve la web en `http://localhost:5173/edupress-autocorrect-app/`. `npm run build` deja el sitio en `docs/` (dentro de esta carpeta, sin subir a git) y falla si hay un enlace interno roto. `npm test` ejecuta las pruebas de la plantilla.

Lo demás (`start-project.sh`, `docker-compose.yml`, `guia-estilo.md`, el tema en `src/.vitepress/theme/`) es de la plantilla EduPress sin cambios.
