"""Entregas que sube el docente a practicas/<práctica>/entregas/, agrupadas por alumno.

En entregas/ cada elemento es la entrega de un alumno, que se llama como el elemento sin la extensión:
    A07.php     un fichero (A07)
    A08/        una carpeta (A08), con todos sus ficheros
    A09.zip     un ZIP (A09): la práctica completa de un solo alumno, tenga dentro las carpetas
                que tenga (src/ y docs/, o app/, routes/ y artisan). Nunca se reparte entre
                varios alumnos: para corregir a varios se sube un ZIP por alumno. Las carpetas que
                lo envuelven todo (A09/…, garcia_p3/…) se quitan de las rutas y no dan nombre al
                alumno. Los ZIP que hay dentro no se abren.

Los ZIP se leen en memoria: nada de lo que traen se escribe en disco. Los topes de
tamaño y de número de ficheros son comunes a toda la subida.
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
    """Bytes y ficheros que quedan para toda una subida (se comparte entre sus elementos)."""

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


def _sin_envoltorio(entradas: list[tuple[str, bytes]]) -> list[tuple[str, bytes]]:
    """Quita de las rutas las carpetas raíz que lo envuelven todo (A09/…, garcia_p3/src/…)."""
    while entradas and all("/" in ruta for ruta, _ in entradas) and len({r.split("/")[0] for r, _ in entradas}) == 1:
        entradas = [(ruta.split("/", 1)[1], datos) for ruta, datos in entradas]
    return entradas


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
    """La entrega del alumno de un elemento de entregas/ ([] si ya no existe). Los errores van en Entrega.error."""
    presupuesto = presupuesto or Presupuesto()
    ruta = carpeta_entregas / clave
    if ruta.is_symlink() or not ruta.exists():  # enlace simbólico, o borrado en el mismo push
        return []
    contenido: list[tuple[str, bytes]] = []
    error = ""
    if ruta.is_dir():
        alumno, contenido = clave, _de_carpeta(ruta, presupuesto)
    else:
        alumno = _alumno(clave)
        presupuesto.gastar(ruta.stat().st_size, clave)
        if ruta.suffix.lower() == ".zip":
            try:
                contenido = _sin_envoltorio(_leer_zip(ruta.read_bytes(), clave, presupuesto))
            except PresupuestoAgotado:
                raise
            except EntregaInvalida as fallo:
                error = str(fallo)
        else:
            contenido = [(clave, ruta.read_bytes())]
    return [Entrega(alumno, _texto(contenido) if contenido else "", tuple(r for r, _ in sorted(contenido)),
                    error or ("" if contenido else "La entrega está vacía."))]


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
