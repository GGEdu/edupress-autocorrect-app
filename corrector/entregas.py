"""Entregas que sube el docente a practicas/<práctica>/entregas/, agrupadas por alumno.

En entregas/ cada elemento es la entrega de un alumno, que se llama como el elemento sin la extensión:
    A07.php     un fichero (A07)
    A08/        una carpeta (A08), con todos sus ficheros
    A09.zip     un ZIP (A09): la práctica completa de un solo alumno, tenga dentro las carpetas
                que tenga (src/ y docs/, o app/, routes/ y artisan). Nunca se reparte entre
                varios alumnos: para corregir a varios se sube un ZIP por alumno. Las carpetas que
                lo envuelven todo (A09/…, garcia_p3/…) se quitan de las rutas y no dan nombre al
                alumno. Los ZIP que hay dentro no se abren.

Los ZIP se leen en memoria: nada de lo que traen se escribe en disco. Los topes de tamaño, de
número de ficheros y de tiempo son de cada alumno: si uno se pasa, o trae un fichero dañado, el
error es solo suyo. Los enlaces simbólicos se ignoran.

Lo que la IA no llega a ver (imágenes, ficheros dañados, lo que pasa de MAX_TEXTO, dependencias) va
en `Entrega.avisos`, que acaban en las alertas para el docente. Si no se ha podido leer nada, la
entrega lleva un error y no se corrige: una nota sobre algo que nadie ha leído parecería buena.
"""

import io
import re
import time
import zipfile
import zlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import ficheros

RUTA_ENTREGA = re.compile(r"^practicas/([^/]+)/entregas/(.+)$")
IGNORAR = {".gitkeep", ".ds_store", "thumbs.db", "desktop.ini", "__macosx"}
# Lo que instalan o generan las herramientas. Gastaría el espacio del código del alumno.
GENERADOS = {".git", "vendor", "node_modules", "composer.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml"}
MAX_BYTES = 200 * 1024 * 1024
MAX_FICHEROS = 3000
MAX_TEXTO = 60_000
# Cada PDF o Word cuesta CPU, y un ZIP pequeño puede traer cientos.
DOCUMENTOS = {".pdf", ".docx", ".odt"}
MAX_DOCUMENTOS = 20
MAX_SEGUNDOS = 40
MAX_NOMBRES = 5


class EntregaInvalida(Exception):
    """`codigo` es estable, para quien quiera traducir el aviso."""

    codigo = "invalid_zip"


class PresupuestoAgotado(EntregaInvalida):
    """La entrega pasa del tope de tamaño o de ficheros."""

    codigo = "too_large"


@dataclass(frozen=True)
class Entrega:
    """`avisos` es lo que el docente tiene que saber de la lectura. Con `error` no se corrige, y
    `codigo` dice cuál es: invalid_zip, too_large, empty o unreadable."""

    alumno: str
    texto: str
    ficheros: tuple[str, ...]
    error: str = ""
    avisos: tuple[str, ...] = ()
    codigo: str = ""


class Presupuesto:
    """Bytes y ficheros que le quedan a la entrega de un alumno."""

    def __init__(self, bytes_max: int = MAX_BYTES, ficheros_max: int = MAX_FICHEROS):
        self.bytes, self.ficheros = bytes_max, ficheros_max

    def gastar(self, tamano: int) -> None:
        self.bytes -= tamano
        self.ficheros -= 1
        if self.bytes < 0:
            raise PresupuestoAgotado(f"La entrega ocupa más de {MAX_BYTES // 2**20} MB descomprimida.")
        if self.ficheros < 0:
            raise PresupuestoAgotado(f"La entrega tiene más de {MAX_FICHEROS} ficheros.")


def _ignorado(ruta: str) -> bool:
    return any(parte.lower() in IGNORAR or parte.startswith("._") for parte in PurePosixPath(ruta).parts)


def _generado(ruta: str) -> str | None:
    """La carpeta o el fichero generado al que pertenece la ruta («vendor/», «composer.lock»), o None."""
    partes = PurePosixPath(ruta).parts
    for i, parte in enumerate(partes):
        if parte.lower() in GENERADOS:
            return parte.lower() + ("/" if i < len(partes) - 1 else "")
    return None


