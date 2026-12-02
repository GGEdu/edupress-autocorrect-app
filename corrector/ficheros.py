"""Texto de los ficheros que sube el docente: código, Markdown, texto, PDF, Word y OpenDocument.

Solo librería estándar más `pdftotext` (poppler-utils) para los PDF. Word (.docx) y
OpenDocument (.odt) son ZIP con XML dentro: se saca el texto de los párrafos.
"""

import html
import io
import os
import re
import shutil
import subprocess
import zipfile
import zlib
from pathlib import Path, PurePosixPath

MAX_XML = 20 * 1024 * 1024
BINARIOS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".ico", ".svgz", ".tif", ".tiff",
    ".mp3", ".wav", ".ogg", ".mp4", ".mov", ".avi", ".webm",
    ".exe", ".dll", ".so", ".o", ".class", ".jar", ".pyc", ".bin",
    ".sqlite", ".db", ".ttf", ".otf", ".woff", ".woff2",
    ".zip", ".7z", ".rar", ".gz", ".tgz", ".xz", ".bz2",
}
DOCUMENTOS_XML = {
    ".docx": ("word/document.xml", "</w:p>"),
    ".odt": ("content.xml", "</text:p>"),
}


class FicheroIlegible(Exception):
    pass


def _orden_pdf() -> list[str]:
    """pdftotext con topes de memoria y CPU si hay prlimit: el PDF lo sube un alumno."""
    orden = ["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"]
    if shutil.which("prlimit"):
        return ["prlimit", "--as=1073741824", "--cpu=60", "--", *orden]
    return orden


def _pdf(datos: bytes) -> str:
    try:
        # Sin el entorno del runner: pdftotext no necesita ver IA_CLAVE ni GH_TOKEN.
        r = subprocess.run(_orden_pdf(), input=datos, capture_output=True, timeout=120,
                           env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"})
    except FileNotFoundError:
        raise FicheroIlegible("falta pdftotext para leer PDF") from None
    except subprocess.TimeoutExpired:
        raise FicheroIlegible("el PDF tarda demasiado en leerse") from None
    if r.returncode != 0:
        raise FicheroIlegible("el PDF está dañado o protegido")
    texto = r.stdout.decode("utf-8", "replace").strip()
    if not texto:
        raise FicheroIlegible("el PDF no tiene texto (¿es una imagen escaneada?)")
    return texto


def _documento_xml(datos: bytes, miembro: str, fin_parrafo: str) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            info = z.getinfo(miembro)
            if info.file_size > MAX_XML:
                raise FicheroIlegible("el documento es demasiado grande")
            xml = z.read(info).decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError, zlib.error, RuntimeError, NotImplementedError, EOFError, OSError):
        raise FicheroIlegible("el documento está dañado o protegido") from None
    xml = xml.replace(fin_parrafo, "\n").replace("<text:line-break/>", "\n").replace("<w:br/>", "\n")
    texto = html.unescape(re.sub(r"<[^>]+>", "", xml))
    return re.sub(r"\n{3,}", "\n\n", texto).strip()


def texto_de(nombre: str, datos: bytes) -> str | None:
    """Texto del fichero, o None si es binario (imagen, ejecutable…). FicheroIlegible si no se puede leer."""
    extension = PurePosixPath(nombre).suffix.lower()
    if extension == ".pdf":
        return _pdf(datos)
    if extension in DOCUMENTOS_XML:
        return _documento_xml(datos, *DOCUMENTOS_XML[extension])
    if extension in BINARIOS or b"\x00" in datos[:8192]:
        return None
    try:
        return datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        return datos.decode("latin-1")


def documento(carpeta: Path, base: str) -> str:
    """Texto de <carpeta>/<base>.<ext>: enunciado.md, rubrica.pdf, solucion.php…"""
    candidatos = sorted(
        (p for p in carpeta.glob(f"{base}.*") if p.is_file() and not p.is_symlink()),
        key=lambda p: (p.suffix.lower() not in (".md", ".txt"), p.name),
    )
    if not candidatos:
        raise FicheroIlegible(f"falta {base} en {carpeta.name}/ (por ejemplo, {base}.md o {base}.pdf)")
    ruta = candidatos[0]
    texto = texto_de(ruta.name, ruta.read_bytes())
    if not texto or not texto.strip():
        raise FicheroIlegible(f"{ruta.name} está vacío o no tiene texto")
    return texto
