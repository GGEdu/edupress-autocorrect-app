"""Regenera los desplegables de los formularios de issue con las skills y agentes del repo.

Uso: python3 corrector/formularios.py
     Reescribe solo lo que cambia e imprime los ficheros tocados.

En .github/ISSUE_TEMPLATE/*.yml se reescribe lo que va entre las marcas

  # <generado:TIPO>
  # </generado:TIPO>

con TIPO = skills-practica (las skills elegibles en una práctica o corrección: todas
menos las que el agente corrector ya aplica siempre), skills-agente (todas), agente (uno,
para una corrección suelta) o agentes-practica (uno o varios, para una práctica).
Si no hay ninguna opción, el campo se escribe como texto libre: GitHub no admite un
desplegable vacío. Los id y las etiquetas no cambian, así que leer_issue.py sigue igual.
"""

import json
import re
import sys
from pathlib import Path

import catalogo

RAIZ = Path(__file__).resolve().parent.parent
BLOQUE = re.compile(r"^(  # <generado:([a-z-]+)>\n)(.*?)(^  # </generado:\2>\n)", re.MULTILINE | re.DOTALL)
MAX_DESCRIPCION = 140


def _descripcion(raiz: Path, tipo: str, nombre: str) -> str:
    ruta = raiz / "skills" / nombre / "SKILL.md" if tipo == "skill" else raiz / "agentes" / f"{nombre}.md"
    try:
        campos, _ = catalogo.leer_frontmatter(ruta.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return ""
    texto = " ".join(campos.get("description", "").replace("<", "‹").replace(">", "›").split())
    if len(texto) <= MAX_DESCRIPCION:
        return texto
    corte = texto.rfind(". ", 0, MAX_DESCRIPCION)  # por una frase entera; si no hay, por una palabra
    return texto[: corte + 1] if corte > 0 else texto[: MAX_DESCRIPCION - 1].rsplit(" ", 1)[0] + "…"


def _bloque_literal(lineas: list[str], sangria: int) -> str:
    """Escalar literal de YAML (|): cada línea con su sangría, así el texto no puede romper el YAML."""
    prefijo = " " * sangria
    return "|\n" + "".join(f"{prefijo}{linea}\n" for linea in lineas)


def campo(id_: str, etiqueta: str, intro: str, opciones: list[tuple[str, str]], *,
          multiple: bool, defecto: str | None = None) -> str:
    lineas = [intro] + [f"- `{nombre}`: {descripcion}" if descripcion else f"- `{nombre}`"
                        for nombre, descripcion in opciones]
    texto = [f"  - type: {'dropdown' if opciones else 'input'}", f"    id: {id_}", "    attributes:",
             f"      label: {etiqueta}", f"      description: {_bloque_literal(lineas, 8).rstrip()}"]
    if opciones:
        if multiple:
            texto.append("      multiple: true")
        texto.append("      options:")
        texto += [f"        - {json.dumps(nombre)}" for nombre, _ in opciones]  # JSON es YAML válido
        nombres = [n for n, _ in opciones]
        if defecto in nombres:
            texto.append(f"      default: {nombres.index(defecto)}")
    else:
        texto.append('      placeholder: "Todavía no hay ninguna. Créala con el formulario «Nueva skill»."')
    texto += ["    validations:", "      required: false"]
    return "\n".join(texto) + "\n"


def _skills_del_corrector(raiz: Path) -> set[str]:
    try:
        return set(catalogo.cargar_agente(raiz, "corrector").skills)
    except catalogo.PiezaDesconocida:
        return set()


def bloque(tipo: str, raiz: Path = RAIZ) -> str:
    skills = catalogo.disponibles(raiz, "skill")
    if tipo == "agente":
        opciones = [(a, _descripcion(raiz, "agente", a)) for a in catalogo.disponibles(raiz, "agente")]
        return campo("agente", "Agente", "Quién corrige. Si no sabes cuál, deja `corrector`.",
                     opciones, multiple=False, defecto="corrector")
    if tipo == "agentes-practica":
        opciones = [(a, _descripcion(raiz, "agente", a)) for a in catalogo.disponibles(raiz, "agente")]
        return campo("agente", "Agentes",
                     f"Quién corrige. Si eliges varios, cada entrega se corrige con todos y la nota es su consenso "
                     f"(hasta {catalogo.MAX_AGENTES}, o lo que diga la variable IA_AGENTES_MAX). "
                     "Si no sabes cuál, deja `corrector`.",
                     opciones, multiple=True, defecto="corrector")
    if tipo == "skills-agente":
        opciones = [(s, _descripcion(raiz, "skill", s)) for s in skills]
        return campo("skills", "Skills que usa siempre",
                     "Las que el agente aplica en todas sus correcciones. Conviene incluir `corregir-con-rubrica`.",
                     opciones, multiple=True)
    if tipo == "skills-practica":
        siempre = _skills_del_corrector(raiz)
        opciones = [(s, _descripcion(raiz, "skill", s)) for s in skills if s not in siempre]
        aviso = f" (`{'`, `'.join(sorted(siempre))}`)" if siempre else ""
        return campo("skills", "Skills de la práctica",
                     f"Cómo se corrige este tipo de práctica. Las del agente{aviso} se aplican siempre; elige aquí las demás.",
                     opciones, multiple=True)
    raise ValueError(f"Tipo de bloque desconocido: {tipo}")


def regenerar(raiz: Path = RAIZ) -> list[Path]:
    cambiados = []
    for plantilla in sorted((raiz / ".github" / "ISSUE_TEMPLATE").glob("*.yml")):
        texto = plantilla.read_text(encoding="utf-8")
        nuevo = BLOQUE.sub(lambda m: m.group(1) + bloque(m.group(2), raiz) + m.group(4), texto)
        if nuevo != texto:
            plantilla.write_text(nuevo, encoding="utf-8")
            cambiados.append(plantilla)
    return cambiados


def main() -> int:
    if len(sys.argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    for ruta in regenerar():
        print(ruta.relative_to(RAIZ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
