"""Convierte resultado.json en el comentario Markdown que se publica en el issue.

Uso: python3 corrector/informe.py <resultado.json>
     python3 corrector/informe.py --fallo <título> <error.txt> <url del registro>

El texto viene del modelo y cita la entrega del alumno, así que no es de fiar:
se neutralizan menciones, imágenes y HTML, la evidencia va en un bloque de código
y, si el comentario contiene el valor de algún secreto del entorno, no se publica.
"""

import json
import os
import re
import string
import sys
from pathlib import Path

ANCHO_CERO = "​"
SECRETOS = ("IA_CLAVE", "GH_TOKEN", "GITHUB_TOKEN")


class FugaDeSecreto(Exception):
    pass


def neutralizar(texto: object) -> str:
    """Sin @menciones, sin imágenes ni enlaces Markdown y sin etiquetas HTML.

    Solo se escapa el `<` que puede abrir HTML o un enlace automático (le sigue una letra,
    `/`, `!` o `?`): así `anio < 1970` se lee igual, también dentro de código.
    """
    sin_html = _HTML.sub("&lt;", str(texto)).replace("![", "!" + ANCHO_CERO + "[")
    return _ENLACE.sub("]" + ANCHO_CERO, sin_html).replace("@", "@" + ANCHO_CERO)


_ENLACE = re.compile(r"\](?=[(\[:])")  # [texto](url), [texto][ref] y [ref]: url
_HTML = re.compile(r"<(?=[A-Za-z/!?])")
_TANDA = re.compile(r"`+")


def _trozos(texto: str):
    """(es_codigo, texto) de una línea, con la regla de CommonMark para el código entre comillas
    invertidas: una tanda se cierra con la siguiente de la misma longitud. La tanda que sigue a
    una barra invertida no abre código."""
    inicio = i = 0
    while m := _TANDA.search(texto, i):
        i = m.end()
        if m.start() and texto[m.start() - 1] == "\\":
            continue
        cierre = re.compile(rf"(?<!`)`{{{len(m.group())}}}(?!`)").search(texto, i)
        if cierre:
            yield False, texto[inicio:m.start()]
            yield True, texto[i:cierre.start()]
            inicio = i = cierre.end()
    yield False, texto[inicio:]


def _codigo_html(texto: str) -> str:
    """El código como <code> con todos sus signos en entidades: se ve tal cual y no se interpreta
    nada (ni HTML, ni Markdown, ni barras de tabla)."""
    if len(texto) > 2 and texto[0] == texto[-1] == " " and texto.strip():
        texto = texto[1:-1]
    signos = "".join(f"&#{ord(c)};" if c in string.punctuation else c for c in texto)
    return "<code>" + signos.replace("&#64;", "&#64;" + ANCHO_CERO) + "</code>"


def aviso_de_fallo(titulo: str, error: str, registro: str) -> str:
    """Comentario de fallo. El error puede citar texto del modelo o del proveedor: se neutraliza."""
    lineas = [titulo, ""]
    if error.strip():
        lineas += ["> " + neutralizar(linea) for linea in error.strip().splitlines()] + [""]
    return "\n".join(lineas + [f"Registro: {registro}", ""])


def celda(texto: object) -> str:
    """Texto seguro dentro de una celda de tabla Markdown (y en una línea de lista)."""
    linea = " ".join(str(texto).split())
    return "".join(_codigo_html(t) if es_codigo else neutralizar(t).replace("|", "&#124;")
                   for es_codigo, t in _trozos(linea))


def codigo(texto: object) -> str:
    """Texto literal como code span de una línea, dentro de una celda de tabla."""
    t = " ".join(str(texto).split())
    if not t:
        return ""
    if "|" in t:  # `\\|` partiría la fila si ya hay una barra invertida delante
        return _codigo_html(t)
    valla = "`" * (max((len(m) for m in re.findall(r"`+", t)), default=0) + 1)
    return f"{valla} {t} {valla}"


