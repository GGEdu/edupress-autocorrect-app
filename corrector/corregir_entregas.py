"""Corrige las entregas subidas a practicas/<práctica>/entregas/ y prepara un issue por práctica.

Uso:
    python3 corrector/corregir_entregas.py --cambios <sha_antes> <sha_despues> <dir_salida>
    python3 corrector/corregir_entregas.py --practica <nombre> <dir_salida>

Con --cambios corrige lo que entró en ese push; con --practica, todas las entregas
de la práctica. Si no hay clave o la orden es errónea, sale con 1 y deja error.txt.
Si falla una práctica (sin rúbrica, ZIP dañado…), corrige las demás, sale con 0 y
deja el motivo en <dir_salida>/error.txt. Por cada práctica deja en <dir_salida>/<práctica>/:
    titulo.txt      título del issue
    resumen.md      tabla de notas (cuerpo del issue)
    alumnos/*.md    un comentario por alumno
    notas.csv       notas separadas por «;», con coma decimal
    resultados.json todo lo anterior en bruto

La práctica tiene enunciado.*, solucion.* y rubrica.* (md, txt, pdf, docx…), y
opcionalmente skills.txt y agente.txt. Si agente.txt nombra varios agentes, cada
entrega se corrige con todos a la vez y se publica su consenso (consenso.py).
Variables: las de corregir.py, más IA_PARALELO (entregas a la vez, 4 por defecto;
cada una lanza a la vez a todos sus agentes) e IA_AGENTES_MAX (agentes por práctica,
5 por defecto).

A los MAX_MINUTOS se deja de empezar entregas, para publicar las ya corregidas antes de que
GitHub corte el trabajo (`timeout-minutes` del workflow).
"""

import csv
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import consenso
import corregir
import entregas
import ficheros
import informe

RAIZ = Path(__file__).resolve().parent.parent
SHA = re.compile(r"^[0-9a-f]{7,64}$")
MAX_COMENTARIO = 60_000
# La última entrega que empieza puede tardar media hora: dos peticiones con tres intentos de 300 s.
MAX_MINUTOS = 80
MAX_FILAS_RESUMEN = 400
FORMULA = ("=", "+", "-", "@", "\t", "\r")


class ErrorLote(Exception):
    pass


def rutas_cambiadas(antes: str, despues: str, raiz: Path = RAIZ) -> list[str]:
    if not SHA.match(despues):
        raise ErrorLote(f"SHA no válido: {despues!r}")
    if not SHA.match(antes) or set(antes) == {"0"}:  # primer push de la rama: todo lo que haya
        orden = ["git", "ls-files", "-z", "--", "practicas"]
    else:
        orden = ["git", "diff", "--name-only", "-z", "--no-renames", "--diff-filter=AM", antes, despues, "--", "practicas"]
    r = subprocess.run(orden, cwd=raiz, capture_output=True)
    if r.returncode != 0:  # «antes» ya no existe (force-push): solo lo del último commit
        r = subprocess.run(["git", "show", "--pretty=format:", "--name-only", "-z", "--no-renames",
                            "--diff-filter=AM", despues, "--", "practicas"], cwd=raiz, capture_output=True, check=True)
    return [ruta for ruta in r.stdout.decode("utf-8", "surrogateescape").split("\0") if ruta.strip()]


def documentos_practica(carpeta: Path) -> dict[str, str]:
    textos = {}
    for base in ("enunciado", "solucion", "rubrica"):
        try:
            textos[base] = ficheros.documento(carpeta, base)
        except ficheros.FicheroIlegible as error:
            raise ErrorLote(f"La práctica «{carpeta.name}» no está completa: {error}.") from None
    for opcional in ("skills.txt", "agente.txt"):
        ruta = carpeta / opcional
        textos[opcional] = ruta.read_text(encoding="utf-8") if ruta.is_file() else ""
    return textos


def agentes_de(docs: dict[str, str]) -> list[str]:
    """Los agentes de la práctica, en el orden en que se eligieron (vacío: el corrector por defecto)."""
    return corregir.catalogo.lista_nombres(docs.get("agente.txt", ""))


