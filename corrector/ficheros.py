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
import tempfile
import zipfile
import zlib
from pathlib import Path, PurePosixPath

MAX_XML = 20 * 1024 * 1024
MAX_SALIDA_PDF = 4 * 1024 * 1024
BINARIOS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".ico", ".svgz", ".tif", ".tiff",
    ".mp3", ".wav", ".ogg", ".mp4", ".mov", ".avi", ".webm",
    ".exe", ".dll", ".so", ".o", ".class", ".jar", ".pyc", ".bin",
    ".sqlite", ".db", ".ttf", ".otf", ".woff", ".woff2",
    ".zip", ".7z", ".rar", ".gz", ".tgz", ".xz", ".bz2",
}
DOCUMENTOS_XML = {
    ".docx": "word/document.xml",
    ".odt": "content.xml",
}
# Lo que en el XML es una etiqueta y en el texto, un signo: sin esto, «return⇥1» queda «return1» y el
# código pierde la sangría. Los tabuladores de Word que llevan atributos son del estilo del párrafo.
SIGNOS_XML = {
    "</w:p>": "\n", "<w:br/>": "\n", "<w:cr/>": "\n", "<w:tab/>": "\t", "<w:noBreakHyphen/>": "-",
    "</text:p>": "\n", "</text:h>": "\n", "<text:line-break/>": "\n", "<text:tab/>": "\t", "<text:s/>": " ",
}
MAX_ESPACIOS = 100


class FicheroIlegible(Exception):
    pass


def leer_miembro(z: zipfile.ZipFile, info: zipfile.ZipInfo) -> bytes:
    """El contenido de un miembro del ZIP, a trozos. El tamaño que declara lo escribe quien hace el
    ZIP: `z.read` descomprime de golpe todo lo que haya, y así no pasa de lo declarado (si no cuadra,
    BadZipFile). bzip2 y LZMA no se pueden leer a trozos pequeños, así que no se admiten."""
    if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
        raise NotImplementedError("compresión no admitida")
    with z.open(info) as miembro:
        return b"".join(iter(lambda: miembro.read(64 * 1024), b""))


def _orden_pdf() -> list[str]:
    """pdftotext con topes de memoria, CPU y salida si hay prlimit: el PDF lo sube un alumno."""
    orden = ["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"]
    if shutil.which("prlimit"):
        return ["prlimit", "--as=1073741824", "--cpu=60", f"--fsize={MAX_SALIDA_PDF}", "--", *orden]
    return orden


def _pdf(datos: bytes) -> str:
    # Con prlimit delante, que falte pdftotext parecería un PDF dañado.
    if not shutil.which("pdftotext"):
        raise FicheroIlegible("falta pdftotext para leer PDF")
    with tempfile.TemporaryFile() as salida:  # a un fichero: el tope de salida no vale para una tubería
        try:
            # Sin el entorno del runner: pdftotext no necesita ver IA_CLAVE ni GH_TOKEN.
            r = subprocess.run(_orden_pdf(), input=datos, stdout=salida, stderr=subprocess.DEVNULL, timeout=120,
                               env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"})
        except subprocess.TimeoutExpired:
            raise FicheroIlegible("el PDF tarda demasiado en leerse") from None
        salida.seek(0)
        leido = salida.read(MAX_SALIDA_PDF)
    if r.returncode != 0 and len(leido) < MAX_SALIDA_PDF:
        raise FicheroIlegible("el PDF está dañado o protegido")
    texto = leido.decode("utf-8", "replace").strip()
    if not texto:
        raise FicheroIlegible("el PDF no tiene texto: puede ser una imagen escaneada")
    return texto


def _documento_xml(datos: bytes, miembro: str) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            info = z.getinfo(miembro)
            if info.file_size > MAX_XML:
                raise FicheroIlegible("el documento es demasiado grande")
            xml = leer_miembro(z, info).decode("utf-8", "replace")
        # Lo que se borró con el control de cambios de Word ya no es parte de la entrega.
        xml = re.sub(r"<w:delText[^<>]*>[^<]*</w:delText>", "", xml)
        xml = re.sub(r'<w:br w:type="[^"<>]*"/>', "\n", xml)
        xml = re.sub(r'<text:s text:c="(\d{1,9})"/>', lambda m: " " * min(int(m[1]), MAX_ESPACIOS), xml)
        for etiqueta, signo in SIGNOS_XML.items():
            xml = xml.replace(etiqueta, signo)
        # `[^<>]`, y no `[^>]`: con muchos «<» sin cerrar, el tiempo se dispararía.
        texto = html.unescape(re.sub(r"<[^<>]*>", "", xml))
    except (zipfile.BadZipFile, KeyError, zlib.error, RuntimeError, NotImplementedError, EOFError, OSError, ValueError):
        raise FicheroIlegible("el documento está dañado o protegido") from None
    return re.sub(r"\n{3,}", "\n\n", texto).strip()


def _utf16(datos: bytes) -> str | None:
    """Lo que guardan PowerShell y el Bloc de notas de Windows. None si solo lo parece (es binario)."""
    try:
        texto = datos.decode("utf-16")
    except UnicodeDecodeError:
        return None
    return None if "\x00" in texto else texto


def texto_de(nombre: str, datos: bytes) -> str | None:
    """Texto del fichero, o None si es binario (imagen, ejecutable…). FicheroIlegible si no se puede leer."""
    extension = PurePosixPath(nombre).suffix.lower()
    if extension == ".pdf":
        return _pdf(datos)
    if extension in DOCUMENTOS_XML:
        return _documento_xml(datos, DOCUMENTOS_XML[extension])
    if extension in BINARIOS:
        return None
    if datos[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return _utf16(datos)
    if b"\x00" in datos[:8192]:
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
