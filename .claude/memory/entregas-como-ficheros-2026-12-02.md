---
name: entregas-como-ficheros
description: Las prácticas se entregan como ficheros en practicas/<nombre>/entregas/ y se corrigen solas con corregir-entregas.yml
type: project
updated: 2026-12-02
---
- El formulario «Nueva práctica» guarda `practicas/<nombre>/` y responde con el enlace a la página de subida de `entregas/`; cada subida a `practicas/*/entregas/` la corrige sola `corregir-entregas.yml`.
- Formatos admitidos: un fichero, una carpeta o un ZIP por alumno (un ZIP nunca es de varios, ver [[zip-un-alumno]]); PDF, Word y OpenDocument se convierten a texto; la corrección va en paralelo.
- Salida: un issue por práctica con tabla, un comentario por alumno y `notas.csv` en UTF-8 con BOM y sin fórmulas.
