---
layout: doc
title: Pruebas y esta web
description: Las pruebas automáticas del corrector, cómo probar en local con una clave y cómo se construye y publica esta documentación.
sidebar: true
outline: [2, 3]
aside: true
---

# Pruebas y esta web

## Pruebas del corrector

```bash
python3 -m unittest discover -s tests
```

No necesitan clave ni red: un servidor falso compatible con OpenAI (`tests/apoyo.py`) responde a las peticiones con lo que cada prueba le indica y guarda lo que recibe. Cubren la lectura de formularios, el prompt, los reintentos de la API, el recálculo de la nota, el saneado del comentario, el guardado, los ZIP y los formatos de fichero, la corrección por lote y los desplegables.

Dos pruebas vigilan los formularios del repo:

- que los desplegables están al día con `skills/` y `agentes/`;
- que son YAML válido y sus etiquetas coinciden con las que espera `leer_issue.py`.

Si cambias una skill o un agente a mano en local, ejecuta `python3 corrector/formularios.py` antes del commit.

## Probar en local con una clave

Con la clave en una variable de entorno, sin que quede en el historial de la terminal:

```bash
read -rs IA_CLAVE && export IA_CLAVE
```

```bash
rm -rf trabajo && cp -r ejemplos/primo trabajo && python3 corrector/corregir.py trabajo && python3 corrector/informe.py trabajo/resultado.json
```

`IA_URL` e `IA_MODELO` funcionan igual que en GitHub. `trabajo/` está en `.gitignore`.

## Esta web

Es un sitio [VitePress](https://vitepress.dev/) hecho con la plantilla [EduPress](https://github.com/GGEdu/EduPress) (commit `2f9b049`), en la carpeta `docs/` del repo.

```
docs/
├── investigacion-stack-2026-12-02.md   el estudio previo; la web lo incluye
├── package.json                        VitePress y los plugins de EduPress
├── src/
│   ├── index.md                        portada
│   ├── guia/                           estas páginas
│   └── .vitepress/config/              ruta base, colores, logos y menú (units.json)
└── docs/                               salida del build (no se sube)
```

Construir y ver en local:

```bash
cd docs && npm ci --legacy-peer-deps
```

```bash
npm run dev
```

```bash
npm run build
```

`npm run dev` sirve la web en `http://localhost:5173/edupress-autocorrect-app/`. `npm run build` deja el sitio en `docs/docs/` y falla si hay un enlace interno roto.

### Publicación

El workflow «Publicar la documentación» (`.github/workflows/docs.yml`) construye la web y la publica en GitHub Pages con cada push a `main` que toque `docs/`. También se lanza a mano.

Solo corre en el repo original: el trabajo lleva la condición `github.repository == 'GGEdu/edupress-autocorrect-app'`. En las copias de los docentes se salta, sin fallar y sin pedir ninguna configuración. El motivo está en [Decisiones](../decisiones/#esta-documentacion-en-pages-solo-desde-el-repo-original).

La web es pública aunque el repo sea privado. No contiene datos del alumnado ni configuración privada: solo cómo funciona la app.
