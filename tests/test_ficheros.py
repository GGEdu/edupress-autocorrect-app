import shutil
import tempfile
import time
import tracemalloc
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from apoyo import RAIZ  # noqa: F401  (añade corrector/ al path)
from documentos import docx, docx_xml, odt, odt_xml, pdf, zip_de, zip_que_miente

import ficheros


class TextoDe(unittest.TestCase):
    def test_codigo_y_texto(self):
        self.assertEqual(ficheros.texto_de("a.php", "<?php echo 'á';".encode()), "<?php echo 'á';")
        self.assertEqual(ficheros.texto_de("a.txt", "año".encode("latin-1")), "año")

    def test_binarios_devuelven_none(self):
        self.assertIsNone(ficheros.texto_de("foto.png", b"\x89PNG..."))
        self.assertIsNone(ficheros.texto_de("raro.dat", b"abc\x00def"))

    def test_word_y_opendocument(self):
        self.assertEqual(ficheros.texto_de("e.docx", docx(["Hola &amp; adiós", "Segunda"])), "Hola & adiós\nSegunda")
        self.assertEqual(ficheros.texto_de("e.odt", odt(["Uno", "Dos"])), "Uno\nDos")

    def test_word_danado(self):
        with self.assertRaisesRegex(ficheros.FicheroIlegible, "dañado"):
            ficheros.texto_de("e.docx", b"no es un zip")

    def test_word_y_opendocument_conservan_sangrias_y_saltos(self):
        word = ('<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="720"/></w:tabs></w:pPr><w:r><w:t>def f():</w:t><w:br/>'
                '<w:tab/><w:t>return 1</w:t></w:r></w:p><w:p><w:r><w:t>antes</w:t><w:br w:type="page"/><w:t>después</w:t></w:r></w:p>')
        self.assertEqual(ficheros.texto_de("e.docx", docx_xml(word)), "def f():\n\treturn 1\nantes\ndespués")
        libre = ('<text:h text:outline-level="1">Título</text:h><text:p>if x:<text:line-break/><text:s text:c="4"/>y<text:tab/>z'
                 '<text:s/>w</text:p>')
        self.assertEqual(ficheros.texto_de("e.odt", odt_xml(libre)), "Título\nif x:\n    y\tz w")
        muchos = ficheros.texto_de("e.odt", odt_xml('<text:p>a<text:s text:c="999999999"/>b</text:p>'))
        self.assertEqual(len(muchos), ficheros.MAX_ESPACIOS + 2)

    def test_lo_borrado_con_control_de_cambios_no_cuenta(self):
        cuerpo = '<w:p><w:r><w:t>vale 5</w:t></w:r><w:del><w:r><w:delText xml:space="preserve"> o 6</w:delText></w:r></w:del></w:p>'
        self.assertEqual(ficheros.texto_de("e.docx", docx_xml(cuerpo)), "vale 5")

    def test_texto_de_windows_en_utf16(self):
        for codificacion in ("utf-16", "utf-16-be"):
            datos = "Get-Process # año".encode(codificacion)
            datos = datos if codificacion == "utf-16" else b"\xfe\xff" + datos
            self.assertEqual(ficheros.texto_de("a.ps1", datos), "Get-Process # año", codificacion)
        self.assertIsNone(ficheros.texto_de("raro.dat", b"\xff\xfe\x00\x00\x01\x02"))
        self.assertIsNone(ficheros.texto_de("raro.dat", b"\xff\xfe\x00"))

    def test_word_con_muchos_signos_sin_cerrar_no_tarda(self):
        inicio = time.monotonic()
        ficheros.texto_de("e.docx", zip_de({"word/document.xml": b"<" * 1_000_000}))
        self.assertLess(time.monotonic() - inicio, 5)

    def test_word_con_una_entidad_imposible_esta_danado(self):
        with self.assertRaisesRegex(ficheros.FicheroIlegible, "dañado"):
            ficheros.texto_de("e.docx", docx(["&#" + "9" * 5000 + ";"]))

    def test_word_que_miente_sobre_su_tamano_no_llena_la_memoria(self):
        datos = zip_que_miente("word/document.xml", b"\0" * (60 * 1024 * 1024), 1000)
        tracemalloc.start()
        try:
            with self.assertRaises(ficheros.FicheroIlegible):
                ficheros.texto_de("e.docx", datos)
            self.assertLess(tracemalloc.get_traced_memory()[1], 5 * 1024 * 1024)
        finally:
            tracemalloc.stop()

    def test_compresiones_que_no_se_pueden_leer_a_trozos(self):
        for compresion in (zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA):
            with self.assertRaises(ficheros.FicheroIlegible):
                ficheros.texto_de("e.docx", zip_de({"word/document.xml": b"<w:p>x</w:p>"}, compresion))

    def test_sin_pdftotext_no_se_culpa_al_pdf(self):
        with mock.patch.object(ficheros.shutil, "which", lambda orden: None if orden == "pdftotext" else f"/usr/bin/{orden}"):
            with self.assertRaisesRegex(ficheros.FicheroIlegible, "falta pdftotext"):
                ficheros.texto_de("e.pdf", pdf("hola"))

    @unittest.skipUnless(shutil.which("pdftotext") and shutil.which("prlimit"), "sin pdftotext o prlimit")
    def test_un_pdf_con_demasiado_texto_se_corta(self):
        with mock.patch.object(ficheros, "MAX_SALIDA_PDF", 10):
            self.assertEqual(ficheros.texto_de("e.pdf", pdf("0123456789 y esto ya no")), "0123456789")

    @unittest.skipUnless(shutil.which("pdftotext"), "sin pdftotext")
    def test_pdf(self):
        self.assertIn("Socket AM5", ficheros.texto_de("e.pdf", pdf("Socket AM5")))

    @unittest.skipUnless(shutil.which("pdftotext"), "sin pdftotext")
    def test_pdf_danado(self):
        with self.assertRaises(ficheros.FicheroIlegible):
            ficheros.texto_de("e.pdf", b"%PDF-1.4 roto")


class Documento(unittest.TestCase):
    def test_prefiere_markdown_y_falla_si_falta(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            (carpeta / "rubrica.docx").write_bytes(docx(["de Word"]))
            (carpeta / "rubrica.md").write_text("de Markdown", encoding="utf-8")
            self.assertEqual(ficheros.documento(carpeta, "rubrica"), "de Markdown")
            with self.assertRaisesRegex(ficheros.FicheroIlegible, "falta enunciado"):
                ficheros.documento(carpeta, "enunciado")
            (carpeta / "solucion.md").symlink_to(carpeta / "rubrica.md")
            with self.assertRaises(ficheros.FicheroIlegible):
                ficheros.documento(carpeta, "solucion")


if __name__ == "__main__":
    unittest.main()
