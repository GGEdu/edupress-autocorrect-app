import tempfile
import unittest
from pathlib import Path

from apoyo import RAIZ  # noqa: F401  (añade corrector/ al path)
from documentos import docx, zip_de

import entregas


def carpeta(tmp: str, contenido: dict[str, bytes]) -> Path:
    raiz = Path(tmp) / "entregas"
    for ruta, datos in contenido.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_bytes(datos)
    return raiz


class Claves(unittest.TestCase):
    def test_agrupa_por_practica_y_elemento_de_primer_nivel(self):
        claves = entregas.claves_cambiadas([
            "practicas/p1/entregas/A07.php",
            "practicas/p1/entregas/A08/index.php",
            "practicas/p1/entregas/A08/estilo.css",
            "practicas/p2/entregas/A09.zip",
            "practicas/p1/entregas/.gitkeep",
            "practicas/p1/enunciado.md",
            "skills/x/SKILL.md",
        ])
        self.assertEqual(claves, {"p1": ["A07.php", "A08"], "p2": ["A09.zip"]})


class Expandir(unittest.TestCase):
    def test_fichero_suelto_es_un_alumno(self):
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, {"A07.php": b"<?php echo 1;"}), "A07.php")
        self.assertEqual((e.alumno, e.ficheros), ("A07", ("A07.php",)))
        self.assertIn("### Fichero: A07.php\n\n<?php echo 1;", e.texto)

    def test_carpeta_es_un_alumno_con_todos_sus_ficheros(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A08/index.php": b"x", "A08/memoria.docx": docx(["Memoria"]), "A08/foto.png": b"\x89PNG"})
            [e] = entregas.expandir(raiz, "A08")
        self.assertEqual(e.ficheros, ("foto.png", "index.php", "memoria.docx"))
        self.assertIn("Memoria", e.texto)
        self.assertIn("[Fichero binario", e.texto)

    def test_zip_es_un_alumno_aunque_su_proyecto_tenga_varias_carpetas(self):
        casos = {
            "A09.zip": ({"A09/src/index.php": b"<?php", "A09/docs/memoria.md": b"# Memoria"},
                        ("docs/memoria.md", "src/index.php")),
            "A10.zip": ({"index.php": b"i", "css/estilo.css": b"c", "js/app.js": b"j"},
                        ("css/estilo.css", "index.php", "js/app.js")),
            "A11.zip": ({"laravel/app/Models/User.php": b"u", "laravel/routes/web.php": b"w", "laravel/artisan": b"a"},
                        ("app/Models/User.php", "artisan", "routes/web.php")),
        }
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {nombre: zip_de(contenido) for nombre, (contenido, _) in casos.items()})
            for nombre, (_, esperados) in casos.items():
                with self.subTest(nombre):
                    [e] = entregas.expandir(raiz, nombre)
                    self.assertEqual((e.alumno, e.ficheros, e.error), (nombre.removesuffix(".zip"), esperados, ""))

    def test_zip_con_carpetas_y_zip_de_otros_no_se_reparte(self):
        contenido = zip_de({
            "DAW1/A01.php": b"uno",
            "DAW1/A02/index.php": b"dos",
            "DAW1/A03.zip": zip_de({"main.php": b"tres"}),
            "DAW1/__MACOSX/._A01.php": b"basura",
        })
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, {"A04.zip": contenido}), "A04.zip")
        self.assertEqual((e.alumno, e.ficheros), ("A04", ("A01.php", "A02/index.php", "A03.zip")))
        self.assertIn("### Fichero: A03.zip\n\n[Fichero binario", e.texto)  # el ZIP de dentro no se abre

    def test_zip_ignora_rutas_peligrosas(self):
        contenido = zip_de({"../../fuera.php": b"malo", "/abs.php": b"malo", "A01.php": b"bueno"})
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, {"A01.zip": contenido}), "A01.zip")
        self.assertEqual((e.alumno, e.ficheros), ("A01", ("A01.php",)))

    def test_el_alumno_se_llama_como_el_zip_y_no_como_su_carpeta(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A12.zip": zip_de({"garcia_p3/main.php": b"m", "garcia_p3/util.php": b"u"}),
                                 "A13.zip": zip_de({"main.php": b"m", "util.php": b"u"})})
            [a12] = entregas.expandir(raiz, "A12.zip")
            [a13] = entregas.expandir(raiz, "A13.zip")
        self.assertEqual((a12.alumno, a12.ficheros), ("A12", ("main.php", "util.php")))
        self.assertNotIn("garcia", a12.texto)
        self.assertEqual((a13.alumno, a13.ficheros), ("A13", ("main.php", "util.php")))

    def test_zip_roto_da_error_solo_a_su_alumno(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A09.zip": b"no es zip", "A10.zip": zip_de({"main.php": b"ok"})})
            [a09] = entregas.expandir(raiz, "A09.zip")
            [a10] = entregas.expandir(raiz, "A10.zip")
        self.assertEqual(a09.alumno, "A09")
        self.assertIn("no es un ZIP válido", a09.error)
        self.assertEqual((a10.alumno, a10.ficheros, a10.error), ("A10", ("main.php",), ""))

    def test_el_tope_es_comun_a_toda_la_subida(self):
        zip_alumno = zip_de({"x.php": b"x" * 60})
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A01.zip": zip_alumno, "A02.zip": zip_alumno})
            holgado = entregas.Presupuesto(bytes_max=10_000)
            for clave in ("A01.zip", "A02.zip"):
                entregas.expandir(raiz, clave, holgado)
            justo = entregas.Presupuesto(bytes_max=2 * len(zip_alumno) + 60)  # cabe A01 entero, pero no A02
            entregas.expandir(raiz, "A01.zip", justo)
            with self.assertRaises(entregas.PresupuestoAgotado):
                entregas.expandir(raiz, "A02.zip", justo)

    def test_enlaces_simbolicos_se_ignoran(self):
        with tempfile.TemporaryDirectory() as tmp:
            secreto = Path(tmp) / "secreto.txt"
            secreto.write_text("IA_CLAVE=nvapi-xxx", encoding="utf-8")
            raiz = carpeta(tmp, {"A07/main.php": b"ok"})
            (raiz / "A07" / "fuga.txt").symlink_to(secreto)
            (raiz / "A08.php").symlink_to(secreto)
            [a07] = entregas.expandir(raiz, "A07")
            self.assertEqual(entregas.expandir(raiz, "A08.php"), [])
            self.assertEqual(entregas.todas_las_claves(raiz), ["A07"])
        self.assertEqual(a07.ficheros, ("main.php",))
        self.assertNotIn("nvapi", a07.texto)

    def test_unir_entregas_del_mismo_alumno(self):
        unidas = entregas.unir([entregas.Entrega("A07", "uno", ("a.php",)), entregas.Entrega("A08", "x", ("b",)),
                                entregas.Entrega("A07", "dos", ("a.pdf",))])
        self.assertEqual([(e.alumno, e.ficheros) for e in unidas], [("A07", ("a.php", "a.pdf")), ("A08", ("b",))])
        self.assertEqual(unidas[0].texto, "uno\n\ndos")

    def test_entrega_larga_se_recorta(self):
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, {"A.txt": b"x" * (entregas.MAX_TEXTO + 10)}), "A.txt")
        self.assertTrue(e.texto.endswith("[… entrega recortada: es demasiado larga]"))

    def test_elemento_borrado_no_da_entregas(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(entregas.expandir(carpeta(tmp, {}), "A07.php"), [])


if __name__ == "__main__":
    unittest.main()
