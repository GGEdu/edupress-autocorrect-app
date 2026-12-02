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
            "practicas/p2/entregas/lote.zip",
            "practicas/p1/entregas/.gitkeep",
            "practicas/p1/enunciado.md",
            "skills/x/SKILL.md",
        ])
        self.assertEqual(claves, {"p1": ["A07.php", "A08"], "p2": ["lote.zip"]})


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

    def test_zip_con_carpeta_raiz_ficheros_carpetas_y_zip_por_alumno(self):
        lote = zip_de({
            "DAW1/A01.php": b"uno",
            "DAW1/A02/index.php": b"dos",
            "DAW1/A03.zip": zip_de({"main.php": b"tres"}),
            "DAW1/__MACOSX/._A01.php": b"basura",
        })
        with tempfile.TemporaryDirectory() as tmp:
            resultado = entregas.expandir(carpeta(tmp, {"lote.zip": lote}), "lote.zip")
        self.assertEqual([e.alumno for e in resultado], ["A01", "A02", "A03"])
        self.assertIn("tres", resultado[2].texto)
        self.assertEqual(resultado[2].ficheros, ("A03.zip/main.php",))

    def test_zip_ignora_rutas_peligrosas(self):
        lote = zip_de({"../../fuera.php": b"malo", "/abs.php": b"malo", "A01.php": b"bueno"})
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, {"A01.zip": lote}), "A01.zip")
        self.assertEqual((e.alumno, e.ficheros), ("A01", ("A01.php",)))

    def test_zip_de_un_alumno_con_su_carpeta_es_un_alumno(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"lote.zip": zip_de({"A07/main.php": b"m", "A07/util.php": b"u"}),
                                 "A08.zip": zip_de({"main.php": b"m", "util.php": b"u"})})
            [a07] = entregas.expandir(raiz, "lote.zip")
            [a08] = entregas.expandir(raiz, "A08.zip")
        self.assertEqual((a07.alumno, a07.ficheros), ("A07", ("main.php", "util.php")))
        self.assertEqual((a08.alumno, a08.ficheros), ("A08", ("main.php", "util.php")))

    def test_zip_roto_da_error_solo_a_su_alumno(self):
        lote = zip_de({"A01.zip": b"roto", "A02/main.php": b"ok"})
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"lote.zip": lote, "A09.zip": b"no es zip"})
            a01, a02 = entregas.expandir(raiz, "lote.zip")
            [a09] = entregas.expandir(raiz, "A09.zip")
        self.assertIn("no es un ZIP válido", a01.error)
        self.assertEqual((a02.alumno, a02.error), ("A02", ""))
        self.assertIn("no es un ZIP válido", a09.error)

    def test_el_tope_es_comun_a_los_zip_anidados(self):
        interior = zip_de({"x.php": b"x" * 60})
        lote = zip_de({"A01.zip": interior, "A02.zip": interior})
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"lote.zip": lote})
            entregas.expandir(raiz, "lote.zip", entregas.Presupuesto(bytes_max=10_000))
            with self.assertRaises(entregas.PresupuestoAgotado):
                entregas.expandir(raiz, "lote.zip", entregas.Presupuesto(bytes_max=len(lote) + 300))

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