def _escribible(ruta: str) -> str:
    """Un nombre que no es UTF-8 (llega por git) no se puede escribir en ningún fichero: se cambia por «?»."""
    return ruta.encode("utf-8", "replace").decode("utf-8")


def _lista(nombres: list[str]) -> str:
    cortos = [n if len(n) <= 100 else n[:99] + "…" for n in nombres[:MAX_NOMBRES]]
    return ", ".join(cortos) + (f" y {len(nombres) - MAX_NOMBRES} más" if len(nombres) > MAX_NOMBRES else "")


def alumno_de(carpeta_entregas: Path, clave: str) -> str:
    """El alumno de un elemento de entregas/: el nombre de la carpeta, o el del fichero sin la extensión."""
    return clave if (carpeta_entregas / clave).is_dir() else PurePosixPath(clave).stem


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


def _leer_zip(datos: bytes, origen: str, presupuesto: Presupuesto, generados: set[str]) -> list[tuple[str, bytes]]:
    """Ficheros del ZIP como (ruta, bytes), sin rutas absolutas ni «..» y dentro del presupuesto."""
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            salida = []
            for info in z.infolist():
                ruta = info.filename.replace("\\", "/")
                if info.is_dir() or _ignorado(ruta) or (info.external_attr >> 16) & 0o170000 == 0o120000:
                    continue  # carpetas, basura del sistema y enlaces simbólicos
                partes = PurePosixPath(ruta).parts
                if not partes or partes[0] in ("/", "") or ".." in partes:
                    continue
                if generado := _generado(ruta):
                    generados.add(generado)
                    continue
                presupuesto.gastar(info.file_size)
                salida.append(("/".join(partes), ficheros.leer_miembro(z, info)))
            return salida
    except EntregaInvalida:
        raise
    except Exception as error:  # noqa: BLE001 — lo escribe un alumno: cualquier fallo es de su ZIP
        raise EntregaInvalida(f"{origen} no es un ZIP válido o está protegido ({type(error).__name__})") from None


def _sin_envoltorio(entradas: list[tuple[str, bytes]]) -> list[tuple[str, bytes]]:
    """Quita de las rutas las carpetas raíz que lo envuelven todo (A09/…, garcia_p3/src/…)."""
    while entradas and all("/" in ruta for ruta, _ in entradas) and len({r.split("/")[0] for r, _ in entradas}) == 1:
        entradas = [(ruta.split("/", 1)[1], datos) for ruta, datos in entradas]
    return entradas


def _de_carpeta(carpeta: Path, presupuesto: Presupuesto, generados: set[str]) -> list[tuple[str, bytes]]:
    contenido = []
    for p in sorted(carpeta.rglob("*")):
        relativa = p.relative_to(carpeta).as_posix()
        if p.is_symlink() or not p.is_file() or _ignorado(relativa):
            continue
        if generado := _generado(relativa):
            generados.add(generado)
            continue
        presupuesto.gastar(p.stat().st_size)
        contenido.append((relativa, p.read_bytes()))
    return contenido


def _recortar(texto: str) -> str:
    return texto[:MAX_TEXTO] + "\n\n[… entrega recortada: es demasiado larga]"


def _aviso_recorte(fuera: list[str]) -> str:
    return (f"La entrega es demasiado larga: a la IA solo le han llegado los primeros {MAX_TEXTO // 1000}.000 caracteres. "
            f"Se han quedado fuera, enteros o en parte: {_lista(fuera)}. La nota no los tiene en cuenta.")


