import os
import tempfile
import tracemalloc
import unittest
from pathlib import Path
from unittest import mock

from apoyo import RAIZ  # noqa: F401  (añade corrector/ al path)
from documentos import docx, zip_de, zip_que_miente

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
        self.assertIn("A03.zip", e.avisos[0])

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

    def test_quien_pasa_del_tope_se_queda_sin_corregir_solo_el(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A01.zip": zip_de({"x.php": b"x" * 600}), "A02/a.php": b"a", "A02/b.php": b"b"})
            [grande] = entregas.expandir(raiz, "A01.zip", entregas.Presupuesto(bytes_max=1000))
            [muchos] = entregas.expandir(raiz, "A02", entregas.Presupuesto(ficheros_max=1))
        self.assertEqual((grande.alumno, grande.codigo, grande.texto), ("A01", "too_large", ""))
        self.assertIn("ocupa más de", grande.error)
        self.assertEqual((muchos.alumno, muchos.codigo), ("A02", "too_large"))
        self.assertIn("tiene más de", muchos.error)

    def test_un_zip_que_miente_sobre_su_tamano_no_llena_la_memoria(self):
        datos = zip_que_miente("x.txt", b"\0" * (60 * 1024 * 1024), 1000)
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A01.zip": datos})
            tracemalloc.start()
            try:
                [e] = entregas.expandir(raiz, "A01.zip")
                self.assertLess(tracemalloc.get_traced_memory()[1], 5 * 1024 * 1024)
            finally:
                tracemalloc.stop()
        self.assertEqual(e.codigo, "invalid_zip")

    def test_un_nombre_que_no_es_utf8_se_puede_escribir(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A01/ok.php": b"x"})
            (raiz / "A01" / os.fsdecode(b"a\xf1o.php")).write_bytes(b"y")
            [e] = entregas.expandir(raiz, "A01")
        self.assertEqual(e.ficheros, ("a?o.php", "ok.php"))
        e.texto.encode("utf-8")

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

    def test_unir_conserva_los_errores_y_los_avisos_de_cada_parte(self):
        [e] = entregas.unir([entregas.Entrega("A07", "uno", ("a.php",), avisos=("Aviso.",)),
                             entregas.Entrega("A07", "", ("a.pdf",), error="No se ha podido leer a.pdf.", codigo="unreadable")])
        self.assertEqual((e.texto, e.error, e.avisos), ("uno", "", ("Aviso.", "No se ha podido leer a.pdf.")))
        [e] = entregas.unir([entregas.Entrega("A07", "", ("a.png",), error="Uno.", codigo="unreadable"),
                             entregas.Entrega("A07", "", (), error="Dos.", codigo="empty")])
        self.assertEqual((e.error, e.codigo, e.ficheros), ("Uno. Dos.", "unreadable", ("a.png",)))

    def test_unir_avisa_si_junto_es_demasiado_largo(self):
        [e] = entregas.unir([entregas.Entrega("A07", "x" * 40_000, ("a",)), entregas.Entrega("A07", "y" * 40_000, ("b",))])
        self.assertTrue(e.texto.endswith("[… entrega recortada: es demasiado larga]"))
        self.assertIn("demasiado largo", e.avisos[0])

    def test_entrega_larga_se_recorta(self):
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, {"A.txt": b"x" * (entregas.MAX_TEXTO + 10)}), "A.txt")
        self.assertTrue(e.texto.endswith("[… entrega recortada: es demasiado larga]"))
        self.assertIn("60.000 caracteres. Se han quedado fuera, enteros o en parte: A.txt.", e.avisos[0])

    def test_lo_que_queda_fuera_del_recorte_se_nombra(self):
        contenido = {"A01/a.txt": b"a" * 100, "A01/b.log": b"b" * 70_000, "A01/c.php": b"<?php // c", "A01/d.php": b"<?php // d"}
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, contenido), "A01")
        self.assertNotIn("<?php", e.texto)
        self.assertIn("en parte: b.log, c.php, d.php.", e.avisos[0])

    def test_dependencias_y_ficheros_generados_no_gastan_el_espacio(self):
        proyecto = {"app/User.php": b"<?php // modelo", "composer.lock": b"x" * 70_000, "routes/web.php": b"<?php // rutas",
                    "vendor/laravel/a.php": b"x" * 70_000, ".git/config": b"x", "web/node_modules/b.js": b"x"}
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, {"A01.zip": zip_de({f"p\\{r}".replace("/", "\\"): d for r, d in proyecto.items()}),
                                 **{f"A02/{r}": d for r, d in proyecto.items()},
                                 "A03.zip": zip_de({"vendor/a.php": b"x"})})
            for clave in ("A01.zip", "A02"):
                [e] = entregas.expandir(raiz, clave, entregas.Presupuesto(ficheros_max=5))
                self.assertEqual((e.ficheros, e.error, e.avisos), (("app/User.php", "routes/web.php"), "", ()), clave)
                self.assertIn("rutas", e.texto)
                self.assertTrue(e.texto.startswith("[No se incluyen dependencias ni ficheros generados: "
                                                   ".git/, composer.lock, node_modules/, vendor/]"))
            [solo] = entregas.expandir(raiz, "A03.zip")
        self.assertEqual(solo.codigo, "empty")
        self.assertIn("vendor/", solo.error)

    def test_si_no_se_lee_nada_hay_error_y_no_texto(self):
        casos = {"A01.png": b"\x89PNG", "A02.docx": b"roto", "A03.php": b"  \n", "A04.zip": zip_de({"a.png": b"x", "b.docx": b"roto"})}
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, casos)
            leidas = {clave: entregas.expandir(raiz, clave)[0] for clave in casos}
        self.assertEqual({c: (e.texto, e.codigo) for c, e in leidas.items()},
                         {"A01.png": ("", "unreadable"), "A02.docx": ("", "unreadable"), "A03.php": ("", "empty"),
                          "A04.zip": ("", "unreadable")})
        self.assertIn("A01.png (no es texto)", leidas["A01.png"].error)
        self.assertIn("el documento está dañado", leidas["A02.docx"].error)

    def test_lo_que_no_se_lee_de_una_entrega_va_en_los_avisos(self):
        contenido = {"A01/index.php": b"<?php", "A01/memoria.docx": b"roto", **{f"A01/img/{i}.png": b"x" for i in range(7)}}
        with tempfile.TemporaryDirectory() as tmp:
            [e] = entregas.expandir(carpeta(tmp, contenido), "A01")
        self.assertEqual(e.error, "")
        self.assertEqual(len(e.avisos), 2)
        self.assertIn("memoria.docx (el documento está dañado o protegido)", e.avisos[0])
        self.assertIn("img/4.png y 2 más", e.avisos[1])

    def test_un_fallo_raro_al_leer_un_fichero_no_tumba_la_entrega(self):
        def texto_de(nombre, datos):
            if nombre == "a.php":
                raise MemoryError
            return datos.decode()
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(entregas.ficheros, "texto_de", texto_de):
            [e] = entregas.expandir(carpeta(tmp, {"A01/a.php": b"a", "A01/b.php": b"hola"}), "A01")
        self.assertIn("hola", e.texto)
        self.assertIn("a.php (fallo inesperado, MemoryError)", e.avisos[0])

    def test_topes_de_documentos_y_de_tiempo(self):
        documentos = {f"A01/{i:02d}.docx": docx([f"texto {i}"]) for i in range(entregas.MAX_DOCUMENTOS + 1)}
        with tempfile.TemporaryDirectory() as tmp:
            raiz = carpeta(tmp, documentos)
            [e] = entregas.expandir(raiz, "A01")
            self.assertIn("20.docx (la entrega trae más de 20 documentos)", e.avisos[0])
            with mock.patch.object(entregas, "MAX_SEGUNDOS", -1):
                [e] = entregas.expandir(raiz, "A01")
        self.assertEqual(e.codigo, "unreadable")
        self.assertIn("tarda demasiado", e.error)

    def test_elemento_borrado_no_da_entregas(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(entregas.expandir(carpeta(tmp, {}), "A07.php"), [])


if __name__ == "__main__":
    unittest.main()
