"""Ficheros de prueba hechos en memoria: Word, OpenDocument, PDF y ZIP."""

import io
import zipfile


def zip_de(entradas: dict[str, bytes], compresion: int = zipfile.ZIP_STORED) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compresion) as z:
        for nombre, datos in entradas.items():
            z.writestr(nombre, datos)
    return buffer.getvalue()


def zip_que_miente(nombre: str, datos: bytes, declarado: int) -> bytes:
    """Un ZIP comprimido que dice que su único fichero ocupa `declarado` bytes."""
    crudo = bytearray(zip_de({nombre: datos}, zipfile.ZIP_DEFLATED))
    real, falso = len(datos).to_bytes(4, "little"), declarado.to_bytes(4, "little")
    for firma, posicion in ((b"PK\x03\x04", 22), (b"PK\x01\x02", 24)):
        i = crudo.index(firma) + posicion
        assert crudo[i:i + 4] == real
        crudo[i:i + 4] = falso
    return bytes(crudo)


def docx(parrafos: list[str]) -> bytes:
    return docx_xml("".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in parrafos))


def docx_xml(cuerpo: str) -> bytes:
    xml = f'<?xml version="1.0"?><w:document xmlns:w="w"><w:body>{cuerpo}</w:body></w:document>'
    return zip_de({"word/document.xml": xml.encode()})


def odt(parrafos: list[str]) -> bytes:
    return odt_xml("".join(f"<text:p>{p}</text:p>" for p in parrafos))


def odt_xml(cuerpo: str) -> bytes:
    return zip_de({"content.xml": f'<office:document-content><office:body>{cuerpo}</office:body></office:document-content>'.encode()})


def pdf(texto: str) -> bytes:
    """Un PDF de una página con una línea de texto (ASCII)."""
    flujo = f"BT /F1 12 Tf 72 720 Td ({texto}) Tj ET".encode()
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(flujo)).encode() + b" >>\nstream\n" + flujo + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    salida = bytearray(b"%PDF-1.4\n")
    posiciones = []
    for i, obj in enumerate(objetos, 1):
        posiciones.append(len(salida))
        salida += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(salida)
    salida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode()
    salida += b"".join(f"{p:010d} 00000 n \n".encode() for p in posiciones)
    salida += f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(salida)
