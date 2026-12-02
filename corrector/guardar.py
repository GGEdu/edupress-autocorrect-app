"""Guarda en el repo la skill o el agente que llega por formulario.

Uso: python3 corrector/guardar.py <skill|agente> <dir_trabajo>

Lee nombre.txt, descripcion.txt, instrucciones.md y, según el tipo, referencia.md
o skills.txt. Escribe skills/<nombre>/SKILL.md (y referencia.md) o agentes/<nombre>.md,
y deja en <dir_trabajo> el mensaje del commit (commit.txt) y el comentario del issue
(comentario.md). El commit y el push los hace el workflow.
"""

import re
import sys
import unicodedata
from pathlib import Path

import catalogo

RAIZ = Path(__file__).resolve().parent.parent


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


def guardar(tipo: str, d: Path, raiz: Path = RAIZ) -> tuple[Path, bool]:
    """Escribe la pieza y devuelve (ruta del fichero principal, si ya existía)."""
    nombre = nombre_valido(_leer(d, "nombre.txt"))
    descripcion, instrucciones = _leer(d, "descripcion.txt"), _leer(d, "instrucciones.md")
    if not descripcion or not instrucciones:
        raise DatosInvalidos("Faltan la descripción o las instrucciones.")
    if tipo == "skill":
        ruta = raiz / "skills" / nombre / "SKILL.md"
        contenido = texto_skill(nombre, descripcion, instrucciones)
    else:
        skills = catalogo.lista_nombres(_leer(d, "skills.txt"))
        faltan = [s for s in skills if s not in catalogo.disponibles(raiz, "skill")]
        if faltan:
            raise DatosInvalidos(f"El agente usa skills que no existen: {', '.join(faltan)}. Súbelas antes.")
        ruta = raiz / "agentes" / f"{nombre}.md"
        contenido = texto_agente(nombre, descripcion, skills, instrucciones)

    existia = ruta.exists()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido, encoding="utf-8")
    if tipo == "skill":
        referencia, destino = _leer(d, "referencia.md"), ruta.parent / "referencia.md"
        if referencia:
            destino.write_text(referencia + "\n", encoding="utf-8")
        elif destino.exists():
            destino.unlink()
    return ruta, existia


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("skill", "agente"):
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
    nombre = ruta.parent.name if tipo == "skill" else ruta.stem
    accion = "actualizada" if existia else "creada"
    if tipo == "agente":
        accion = "actualizado" if existia else "creado"
    (d / "commit.txt").write_text(f"feat: {tipo} {nombre} {accion} desde el formulario\n", encoding="utf-8")
    uso = (
        f"Escribe `{nombre}` en «Skills de la práctica» al crear una corrección."
        if tipo == "skill"
        else f"Escribe `{nombre}` en «Agente» al crear una corrección."
    )
    (d / "comentario.md").write_text(
        f"{'Skill' if tipo == 'skill' else 'Agente'} **{nombre}** {accion} en `{relativa}`.\n\n{uso}\n",
        encoding="utf-8",
    )
    print(relativa)
    return 0


if __name__ == "__main__":
    sys.exit(main())