def corregir_una(docs: dict[str, str], entrega: entregas.Entrega, config: dict, pedir,
                 agente: str | None = None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for base in ("enunciado", "solucion", "rubrica"):
            (d / f"{base}.md").write_text(docs[base], encoding="utf-8")
        (d / "entrega.md").write_text(entrega.texto, encoding="utf-8")
        (d / "alumno.txt").write_text(entrega.alumno, encoding="utf-8")
        for opcional in ("skills.txt", "agente.txt"):
            if docs[opcional].strip():
                (d / opcional).write_text(docs[opcional], encoding="utf-8")
        if agente:
            (d / "agente.txt").write_text(agente, encoding="utf-8")
        return corregir.corregir(d, config, pedir=pedir)


def _intentar(docs, entrega, config, pedir, agente: str | None = None, limite: float | None = None) -> dict:
    base = {"alumno": entrega.alumno, "ficheros": list(entrega.ficheros)}
    if entrega.error:
        return {**base, "error": entrega.error}
    if limite is not None and time.monotonic() > limite:
        return {**base, "error": "No ha dado tiempo a corregirla: hay demasiadas entregas para una sola vez. Sube la variable "
                                 "IA_PARALELO o corrige las que faltan en otra práctica."}
    try:
        return {**base, **corregir_una(docs, entrega, config, pedir, agente)}
    except (corregir.ErrorCorreccion, corregir.catalogo.PiezaDesconocida, corregir.ia.ErrorIA) as error:
        return {**base, "error": str(error)}
    except Exception as error:  # noqa: BLE001 — un fallo raro de un alumno no tumba a los demás
        return {**base, "error": f"Error inesperado ({type(error).__name__}). Mira el registro."}


def corregir_con_varios(docs, todas: list, agentes: list[str], config: dict, pedir, paralelo: int,
                        limite: float | None = None) -> list[dict]:
    """Cada entrega, con todos los agentes a la vez; después, su consenso. Las entregas con error no se envían."""
    tareas = [(i, e, a) for i, e in enumerate(todas) if not e.error for a in agentes]
    with ThreadPoolExecutor(max_workers=max(1, paralelo) * len(agentes)) as grupo:
        hechas = list(grupo.map(lambda t: _intentar(docs, t[1], config, pedir, t[2], limite), tareas))
    por_entrega: dict[int, list[tuple[str, dict]]] = {}
    for (i, _, agente), r in zip(tareas, hechas):
        por_entrega.setdefault(i, []).append((agente, r))
    resultados = []
    for i, e in enumerate(todas):
        base = {"alumno": e.alumno, "ficheros": list(e.ficheros)}
        if e.error:
            resultados.append({**base, "error": e.error})
        else:
            resultados.append(consenso.combinar(base, por_entrega[i]))
    return resultados


def con_las_del_mismo_alumno(carpeta_entregas: Path, claves: list[str]) -> list[str]:
    """Si un alumno sube A07.pdf después de A07.php, se corrigen los dos: la nota nueva es la que se mira."""
    alumnos = {entregas.alumno_de(carpeta_entregas, c) for c in claves}
    return [c for c in entregas.todas_las_claves(carpeta_entregas) if entregas.alumno_de(carpeta_entregas, c) in alumnos]


def poner_avisos(todas: list, resultados: list[dict]) -> None:
    """Añade a las alertas de cada corrección lo que no se ha podido leer y si se ha puntuado sobre
    un máximo distinto del de los demás, que suele ser un criterio que la IA se ha saltado."""
    maximos = Counter(r["nota_maxima"] for r in resultados if "error" not in r)
    veces = max(maximos.values(), default=0)
    comunes = [m for m, n in maximos.items() if n == veces]
    for entrega, r in zip(todas, resultados):
        if "error" in r:
            continue
        avisos = list(entrega.avisos)
        if len(maximos) > 1 and comunes != [r["nota_maxima"]]:
            otros = ", ".join(_numero(m) for m in sorted(maximos) if m != r["nota_maxima"])
            avisos.append(f"Esta entrega se ha puntuado sobre {_numero(r['nota_maxima'])} y otras de la misma práctica, "
                          f"sobre {otros}: comprueba con la rúbrica que no falte ni sobre un criterio.")
        r["alertas"] = avisos + r["alertas"]


def _numero(valor) -> str:
    return informe.numero(valor) if isinstance(valor, (int, float)) else "—"


def _agentes(resultados: list[dict]) -> list[str]:
    """Los agentes de una corrección con consenso, en orden; vacío si corrigió uno solo."""
    nombres: list[str] = []
    for r in resultados:
        for a in r.get("agentes", []):
            if a["agente"] not in nombres:
                nombres.append(a["agente"])
    return nombres


def _rango(r: dict) -> str:
    notas = [a["nota"] for a in r.get("agentes", []) if "nota" in a]
    if not notas:
        return "—"
    bajo, alto = min(notas), max(notas)
    return _numero(bajo) if bajo == alto else f"{_numero(bajo)} a {_numero(alto)}"


def resumen(practica: str, resultados: list[dict], registro: str) -> str:
    agentes = _agentes(resultados)
    lineas = [f"## Corrección de «{informe.celda(practica)}»: {len(resultados)} entrega(s)", ""]
    if agentes:
        lineas += [f"Corrigen {len(agentes)} agentes ({informe.celda(', '.join(agentes))}). La nota es su consenso: "
                   "la mediana de cada criterio. «Agentes» va de la nota más baja a la más alta.", ""]
        lineas += ["| Alumno | Nota | Agentes | Alertas |", "|---|---|---|---|"]
    else:
        lineas += ["| Alumno | Nota | Alertas |", "|---|---|---|"]
    vacia = " |" if agentes else ""
    for r in resultados[:MAX_FILAS_RESUMEN]:
        if "error" in r:
            lineas.append(f"| {informe.celda(r['alumno'])} | — |{vacia} Error: {informe.celda(r['error'])} |")
        else:
            rango = f" {_rango(r)} |" if agentes else ""
            lineas.append(f"| {informe.celda(r['alumno'])} | {_numero(r['nota'])} / {_numero(r['nota_maxima'])} "
                          f"|{rango} {len(r['alertas']) or ''} |")
    if len(resultados) > MAX_FILAS_RESUMEN:
        lineas.append(f"| … y {len(resultados) - MAX_FILAS_RESUMEN} más en el CSV | |{vacia} |")
    lineas += ["", "Cada entrega tiene su corrección en un comentario de este issue."]
    if registro:
        lineas.append(f"Las notas en CSV están en el artefacto «notas» del [registro]({registro}).")
    lineas += ["", "---", "_Corrección generada con IA: revísala antes de darla por buena._", ""]
    return "\n".join(lineas)


def _celda_csv(texto: str) -> str:
    """Texto que Excel no ejecuta como fórmula aunque empiece por «=», «+», «-» o «@»."""
    return "'" + texto if texto.startswith(FORMULA) else texto


def notas_csv(resultados: list[dict]) -> str:
    agentes = _agentes(resultados)
    salida = io.StringIO()
    escritor = csv.writer(salida, delimiter=";", lineterminator="\n")
    escritor.writerow(["alumno", "nota", "nota_maxima", "alertas", "error"] + [f"nota_{a}" for a in agentes])
    for r in resultados:
        de_cada = {a["agente"]: a.get("nota") for a in r.get("agentes", [])}
        escritor.writerow([_celda_csv(r["alumno"]), _numero(r.get("nota")), _numero(r.get("nota_maxima")),
                           _celda_csv(" | ".join(r.get("alertas", []))), _celda_csv(r.get("error", ""))]
                          + [_numero(de_cada.get(a)) for a in agentes])
    return salida.getvalue()


def comentario(r: dict) -> str:
    if "error" in r:
        return f"## {informe.celda(r['alumno'])}: no se ha podido corregir\n\n> {informe.neutralizar(r['error'])}\n"
    texto = informe.informe(r)
    lista = ", ".join(informe.codigo(f[:100]) for f in r["ficheros"][:20])
    if len(r["ficheros"]) > 20:
        lista += f" y {len(r['ficheros']) - 20} más"
    texto = texto.replace("\n\n| Criterio |", f"\n\nFicheros: {lista}\n\n| Criterio |", 1)
    return texto[:MAX_COMENTARIO]


def escribir(salida: Path, practica: str, resultados: list[dict], registro: str, entorno: dict) -> None:
    d = salida / practica
    (d / "alumnos").mkdir(parents=True, exist_ok=True)
    titulo = " ".join(f"Corrección: {practica} ({len(resultados)} entrega(s))".split())[:200]
    textos = {d / "titulo.txt": titulo + "\n",
              d / "resumen.md": resumen(practica, resultados, registro),
              d / "notas.csv": notas_csv(resultados),
              d / "resultados.json": json.dumps(resultados, ensure_ascii=False, indent=2) + "\n"}
    for i, r in enumerate(resultados, 1):
        textos[d / "alumnos" / f"{i:03d}.md"] = comentario(r)
    for ruta, texto in textos.items():
        try:
            informe.comprobar_fugas(texto, entorno)
        except informe.FugaDeSecreto:
            texto = "Este texto contenía el valor de un secreto y no se publica.\n"
        # El CSV con BOM, para que Excel en español lea bien las tildes.
        # Y sin fallar por un signo que no se pueda guardar: se perderían las notas de todos.
        ruta.write_text(texto, encoding="utf-8-sig" if ruta.suffix == ".csv" else "utf-8", errors="replace")


def corregir_practicas(claves: dict[str, list[str]], salida: Path, config: dict, *,
                       raiz: Path = RAIZ, pedir=corregir.ia.pedir, paralelo: int = 4,
                       registro: str = "", entorno: dict | None = None,
                       tope_agentes: int | None = None, limite: float | None = None) -> list[str]:
    """Corrige y escribe; devuelve los errores de práctica (sin enunciado, ZIP dañado…)."""
    errores = []
    for practica, lista in sorted(claves.items()):
        carpeta = raiz / "practicas" / practica
        try:
            if carpeta.is_symlink():
                raise ErrorLote(f"La práctica «{practica}» es un enlace simbólico y no se corrige.")
            docs = documentos_practica(carpeta)
            agentes = agentes_de(docs)
            if len(agentes) > 1:
                try:
                    tope = tope_agentes or corregir.catalogo.tope_agentes(entorno if entorno is not None else os.environ)
                except ValueError as error:
                    raise ErrorLote(str(error)) from None
                if len(agentes) > tope:
                    raise ErrorLote(f"La práctica «{practica}» tiene {len(agentes)} agentes y el tope es {tope}. "
                                    "Quita agentes con «Nueva práctica» o sube la variable IA_AGENTES_MAX.")
            lista = con_las_del_mismo_alumno(carpeta / "entregas", lista)
            todas = entregas.unir([e for clave in lista for e in entregas.expandir(carpeta / "entregas", clave)])
        except ErrorLote as error:
            errores.append(f"«{practica}»: {error}")
            continue
        except Exception as error:  # noqa: BLE001 — una práctica rara no tumba a las demás
            errores.append(f"«{practica}»: error inesperado ({type(error).__name__}). Mira el registro.")
            continue
        if not todas:
            continue
        if len(agentes) > 1:
            resultados = corregir_con_varios(docs, todas, agentes, config, pedir, paralelo, limite)
        else:
            with ThreadPoolExecutor(max_workers=max(1, paralelo)) as grupo:
                resultados = list(grupo.map(lambda e: _intentar(docs, e, config, pedir, limite=limite), todas))
        try:
            poner_avisos(todas, resultados)
            escribir(salida, practica, resultados, registro, entorno if entorno is not None else os.environ)
        except Exception as error:  # noqa: BLE001 — ni una práctica rara impide publicar las demás
            errores.append(f"«{practica}»: no se han podido escribir las notas ({type(error).__name__}).")
    return errores


def entregas_a_la_vez(entorno: dict) -> int:
    valor = (entorno.get("IA_PARALELO") or "").strip() or "4"
    if not re.fullmatch(r"[0-9]{1,3}", valor) or int(valor) < 1:
        raise ErrorLote(f"La variable IA_PARALELO tiene que ser un número entero mayor que 0; ahora vale «{valor}».")
    return int(valor)


def main() -> int:
    limite = time.monotonic() + MAX_MINUTOS * 60
    argumentos = sys.argv[1:]
    if len(argumentos) == 4 and argumentos[0] == "--cambios":
        modo, salida = "cambios", Path(argumentos[3])
    elif len(argumentos) == 3 and argumentos[0] == "--practica":
        modo, salida = "practica", Path(argumentos[2])
    else:
        print(__doc__, file=sys.stderr)
        return 2
    salida.mkdir(parents=True, exist_ok=True)
    try:
        if modo == "cambios":
            claves = entregas.claves_cambiadas(rutas_cambiadas(argumentos[1], argumentos[2]))
        else:
            practica = argumentos[1].strip().strip("/")
            carpeta = RAIZ / "practicas" / practica
            if (not practica or "/" in practica or ".." in practica or not carpeta.is_dir()
                    or carpeta.resolve().parent != (RAIZ / "practicas").resolve()):
                raise ErrorLote(f"No existe la práctica «{practica}» en practicas/.")
            claves = {practica: entregas.todas_las_claves(RAIZ / "practicas" / practica / "entregas")}
        if not any(claves.values()):
            print("No hay entregas que corregir.")
            return 0
        config, paralelo = corregir.configuracion(os.environ), entregas_a_la_vez(os.environ)
    except (ErrorLote, corregir.ErrorCorreccion, subprocess.CalledProcessError) as error:
        (salida / "error.txt").write_text(f"{error}\n", encoding="utf-8")
        print(error, file=sys.stderr)
        return 1
    registro = ""
    if os.environ.get("GITHUB_RUN_ID"):
        registro = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    errores = corregir_practicas(claves, salida, config, paralelo=paralelo, registro=registro, limite=limite)
    if errores:  # se publica lo corregido; el workflow avisa de estos errores aparte
        (salida / "error.txt").write_text("\n".join(errores) + "\n", encoding="utf-8")
        print("\n".join(errores), file=sys.stderr)
    print(f"Prácticas procesadas: {', '.join(sorted(claves))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
