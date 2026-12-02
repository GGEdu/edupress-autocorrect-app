"""Entregas que sube el docente a practicas/<práctica>/entregas/, agrupadas por alumno.

En entregas/:
    A07.php                 un fichero = un alumno (A07)
    A08/                    una carpeta = un alumno (A08), con todos sus ficheros
    A09.zip, lote.zip       un ZIP, con esta regla:
        - si dentro hay dos o más carpetas o ZIP, cada uno es un alumno (como en entregas/),
          y cada fichero suelto junto a ellos también;
        - si no, el ZIP entero es la entrega de un alumno: se llama como la carpeta
          raíz si todo va dentro de una (A09/...), o como el ZIP (A09.zip).

Los ZIP se leen en memoria: nada de lo que traen se escribe en disco. Los topes de
tamaño y de número de ficheros son comunes a toda la subida, ZIP anidados incluidos.
Los enlaces simbólicos se ignoran. Un ZIP dañado da un error solo para su alumno.
"""

import io
import re
import zipfile
import zlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import ficheros

RUTA_ENTREGA = re.compile(r"^practicas/([^/]+)/entregas/(.+)$")
IGNORAR = {".gitkeep", ".ds_store", "thumbs.db", "desktop.ini", "__macosx"}
MAX_BYTES = 200 * 1024 * 1024
MAX_FICHEROS = 3000
MAX_TEXTO = 60_000


class EntregaInvalida(Exception):
    pass


class PresupuestoAgotado(EntregaInvalida):
    """La subida entera pasa del tope: no se sigue con ningún alumno."""


@dataclass(frozen=True)
class Entrega:
    alumno: str
    texto: str
    ficheros: tuple[str, ...]
    error: str = ""


class Presupuesto:
    """Bytes y ficheros que quedan para toda una subida (se comparte entre ZIP anidados)."""

    def __init__(self, bytes_max: int = MAX_BYTES, ficheros_max: int = MAX_FICHEROS):
        self.bytes, self.ficheros = bytes_max, ficheros_max

    def gastar(self, tamano: int, origen: str) -> None:
        self.bytes -= tamano
        self.ficheros -= 1
        if self.bytes < 0:
            raise PresupuestoAgotado(f"{origen}: la subida ocupa más de {MAX_BYTES // 2**20} MB descomprimida")
        if self.ficheros < 0:
            raise PresupuestoAgotado(f"{origen}: la subida tiene más de {MAX_FICHEROS} ficheros")


def _ignorado(ruta: str) -> bool:
    return any(parte.lower() in IGNORAR or parte.startswith("._") for parte in PurePosixPath(ruta).parts)


def _alumno(nombre: str) -> str:
    return PurePosixPath(nombre).stem if "." in nombre else nombre


def claves_cambiadas(rutas: list[str]) -> dict[str, list[str]]:
    """práctica -> elementos de entregas/ tocados (fichero, carpeta o ZIP de primer nivel)."""
    claves: dict[str, list[str]] = defaultdict(list)
    for ruta in rutas:
        m = RUTA_ENTREGA.match(ruta)
        if not m or _ignorado(m.group(2)):
            continue
        practica, primera = m.group(1), m.group(2).split("/")[0]
        if primera not in claves[practica]:
            claves[practica].append(primera)
    return dict(claves)


def todas_las_claves(carpeta_entregas: Path) -> list[str]:
    if not carpeta_entregas.is_dir() or carpeta_entregas.is_symlink():
        return []
    return sorted(p.name for p in carpeta_entregas.iterdir() if not _ignorado(p.name) and not p.is_symlink())


def _leer_zip(datos: bytes, origen: str, presupuesto: Presupuesto) -> list[tuple[str, bytes]]:
    """Ficheros del ZIP como (ruta, bytes), sin rutas absolutas ni «..» y dentro del presupuesto."""
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            salida = []
            for info in z.infolist():
                if info.is_dir() or _ignorado(info.filename) or (info.external_attr >> 16) & 0o170000 == 0o120000:
                    continue  # carpetas, basura del sistema y enlaces simbólicos
                partes = PurePosixPath(info.filename.replace("\\", "/")).parts
                if not partes or partes[0] in ("/", "") or ".." in partes:
                    continue
                presupuesto.gastar(info.file_size, origen)
                salida.append(("/".join(partes), z.read(info)))
            return salida
    except EntregaInvalida:
        raise
    except (zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError, EOFError, OSError, ValueError) as error:
        raise EntregaInvalida(f"{origen} no es un ZIP válido o está protegido ({type(error).__name__})") from None


def _sin_envoltorio(entradas: list[tuple[str, bytes]], nombre: str) -> tuple[list[tuple[str, bytes]], str]:
    """Quita las carpetas raíz que lo envuelven todo (A07/…, DAW1/…) y devuelve el nombre más interno."""
    while entradas and all("/" in ruta for ruta, _ in entradas) and len({r.split("/")[0] for r, _ in entradas}) == 1:
        nombre = entradas[0][0].split("/")[0]
        entradas = [(ruta.split("/", 1)[1], datos) for ruta, datos in entradas]
    return entradas, nombre


