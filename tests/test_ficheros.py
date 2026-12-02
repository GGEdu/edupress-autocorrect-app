import shutil
import tempfile
import unittest
from pathlib import Path

from apoyo import RAIZ  # noqa: F401  (añade corrector/ al path)
from documentos import docx, odt, pdf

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