def numero(valor: float) -> str:
    """5.0 -> «5», 7.5 -> «7,5»."""
    return f"{valor:g}".replace(".", ",")


def informe(resultado: dict) -> str:
    alumno = celda(resultado.get("alumno") or "sin seudónimo")
    lineas = [f"## Corrección de {alumno}: {numero(resultado['nota'])} / {numero(resultado['nota_maxima'])}", ""]
    if resultado["alertas"]:  # lo primero: si el comentario se recorta, no se pierden
        lineas += ["### Alertas para el docente", "", *[f"- {celda(alerta)}" for alerta in resultado["alertas"]], ""]
    lineas += [
        "| Criterio | Puntos | Evidencia | Justificación |",
        "|---|---|---|---|",
    ]
    for c in resultado["criterios"]:
        lineas.append(
            f"| {celda(c['criterio'])} | {numero(c['puntos'])} / {numero(c['maximo'])} "
            f"| {codigo(c.get('evidencia', ''))} | {celda(c['justificacion'])} |"
        )
    if resultado.get("agentes"):
        lineas += ["", "### Nota de cada agente", "",
                   "La nota de cada criterio es la mediana de los agentes. "
                   f"El comentario para el alumno es el de {celda(resultado.get('comentario_de', ''))}, "
                   "el más cercano a la nota de consenso.", "",
                   "| Agente | Nota |", "|---|---|"]
        for a in resultado["agentes"]:
            nota = (f"{numero(a['nota'])} / {numero(a['nota_maxima'])}" if "nota" in a
                    else f"Error: {celda(a.get('error', ''))}")
            lineas.append(f"| {celda(a['agente'])} | {nota} |")
    lineas += ["", "### Comentario para el alumno", "", neutralizar(resultado["comentario_alumno"]).strip()]
    lineas += ["", "---", f"_{pie(resultado)}_", ""]
    return "\n".join(lineas)


def pie(resultado: dict) -> str:
    texto = "Corrección generada con IA: revísala antes de darla por buena."
    if resultado.get("agentes"):
        texto += f" Agentes: {celda(', '.join(a['agente'] for a in resultado['agentes']))}."
    elif resultado.get("agente"):
        texto += f" Agente: {celda(resultado['agente'])}."
    if resultado.get("skills"):
        texto += f" Skills: {celda(', '.join(resultado['skills']))}."
    if resultado.get("modelo"):
        texto += f" Modelo: {celda(resultado['modelo'])}."
    if resultado.get("tokens_entrada") is not None:
        texto += f" Tokens: {resultado['tokens_entrada']} de entrada y {resultado.get('tokens_salida')} de salida."
    if resultado.get("restantes"):
        texto += f" Límite del proveedor ahora mismo: quedan {celda(resultado['restantes'])}."
    return texto


def comprobar_fugas(texto: str, entorno: dict) -> None:
    for nombre in SECRETOS:
        # Por trozos: si se guardó con un salto de línea, entera no aparecería en el texto.
        if any(len(trozo) >= 8 and trozo in texto for trozo in entorno.get(nombre, "").split()):
            raise FugaDeSecreto(f"El comentario contiene el valor de {nombre}; no se publica.")


def main() -> int:
    if len(sys.argv) == 5 and sys.argv[1] == "--fallo":
        titulo, fichero, registro = sys.argv[2:]
        error = Path(fichero).read_text(encoding="utf-8") if Path(fichero).is_file() else ""
        crudo, texto = error, aviso_de_fallo(titulo, error, registro)
    elif len(sys.argv) == 2:
        crudo = Path(sys.argv[1]).read_text(encoding="utf-8")
        texto = informe(json.loads(crudo))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        comprobar_fugas(crudo + texto, os.environ)
    except FugaDeSecreto as error:
        print(error, file=sys.stderr)
        return 3
    sys.stdout.write(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