def _desde_zip(datos: bytes, nombre_zip: str, presupuesto: Presupuesto) -> list[tuple[str, list[tuple[str, bytes]], str]]:
    """[(alumno, ficheros, error)] de un ZIP, con la regla del docstring."""
    entradas, nombre = _sin_envoltorio(_leer_zip(datos, nombre_zip, presupuesto), _alumno(nombre_zip))
    contenedores = ({r.split("/")[0] for r, _ in entradas if "/" in r}
                    | {r for r, _ in entradas if "/" not in r and r.lower().endswith(".zip")})
    if len(contenedores) < 2:
        return [(nombre, entradas, "")]
    grupos: dict[str, list[tuple[str, bytes]]] = defaultdict(list)
    errores: dict[str, str] = {}
    for ruta, contenido in entradas:
        if "/" in ruta:
            grupos[ruta.split("/")[0]].append((ruta, contenido))
        elif ruta.lower().endswith(".zip"):  # un ZIP por alumno dentro del ZIP
            try:
                interiores, _ = _sin_envoltorio(_leer_zip(contenido, f"{nombre_zip}/{ruta}", presupuesto), "")
                grupos[_alumno(ruta)] += [(f"{ruta}/{r}", d) for r, d in interiores]
            except PresupuestoAgotado:
                raise
            except EntregaInvalida as error:
                errores[_alumno(ruta)] = str(error)
        else:
            grupos[_alumno(ruta)].append((ruta, contenido))
    alumnos = sorted(set(grupos) | set(errores))
    return [(a, grupos.get(a, []), errores.get(a, "")) for a in alumnos]


def _de_carpeta(carpeta: Path, presupuesto: Presupuesto) -> list[tuple[str, bytes]]:
    contenido = []
    for p in sorted(carpeta.rglob("*")):
        relativa = str(p.relative_to(carpeta))
        if p.is_symlink() or not p.is_file() or _ignorado(relativa):
            continue
        presupuesto.gastar(p.stat().st_size, f"{carpeta.name}/{relativa}")
        contenido.append((relativa, p.read_bytes()))
    return contenido


def _texto(ficheros_alumno: list[tuple[str, bytes]]) -> str:
    bloques = []
    for ruta, datos in sorted(ficheros_alumno):
        try:
            texto = ficheros.texto_de(ruta, datos)
            cuerpo = texto.strip() if texto is not None else "[Fichero binario: no se puede leer como texto]"
        except ficheros.FicheroIlegible as error:
            cuerpo = f"[No se ha podido leer: {error}]"
        bloques.append(f"### Fichero: {ruta}\n\n{cuerpo or '[Vacío]'}")
    texto = "\n\n".join(bloques)
    if len(texto) > MAX_TEXTO:
        texto = texto[:MAX_TEXTO] + "\n\n[… entrega recortada: es demasiado larga]"
    return texto


def expandir(carpeta_entregas: Path, clave: str, presupuesto: Presupuesto | None = None) -> list[Entrega]:
    """Las entregas que salen de un elemento de entregas/. Los errores van en Entrega.error."""
    presupuesto = presupuesto or Presupuesto()
    ruta = carpeta_entregas / clave
    if ruta.is_symlink() or not ruta.exists():  # enlace simbólico, o borrado en el mismo push
        return []
    if ruta.is_dir():
        grupos = [(clave, _de_carpeta(ruta, presupuesto), "")]
    elif ruta.suffix.lower() == ".zip":
        presupuesto.gastar(ruta.stat().st_size, clave)
        try:
            grupos = _desde_zip(ruta.read_bytes(), clave, presupuesto)
        except PresupuestoAgotado:
            raise
        except EntregaInvalida as error:
            grupos = [(_alumno(clave), [], str(error))]
    else:
        presupuesto.gastar(ruta.stat().st_size, clave)
        grupos = [(_alumno(clave), [(clave, ruta.read_bytes())], "")]
    return [
        Entrega(alumno, _texto(contenido) if contenido else "", tuple(r for r, _ in sorted(contenido)),
                error or ("" if contenido else "La entrega está vacía."))
        for alumno, contenido, error in grupos
    ]


def unir(lista: list[Entrega]) -> list[Entrega]:
    """Junta las entregas del mismo alumno (A07.php y A07.pdf, o A07/ y A07.zip) en una sola."""
    por_alumno: dict[str, list[Entrega]] = defaultdict(list)
    for e in lista:
        por_alumno[e.alumno].append(e)
    unidas = []
    for alumno, partes in sorted(por_alumno.items()):
        if len(partes) == 1:
            unidas.append(partes[0])
            continue
        texto = "\n\n".join(p.texto for p in partes if p.texto)
        unidas.append(Entrega(alumno, texto[:MAX_TEXTO], tuple(f for p in partes for f in p.ficheros),
                              " ".join(p.error for p in partes if p.error) if not texto else ""))
    return unidas