def _leer(alumno: str, contenido: list[tuple[str, bytes]], generados: set[str]) -> Entrega:
    """El texto de los ficheros del alumno, con lo que no se ha podido leer en los avisos."""
    contenido = sorted((_escribible(ruta), datos) for ruta, datos in contenido)
    rutas = tuple(ruta for ruta, _ in contenido)
    bloques, sin_texto, ilegibles, fuera = [], [], [], []
    if generados:
        bloques.append(f"[No se incluyen dependencias ni ficheros generados: {_lista(sorted(generados))}]")
    largo, leidos, documentos, limite = 0, 0, 0, time.monotonic() + MAX_SEGUNDOS
    for ruta, datos in contenido:
        if largo > MAX_TEXTO:
            fuera.append(ruta)
            continue
        documento = PurePosixPath(ruta).suffix.lower() in DOCUMENTOS
        documentos += documento
        try:
            if documento and documentos > MAX_DOCUMENTOS:
                raise ficheros.FicheroIlegible(f"la entrega trae más de {MAX_DOCUMENTOS} documentos")
            if time.monotonic() > limite:
                raise ficheros.FicheroIlegible("la entrega tarda demasiado en leerse")
            texto = ficheros.texto_de(ruta, datos)
        except Exception as error:  # noqa: BLE001 — un fichero raro no deja al alumno sin los demás
            motivo = str(error) if isinstance(error, ficheros.FicheroIlegible) else f"fallo inesperado, {type(error).__name__}"
            ilegibles.append(f"{ruta} ({motivo})")
            cuerpo = f"[No se ha podido leer: {motivo}]"
        else:
            if texto is None:
                sin_texto.append(ruta)
                cuerpo = "[Fichero binario: no se puede leer como texto]"
            else:
                cuerpo = texto.strip()[:MAX_TEXTO + 1]
                leidos += bool(cuerpo)
        bloques.append(f"### Fichero: {ruta}\n\n{cuerpo or '[Vacío]'}")
        largo += len(bloques[-1]) + 2
        if largo > MAX_TEXTO:
            fuera.append(ruta)

    if not leidos:
        no_leidos = ilegibles + [f"{ruta} (no es texto)" for ruta in sin_texto]
        if no_leidos:
            return Entrega(alumno, "", rutas, codigo="unreadable",
                           error=f"No se ha podido leer ningún fichero de la entrega: {_lista(no_leidos)}. Revísala a mano.")
        solo = f" Solo trae dependencias o ficheros generados: {_lista(sorted(generados))}." if generados else ""
        return Entrega(alumno, "", rutas, codigo="empty", error=f"La entrega está vacía.{solo}")

    avisos = []
    if ilegibles:
        avisos.append(f"No se ha podido leer: {_lista(ilegibles)}. La nota no lo tiene en cuenta.")
    if sin_texto:
        avisos.append(f"La IA no ve las imágenes ni otros ficheros que no son texto: {_lista(sin_texto)}.")
    texto = "\n\n".join(bloques)
    if len(texto) > MAX_TEXTO:
        texto = _recortar(texto)
        avisos.append(_aviso_recorte(fuera))
    return Entrega(alumno, texto, rutas, avisos=tuple(avisos))


def expandir(carpeta_entregas: Path, clave: str, presupuesto: Presupuesto | None = None) -> list[Entrega]:
    """La entrega del alumno de un elemento de entregas/ ([] si ya no existe). Los errores van en Entrega.error."""
    presupuesto = presupuesto or Presupuesto()
    ruta = carpeta_entregas / clave
    if ruta.is_symlink() or not ruta.exists():  # enlace simbólico, o borrado en el mismo push
        return []
    alumno = _escribible(alumno_de(carpeta_entregas, clave))
    generados: set[str] = set()
    try:
        if ruta.is_dir():
            contenido = _de_carpeta(ruta, presupuesto, generados)
        else:
            presupuesto.gastar(ruta.stat().st_size)
            contenido = [(clave, ruta.read_bytes())]
            if ruta.suffix.lower() == ".zip":
                contenido = _sin_envoltorio(_leer_zip(contenido[0][1], _escribible(clave), presupuesto, generados))
    except EntregaInvalida as fallo:
        return [Entrega(alumno, "", (), error=str(fallo), codigo=fallo.codigo)]
    return [_leer(alumno, contenido, generados)]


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
        todos = tuple(f for p in partes for f in p.ficheros)
        texto = "\n\n".join(p.texto for p in partes if p.texto)
        errores = [p.error for p in partes if p.error]
        if not texto:
            unidas.append(Entrega(alumno, "", todos, error=" ".join(errores),
                                  codigo=next((p.codigo for p in partes if p.codigo), "")))
            continue
        avisos = [aviso for p in partes for aviso in p.avisos] + errores
        if len(texto) > MAX_TEXTO:
            texto = _recortar(texto)
            avisos.append(f"Lo que ha entregado este alumno en {len(partes)} partes es demasiado largo junto: a la IA "
                          f"solo le han llegado los primeros {MAX_TEXTO // 1000}.000 caracteres.")
        unidas.append(Entrega(alumno, texto, todos, avisos=tuple(avisos)))
    return unidas
