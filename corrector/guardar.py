"""Guarda en el repo la skill, el agente o la práctica que llega por formulario.

Uso: python3 corrector/guardar.py <skill|agente|practica> <dir_trabajo>

Lee los ficheros que deja leer_issue.py y escribe:
    skill     skills/<nombre>/SKILL.md (y referencia.md)
    agente    agentes/<nombre>.md
    practica  practicas/<nombre>/{enunciado,solucion,rubrica}.md, skills.txt, agente.txt
              y la carpeta entregas/
Deja en <dir_trabajo> el mensaje del commit (commit.txt) y el comentario del issue
(comentario.md). El commit y el push los hace el workflow.
"""

import os
import re
import sys
import unicodedata
from pathlib import Path

import catalogo

RAIZ = Path(__file__).resolve().parent.parent
TIPOS = ("skill", "agente", "practica")


class DatosInvalidos(Exception):
    pass


def nombre_valido(texto: str) -> str:
    """«Montaje de PC» -> «montaje-de-pc». Falla si no queda un nombre válido."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    nombre = re.sub(r"[^a-z0-9]+", "-", sin_tildes.lower()).strip("-")[:50].strip("-")
    if not catalogo.NOMBRE.match(nombre):
        raise DatosInvalidos(f"«{texto.strip()}» no sirve como nombre: usa letras, números y guiones.")
    return nombre


def _una_linea(texto: str) -> str:
    linea = " ".join(texto.split())
    return '"' + linea.replace("\\", "\\\\").replace('"', '\\"') + '"'


def texto_skill(nombre: str, descripcion: str, instrucciones: str) -> str:
    return f"---\nname: {nombre}\ndescription: {_una_linea(descripcion)}\n---\n\n{instrucciones.strip()}\n"


def texto_agente(nombre: str, descripcion: str, skills: list[str], instrucciones: str) -> str:
    lista = f"skills: {', '.join(skills)}\n" if skills else ""
    return f"---\nname: {nombre}\ndescription: {_una_linea(descripcion)}\n{lista}---\n\n{instrucciones.strip()}\n"


def _leer(d: Path, fichero: str) -> str:
    ruta = d / fichero
    return ruta.read_text(encoding="utf-8").strip() if ruta.is_file() else ""


def _escribir_o_quitar(ruta: Path, texto: str) -> None:
    if texto:
        ruta.write_text(texto + "\n", encoding="utf-8")
    elif ruta.exists():
        ruta.unlink()


def _skills_existentes(raiz: Path, texto: str) -> list[str]:
    skills = catalogo.lista_nombres(texto)
    faltan = [s for s in skills if s not in catalogo.disponibles(raiz, "skill")]
    if faltan:
        raise DatosInvalidos(f"Estas skills no existen: {', '.join(faltan)}. Súbelas antes con «Nueva skill».")
    return skills


def _guardar_skill(raiz: Path, d: Path, nombre: str) -> Path:
    descripcion, instrucciones = _leer(d, "descripcion.txt"), _leer(d, "instrucciones.md")
    if not descripcion or not instrucciones:
        raise DatosInvalidos("Faltan la descripción o las instrucciones.")
    ruta = raiz / "skills" / nombre / "SKILL.md"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto_skill(nombre, descripcion, instrucciones), encoding="utf-8")
    _escribir_o_quitar(ruta.parent / "referencia.md", _leer(d, "referencia.md"))
    return ruta


def _guardar_agente(raiz: Path, d: Path, nombre: str) -> Path:
    descripcion, instrucciones = _leer(d, "descripcion.txt"), _leer(d, "instrucciones.md")
    if not descripcion or not instrucciones:
        raise DatosInvalidos("Faltan la descripción o las instrucciones.")
    skills = _skills_existentes(raiz, _leer(d, "skills.txt"))
    ruta = raiz / "agentes" / f"{nombre}.md"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto_agente(nombre, descripcion, skills, instrucciones), encoding="utf-8")
    return ruta


def _guardar_practica(raiz: Path, d: Path, nombre: str) -> Path:
    documentos = {base: _leer(d, f"{base}.md") for base in ("enunciado", "solucion", "rubrica")}
    if not all(documentos.values()):
        raise DatosInvalidos("Faltan el enunciado, la solución o la rúbrica.")
    skills = _skills_existentes(raiz, _leer(d, "skills.txt"))
    agentes = catalogo.lista_nombres(_leer(d, "agente.txt"))
    faltan = [a for a in agentes if a not in catalogo.disponibles(raiz, "agente")]
    if faltan:
        raise DatosInvalidos(f"Estos agentes no existen: {', '.join(faltan)}. Súbelos antes con «Nuevo agente».")
    try:
        tope = catalogo.tope_agentes(os.environ) if len(agentes) > 1 else 1
    except ValueError as error:
        raise DatosInvalidos(str(error)) from None
    if len(agentes) > tope:
        raise DatosInvalidos(f"Has elegido {len(agentes)} agentes y el tope es {tope}. "
                             "Elige menos o sube la variable IA_AGENTES_MAX.")
    carpeta = raiz / "practicas" / nombre
    (carpeta / "entregas").mkdir(parents=True, exist_ok=True)
    for base, texto in documentos.items():
        (carpeta / f"{base}.md").write_text(texto + "\n", encoding="utf-8")
    _escribir_o_quitar(carpeta / "skills.txt", ", ".join(skills))
    _escribir_o_quitar(carpeta / "agente.txt", ", ".join(agentes))
    marcador = carpeta / "entregas" / ".gitkeep"
    if not marcador.exists():
        marcador.write_text("", encoding="utf-8")
    return carpeta / "enunciado.md"


def guardar(tipo: str, d: Path, raiz: Path = RAIZ) -> tuple[Path, bool]:
    """Escribe la pieza y devuelve (ruta del fichero principal, si ya existía)."""
    nombre = nombre_valido(_leer(d, "nombre.txt"))
    destino = {"skill": raiz / "skills" / nombre / "SKILL.md",
               "agente": raiz / "agentes" / f"{nombre}.md",
               "practica": raiz / "practicas" / nombre / "enunciado.md"}[tipo]
    existia = destino.exists()
    guardar_tipo = {"skill": _guardar_skill, "agente": _guardar_agente, "practica": _guardar_practica}[tipo]
    return guardar_tipo(raiz, d, nombre), existia


def comentario(tipo: str, nombre: str, relativa: Path, existia: bool, entorno: dict) -> str:
    if tipo == "skill":
        accion = "actualizada" if existia else "creada"
        return (f"Skill **{nombre}** {accion} en `{relativa}`.\n\n"
                f"Ya aparece en el desplegable «Skills de la práctica» de los formularios «Nueva práctica» y «Nueva corrección».\n")
    if tipo == "agente":
        accion = "actualizado" if existia else "creado"
        return (f"Agente **{nombre}** {accion} en `{relativa}`.\n\n"
                "Ya aparece en el desplegable «Agente» de los formularios «Nueva práctica» y «Nueva corrección».\n")
    accion = "actualizada" if existia else "creada"
    servidor, repo, rama = (entorno.get(k, "") for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "RAMA"))
    subir = (f"[esta página]({servidor}/{repo}/upload/{rama}/practicas/{nombre}/entregas)"
             if servidor and repo and rama else f"la carpeta `practicas/{nombre}/entregas/`")
    return (
        f"Práctica **{nombre}** {accion} en `practicas/{nombre}/`.\n\n"
        f"**Para corregir, sube las entregas en {subir}** y pulsa *Commit changes*. Puedes subir:\n\n"
        "- un fichero por alumno, con su seudónimo como nombre (`A07.php`, `A08.pdf`);\n"
        "- una carpeta por alumno (`A07/`), si cada entrega tiene varios ficheros;\n"
        "- un ZIP por alumno (`A07.zip`) con su práctica completa: un ZIP es siempre de un solo alumno.\n\n"
        "Cada subida se corrige sola y el resultado llega en un issue nuevo. Se leen código, texto, "
        "Markdown, PDF con texto, Word (.docx) y OpenDocument (.odt). Usa seudónimos: el nombre del "
        "fichero o de la carpeta es lo que aparece como alumno.\n"
    )


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in TIPOS:
        print(__doc__, file=sys.stderr)
        return 2
    tipo, d = sys.argv[1], Path(sys.argv[2])
    try:
        ruta, existia = guardar(tipo, d)
    except (DatosInvalidos, catalogo.PiezaDesconocida) as error:
        (d / "error.txt").write_text(f"{error}\n", encoding="utf-8")
        print(error, file=sys.stderr)
        return 1
    relativa = ruta.relative_to(RAIZ)
    nombre = ruta.stem if tipo == "agente" else ruta.parent.name
    nombre_tipo = {"skill": "skill", "agente": "agente", "practica": "práctica"}[tipo]
    verbo = "actualizada" if existia else "creada"
    if tipo == "agente":
        verbo = "actualizado" if existia else "creado"
    (d / "commit.txt").write_text(f"feat: {nombre_tipo} {nombre} {verbo} desde el formulario\n", encoding="utf-8")
    (d / "comentario.md").write_text(comentario(tipo, nombre, relativa, existia, os.environ), encoding="utf-8")
    print(relativa)
    return 0


if __name__ == "__main__":
    sys.exit(main())
