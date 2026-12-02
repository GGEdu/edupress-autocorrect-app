import csv
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from apoyo import CORRECCION, RAIZ
from documentos import zip_de

import corregir_entregas
import ia

CONFIG = {"url": "http://falso/v1", "clave": "k", "modelo": "falso/modelo"}


def repo_con_practica(tmp: str, *, con_rubrica: bool = True) -> Path:
    raiz = Path(tmp)
    p = raiz / "practicas" / "primos"
    (p / "entregas").mkdir(parents=True)
    ejemplo = RAIZ / "ejemplos" / "primo"
    for base in ("enunciado", "solucion") + (("rubrica",) if con_rubrica else ()):
        (p / f"{base}.md").write_text((ejemplo / f"{base}.md").read_text(encoding="utf-8"), encoding="utf-8")
    (p / "skills.txt").write_text("revisar-php", encoding="utf-8")
    (p / "entregas" / "A07.php").write_text("<?php // A07", encoding="utf-8")
    (p / "entregas" / "A08.zip").write_bytes(zip_de({"A08/main.php": b"<?php // A08"}))
    (p / "entregas" / "A09.zip").write_bytes(zip_de({"src/main.php": b"<?php // A09", "docs/leeme.md": b"# A09"}))
    return raiz


def pedir_falso(llamadas: list):
    def pedir(url, clave, modelo, mensajes):
        llamadas.append(mensajes)
        if "A09" in mensajes[1]["content"]:
            raise ia.ErrorIA("El proveedor ha limitado las peticiones (HTTP 429).")
        return ia.Respuesta(json.dumps(CORRECCION), modelo, 100, 20)
    return pedir


