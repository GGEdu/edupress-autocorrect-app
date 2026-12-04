"""Convierte el issue de un formulario en ficheros de trabajo.

Uso: python3 corrector/leer_issue.py <formulario> <evento.json> <dir_trabajo>
     <formulario>: correccion, practica, skill o agente (.github/ISSUE_TEMPLATE/<formulario>.yml)

GitHub guarda las respuestas del formulario en el cuerpo del issue, cada una bajo
un encabezado «### <etiqueta>», en el orden del formulario y con «_No response_» si
se deja vacía. Solo se abre un apartado con la etiqueta que toca a continuación, así
que un «###» dentro de un apartado se queda en él. En la corrección la entrega va la
última: nada de lo que escriba el alumno cambia la lectura.
"""

import json
import sys
from pathlib import Path

# (etiqueta del formulario, fichero de trabajo, obligatorio), en el orden del formulario.
FORMULARIOS = {
    "correccion": (
        ("Alumno (seudónimo)", "alumno.txt", True),
        ("Skills de la práctica", "skills.txt", False),
        ("Agente", "agente.txt", False),
        ("Enunciado", "enunciado.md", True),
        ("Solución de referencia", "solucion.md", True),
        ("Rúbrica", "rubrica.md", True),
        ("Entrega del alumno", "entrega.md", True),
    ),
    "skill": (
        ("Nombre de la skill", "nombre.txt", True),
        ("Cuándo usarla", "descripcion.txt", True),
        ("Instrucciones de la skill", "instrucciones.md", True),
        ("Material de referencia", "referencia.md", False),
    ),
    "practica": (
        ("Nombre de la práctica", "nombre.txt", True),
        ("Skills de la práctica", "skills.txt", False),
        ("Agentes", "agente.txt", False),
        ("Enunciado", "enunciado.md", True),
        ("Solución de referencia", "solucion.md", True),
        ("Rúbrica", "rubrica.md", True),
    ),
    "agente": (
        ("Nombre del agente", "nombre.txt", True),
        ("Qué hace", "descripcion.txt", True),
        ("Skills que usa siempre", "skills.txt", False),
        ("Instrucciones del agente", "instrucciones.md", True),
    ),
}

# Lo que GitHub escribe cuando un campo se deja vacío. Un desplegable sin elegir puede
# poner «None»; en un texto libre, «None» puede ser contenido real (código Python).
SIN_RESPUESTA = "_No response_"
DESPLEGABLES = {"Skills de la práctica", "Agente", "Agentes", "Skills que usa siempre"}


# Etiquetas antiguas que siguen valiendo: «Nueva práctica» decía «Agente» cuando solo admitía uno.
ALIAS = {"Agentes": ("Agente",)}


class FormularioInvalido(Exception):
    pass


def leer_secciones(cuerpo: str, formulario: str = "correccion") -> dict[str, str]:
    lineas = cuerpo.replace("\r\n", "\n").split("\n")
    pendientes = [etiqueta for etiqueta, _, _ in FORMULARIOS[formulario]]
    secciones: dict[str, list[str]] = {}
    actual = None
    for linea in lineas:
        if pendientes and linea.startswith("### ") and linea[4:].strip() in (pendientes[0], *ALIAS.get(pendientes[0], ())):
            actual = pendientes.pop(0)
            secciones[actual] = []
        elif actual is not None:
            secciones[actual].append(linea)
    textos = {etiqueta: "\n".join(texto).strip() for etiqueta, texto in secciones.items()}
    def vacio(etiqueta: str, texto: str) -> bool:
        return texto == SIN_RESPUESTA or (etiqueta in DESPLEGABLES and texto == "None")

    return {etiqueta: ("" if vacio(etiqueta, texto) else texto) for etiqueta, texto in textos.items()}


def validar(secciones: dict[str, str], formulario: str = "correccion") -> None:
    vacios = [
        etiqueta
        for etiqueta, _, obligatorio in FORMULARIOS[formulario]
        if obligatorio and not secciones.get(etiqueta)
    ]
    if vacios:
        raise FormularioInvalido("Faltan apartados del formulario: " + ", ".join(vacios) + ".")


def escribir(secciones: dict[str, str], destino: Path, formulario: str = "correccion") -> None:
    destino.mkdir(parents=True, exist_ok=True)
    for etiqueta, fichero, _ in FORMULARIOS[formulario]:
        texto = secciones.get(etiqueta, "")
        if texto:
            (destino / fichero).write_text(texto + "\n", encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[1] not in FORMULARIOS:
        print(__doc__, file=sys.stderr)
        return 2
    formulario, evento, destino = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    cuerpo = json.loads(evento.read_text(encoding="utf-8"))["issue"].get("body") or ""
    secciones = leer_secciones(cuerpo, formulario)
    try:
        validar(secciones, formulario)
    except FormularioInvalido as error:
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "error.txt").write_text(str(error) + "\n", encoding="utf-8")
        print(error, file=sys.stderr)
        return 1
    escribir(secciones, destino, formulario)
    print(f"Ficheros de trabajo en {destino}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
