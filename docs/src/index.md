---
layout: home

hero:
  name: "EduPress Autocorrect"
  text: "Corrección de actividades con IA dentro de GitHub"
  tagline: "Formularios de issue, GitHub Actions y una API compatible con OpenAI. Sin servidor y sin git: cada docente trabaja en su copia privada del repo."
  actions:
    - theme: brand
      text: Puesta en marcha →
      link: /guia/empezar/puesta-en-marcha
    - theme: alt
      text: Qué formulario usar
      link: /guia/formularios/
    - theme: alt
      text: Decisiones
      link: /guia/decisiones/

features:
  - icon: 📝
    title: Formularios de issue
    details: Nueva corrección, Nueva práctica, Nueva skill y Nuevo agente. Se rellenan en la web de GitHub y cada uno lanza su workflow.
    link: /guia/formularios/
  - icon: 📦
    title: Entregas como ficheros
    details: "Ficheros, carpetas, PDF, Word, OpenDocument o un ZIP por alumno. Cada subida se corrige sola: llega un issue con la tabla de notas, y notas.csv queda como artefacto."
    link: /guia/formularios/entregas
  - icon: ⚙️
    title: GitHub Actions como servidor
    details: Todo corre en los runners del repo privado de cada docente, dentro de los minutos de GitHub Free.
    link: /guia/funcionamiento/
  - icon: 🔌
    title: Cualquier API compatible con OpenAI
    details: NVIDIA por defecto. Gemini, Cloudflare, Groq, OpenRouter, Anthropic u OpenAI cambiando dos variables. Una petición por entrega.
    link: /guia/empezar/proveedores
  - icon: 🧩
    title: Skills y agentes
    details: Cómo se corrige cada tipo de práctica, en el formato estándar SKILL.md. El agente corrector las junta en el prompt.
    link: /guia/funcionamiento/prompt
  - icon: 🛡️
    title: Nota comprobada
    details: La nota publicada es la suma de los criterios. El comentario se sanea y no se publica si contiene el valor de un secreto.
    link: /guia/funcionamiento/nota-y-comentario
---