class Lote(unittest.TestCase):
    def test_corrige_cada_alumno_y_prepara_issue_csv_y_comentarios(self):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida:
            raiz = repo_con_practica(tmp)
            errores = corregir_entregas.corregir_practicas(
                {"primos": ["A07.php", "A08.zip", "A09.zip"]}, Path(salida), CONFIG, raiz=raiz,
                pedir=pedir_falso(llamadas), paralelo=2, registro="https://registro", entorno={})
            d = Path(salida) / "primos"
            titulo = (d / "titulo.txt").read_text(encoding="utf-8")
            resumen = (d / "resumen.md").read_text(encoding="utf-8")
            crudo = (d / "notas.csv").read_bytes()
            filas = list(csv.reader(io.StringIO(crudo.decode("utf-8-sig")), delimiter=";"))
            comentarios = sorted((d / "alumnos").glob("*.md"))
            primero = comentarios[0].read_text(encoding="utf-8")
        self.assertEqual(errores, [])
        self.assertEqual(len(llamadas), 3)
        self.assertIn("## Skill «revisar-php»", llamadas[0][0]["content"])
        self.assertEqual(titulo, "Corrección: primos (3 entrega(s))\n")
        self.assertIn("| A07 | 6 / 10 |", resumen)
        self.assertIn("| A09 | — | Error: El proveedor ha limitado", resumen)
        self.assertIn("[registro](https://registro)", resumen)
        self.assertTrue(crudo.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(filas[0], ["alumno", "nota", "nota_maxima", "alertas", "error"])
        self.assertEqual([f[:3] for f in filas[1:]], [["A07", "6", "10"], ["A08", "6", "10"], ["A09", "—", "—"]])
        self.assertEqual(len(comentarios), 3)
        self.assertIn("## Corrección de A07: 6 / 10", primero)
        self.assertIn("Ficheros: ` A07.php `", primero)

    def test_practica_incompleta_es_un_error_y_no_corrige(self):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida:
            raiz = repo_con_practica(tmp, con_rubrica=False)
            errores = corregir_entregas.corregir_practicas(
                {"primos": ["A07.php"]}, Path(salida), CONFIG, raiz=raiz, pedir=pedir_falso(llamadas), entorno={})
        self.assertIn("falta rubrica", errores[0])
        self.assertEqual(llamadas, [])

    def test_no_publica_textos_con_la_clave(self):
        def pedir(url, clave, modelo, mensajes):
            return ia.Respuesta(json.dumps({**CORRECCION, "comentario_alumno": "clave nvapi-123456789"}), modelo, 1, 1)
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida:
            raiz = repo_con_practica(tmp)
            corregir_entregas.corregir_practicas({"primos": ["A07.php"]}, Path(salida), CONFIG, raiz=raiz,
                                                 pedir=pedir, entorno={"IA_CLAVE": "nvapi-123456789"})
            texto = (Path(salida) / "primos" / "alumnos" / "001.md").read_text(encoding="utf-8")
        self.assertNotIn("nvapi-123456789", texto)


class Robustez(unittest.TestCase):
    def test_zip_roto_y_duplicados_no_tumban_a_los_demas(self):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida:
            raiz = repo_con_practica(tmp)
            entregas_dir = raiz / "practicas" / "primos" / "entregas"
            (entregas_dir / "A07.pdf").write_bytes(b"%PDF roto")
            (entregas_dir / "A20.zip").write_bytes(b"no es zip")
            errores = corregir_entregas.corregir_practicas(
                {"primos": ["A07.php", "A07.pdf", "A20.zip"]}, Path(salida), CONFIG, raiz=raiz,
                pedir=pedir_falso(llamadas), entorno={})
            datos = json.loads((Path(salida) / "primos" / "resultados.json").read_text(encoding="utf-8"))
        self.assertEqual(errores, [])
        self.assertEqual([r["alumno"] for r in datos], ["A07", "A20"])
        self.assertEqual(datos[0]["ficheros"], ["A07.php", "A07.pdf"])
        self.assertIn("no es un ZIP válido", datos[1]["error"])
        self.assertEqual(len(llamadas), 1)

    def test_un_fallo_inesperado_queda_en_su_alumno(self):
        def pedir(url, clave, modelo, mensajes):
            raise KeyError("raro")
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida:
            raiz = repo_con_practica(tmp)
            corregir_entregas.corregir_practicas({"primos": ["A07.php"]}, Path(salida), CONFIG, raiz=raiz,
                                                 pedir=pedir, entorno={})
            [r] = json.loads((Path(salida) / "primos" / "resultados.json").read_text(encoding="utf-8"))
        self.assertIn("Error inesperado (KeyError)", r["error"])

    def test_csv_no_deja_formulas(self):
        texto = corregir_entregas.notas_csv([{"alumno": "=HYPERLINK(1)", "alertas": ["@x"], "error": "+1"}])
        self.assertIn("'=HYPERLINK(1);—;—;'@x;'+1", texto)

    def test_resumen_largo_se_recorta(self):
        muchos = [{"alumno": f"A{i}", "nota": 5, "nota_maxima": 10, "alertas": []} for i in range(450)]
        texto = corregir_entregas.resumen("p", muchos, "")
        self.assertIn("| … y 50 más en el CSV | | |", texto)
        self.assertNotIn("| A449 |", texto)


class RutasCambiadas(unittest.TestCase):
    def git(self, raiz: Path, *orden: str) -> str:
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *orden], cwd=raiz,
                              capture_output=True, text=True, check=True).stdout.strip()

    def test_solo_lo_anadido_o_modificado_en_el_push(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = repo_con_practica(tmp)
            self.git(raiz, "init", "-q")
            self.git(raiz, "add", "-A")
            self.git(raiz, "commit", "-qm", "base")
            antes = self.git(raiz, "rev-parse", "HEAD")
            nuevo = raiz / "practicas" / "primos" / "entregas" / "A10 García.php"
            nuevo.write_text("<?php", encoding="utf-8")
            (raiz / "practicas" / "primos" / "entregas" / "A07.php").unlink()
            self.git(raiz, "add", "-A")
            self.git(raiz, "commit", "-qm", "subida")
            despues = self.git(raiz, "rev-parse", "HEAD")
            self.assertEqual(corregir_entregas.rutas_cambiadas(antes, despues, raiz),
                             ["practicas/primos/entregas/A10 García.php"])
            todas = corregir_entregas.rutas_cambiadas("0" * 40, despues, raiz)
            self.assertIn("practicas/primos/entregas/A09.zip", todas)
            perdido = corregir_entregas.rutas_cambiadas("1234567", despues, raiz)  # force-push
            self.assertEqual(perdido, ["practicas/primos/entregas/A10 García.php"])

    def test_sha_no_valido(self):
        with self.assertRaises(corregir_entregas.ErrorLote):
            corregir_entregas.rutas_cambiadas("abc1234", "--output=/tmp/x")


if __name__ == "__main__":
    unittest.main()
