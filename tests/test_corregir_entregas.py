import csv
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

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
        self.assertEqual(datos[0]["ficheros"], ["A07.pdf", "A07.php"])
        self.assertIn("A07.pdf", datos[0]["alertas"][0])  # se corrige con lo que se ha podido leer, y se dice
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

    def corregir(self, extra: dict[str, bytes], claves: list[str], pedir=None, **opciones):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida:
            raiz = repo_con_practica(tmp)
            for nombre, contenido in extra.items():
                (raiz / "practicas" / "primos" / "entregas" / nombre).write_bytes(contenido)
            errores = corregir_entregas.corregir_practicas({"primos": claves}, Path(salida), CONFIG, raiz=raiz,
                                                           pedir=pedir or pedir_falso(llamadas), entorno={}, **opciones)
            datos = json.loads((Path(salida) / "primos" / "resultados.json").read_text(encoding="utf-8"))
        return errores, llamadas, {r["alumno"]: r for r in datos}

    def test_lo_que_no_se_puede_leer_no_se_corrige(self):
        _, llamadas, r = self.corregir({"A20.png": b"\x89PNG"}, ["A07.php", "A20.png"])
        self.assertEqual(len(llamadas), 1)
        self.assertNotIn("nota", r["A20"])
        self.assertIn("No se ha podido leer ningún fichero", r["A20"]["error"])

    def test_la_segunda_subida_de_un_alumno_se_corrige_con_la_primera(self):
        _, llamadas, r = self.corregir({"A07.md": b"# Memoria"}, ["A07.md"])
        self.assertEqual(list(r), ["A07"])
        self.assertEqual(r["A07"]["ficheros"], ["A07.md", "A07.php"])
        self.assertIn("<?php // A07", llamadas[0][1]["content"])

    def test_un_nombre_raro_o_una_respuesta_rara_no_dejan_sin_notas_a_los_demas(self):
        def pedir(url, clave, modelo, mensajes):
            rara = {"error": None, "agentes": 5, "ficheros": 3, "comentario_alumno": "\ud83d"}
            return ia.Respuesta(json.dumps({**CORRECCION, **rara}), modelo, 1, 1)
        errores, _, r = self.corregir({os.fsdecode(b"A\xf1o.php"): b"<?php"}, ["A07.php", os.fsdecode(b"A\xf1o.php")], pedir)
        self.assertEqual(errores, [])
        self.assertEqual({a: x["nota"] for a, x in r.items()}, {"A07": 6, "A?o": 6})

    def test_pasado_el_tiempo_no_se_empiezan_mas_y_se_publica_lo_hecho(self):
        _, llamadas, r = self.corregir({}, ["A07.php"], limite=time.monotonic() - 1)
        self.assertEqual(llamadas, [])
        self.assertIn("No ha dado tiempo", r["A07"]["error"])

    def test_avisa_a_quien_se_puntua_sobre_otro_maximo(self):
        corta = {**CORRECCION, "criterios": CORRECCION["criterios"][:1], "nota": 4, "nota_maxima": 5}
        def pedir(url, clave, modelo, mensajes):
            return ia.Respuesta(json.dumps(corta if "A08" in mensajes[1]["content"] else CORRECCION), modelo, 1, 1)
        _, _, r = self.corregir({"A10.php": b"<?php"}, ["A07.php", "A08.zip", "A10.php"], pedir)
        self.assertEqual([len(r[a]["alertas"]) for a in ("A07", "A08", "A10")], [0, 1, 0])
        self.assertIn("sobre 5 y otras de la misma práctica, sobre 10", r["A08"]["alertas"][0])
        _, _, r = self.corregir({}, ["A07.php", "A08.zip"], pedir)  # con dos no se sabe cuál falla
        self.assertEqual([len(x["alertas"]) for x in r.values()], [1, 1])

    def test_ia_paralelo_mal_escrito_es_un_aviso(self):
        self.assertEqual(corregir_entregas.entregas_a_la_vez({}), 4)
        self.assertEqual(corregir_entregas.entregas_a_la_vez({"IA_PARALELO": " 2 "}), 2)
        for malo in ("cuatro", "0", "-1", "²"):
            with self.assertRaisesRegex(corregir_entregas.ErrorLote, "IA_PARALELO"):
                corregir_entregas.entregas_a_la_vez({"IA_PARALELO": malo})

    def test_las_alertas_sobreviven_al_recorte_del_comentario(self):
        r = {**CORRECCION, "alumno": "A1", "ficheros": ["x" * 90_000] * 30, "alertas": ["Ojo."], "comentario_alumno": "y" * 90_000}
        texto = corregir_entregas.comentario(r)
        self.assertEqual(len(texto), corregir_entregas.MAX_COMENTARIO)
        self.assertIn("- Ojo.", texto)
        self.assertIn("y 10 más", texto)

    def test_csv_no_deja_formulas(self):
        texto = corregir_entregas.notas_csv([{"alumno": "=HYPERLINK(1)", "alertas": ["@x"], "error": "+1"}])
        self.assertIn("'=HYPERLINK(1);—;—;'@x;'+1", texto)

    def test_resumen_largo_se_recorta(self):
        muchos = [{"alumno": f"A{i}", "nota": 5, "nota_maxima": 10, "alertas": []} for i in range(450)]
        texto = corregir_entregas.resumen("p", muchos, "")
        self.assertIn("| … y 50 más en el CSV | | |", texto)
        self.assertNotIn("| A449 |", texto)


class Programa(unittest.TestCase):
    """La orden entera, como la lanza el workflow."""

    def lanzar(self, *argumentos: str, **entorno: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as salida:
            r = subprocess.run([sys.executable, str(RAIZ / "corrector" / "corregir_entregas.py"), *argumentos, salida],
                               capture_output=True, text=True, env={"PATH": os.environ["PATH"], **entorno})
            error = Path(salida) / "error.txt"
            return r.returncode, error.read_text(encoding="utf-8") if error.is_file() else ""

    def test_los_fallos_de_configuracion_dejan_su_motivo(self):
        practica = RAIZ / "practicas" / "prueba-del-programa"
        self.addCleanup(shutil.rmtree, practica, ignore_errors=True)
        (practica / "entregas").mkdir(parents=True)
        (practica / "entregas" / "A01.php").write_text("<?php", encoding="utf-8")
        for entorno, motivo in (({}, "Falta la clave de IA"), ({"IA_CLAVE": "a b"}, "mal guardada"),
                                ({"IA_CLAVE": "k", "IA_PARALELO": "cuatro"}, "IA_PARALELO")):
            codigo, error = self.lanzar("--practica", practica.name, **entorno)
            self.assertEqual(codigo, 1, motivo)
            self.assertIn(motivo, error)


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



PUNTOS = {"corrector": (4, 2), "estricto": (2, 2), "flexible": (5, 3)}


def corrector_falso(llamadas: list):
    """Sustituye a corregir.corregir: puntúa según el agente que la entrega trae en agente.txt."""
    def falso(d, config, pedir=None, **_):
        agente = (d / "agente.txt").read_text(encoding="utf-8").strip()
        alumno = (d / "alumno.txt").read_text(encoding="utf-8").strip()
        llamadas.append((alumno, agente))
        if agente == "roto":
            raise ia.ErrorIA("El proveedor ha limitado las peticiones (HTTP 429).")
        a, b = PUNTOS[agente]
        return {"criterios": [
                    {"criterio": "Funciona", "puntos": a, "maximo": 5, "evidencia": f"{agente}-1", "justificacion": "j"},
                    {"criterio": "Estilo", "puntos": b, "maximo": 5, "evidencia": f"{agente}-2", "justificacion": "j"}],
                "nota": a + b, "nota_maxima": 10, "comentario_alumno": f"Comentario de {agente}.", "alertas": [],
                "alumno": alumno, "agente": agente, "skills": ["corregir-con-rubrica"], "modelo": "falso/modelo",
                "tokens_entrada": 100, "tokens_salida": 20}
    return falso


def repo_con_agentes(tmp: str, agentes: str) -> Path:
    raiz = Path(tmp)
    p = raiz / "practicas" / "sql"
    (p / "entregas").mkdir(parents=True)
    for base in ("enunciado", "solucion", "rubrica"):
        (p / f"{base}.md").write_text(base.upper(), encoding="utf-8")
    (p / "agente.txt").write_text(agentes, encoding="utf-8")
    (p / "entregas" / "A01.sql").write_text("-- A01", encoding="utf-8")
    (p / "entregas" / "A02.sql").write_text("-- A02", encoding="utf-8")
    return raiz


class VariosAgentes(unittest.TestCase):
    def corregir(self, agentes: str, **opciones):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida, \
                mock.patch.object(corregir_entregas.corregir, "corregir", corrector_falso(llamadas)):
            errores = corregir_entregas.corregir_practicas(
                {"sql": ["A01.sql", "A02.sql"]}, Path(salida), CONFIG, raiz=repo_con_agentes(tmp, agentes),
                paralelo=2, entorno={}, **opciones)
            d = Path(salida) / "sql"
            leer = lambda f: f.read_text(encoding="utf-8-sig") if f.is_file() else ""
            textos = {"resumen": leer(d / "resumen.md"), "csv": leer(d / "notas.csv"),
                      "comentario": leer(d / "alumnos" / "001.md")}
        return errores, llamadas, textos

    def test_cada_entrega_con_todos_los_agentes_y_un_issue_con_el_consenso(self):
        errores, llamadas, t = self.corregir("corrector, estricto, flexible")
        self.assertEqual(errores, [])
        self.assertEqual(sorted(llamadas), sorted((al, ag) for al in ("A01", "A02") for ag in PUNTOS))
        self.assertIn("Corrigen 3 agentes (corrector, estricto, flexible)", t["resumen"])
        self.assertIn("| Alumno | Nota | Agentes | Alertas |", t["resumen"])
        self.assertIn("| A01 | 6 / 10 | 4 a 8 | 1 |", t["resumen"])  # medianas 4 y 2; aviso de desacuerdo en «Funciona»
        filas = list(csv.reader(io.StringIO(t["csv"]), delimiter=";"))
        self.assertEqual(filas[0][-3:], ["nota_corrector", "nota_estricto", "nota_flexible"])
        self.assertEqual(filas[1][:3] + filas[1][-3:], ["A01", "6", "10", "6", "4", "8"])
        self.assertIn("### Nota de cada agente", t["comentario"])
        self.assertIn("| estricto | 4 / 10 |", t["comentario"])
        self.assertIn("El comentario para el alumno es el de corrector", t["comentario"])
        self.assertIn("Comentario de corrector.", t["comentario"])
        self.assertIn("Agentes: corrector, estricto, flexible.", t["comentario"])
        self.assertIn("discrepan en «Funciona»", t["comentario"])

    def test_un_agente_que_falla_no_tumba_la_entrega(self):
        _, _, t = self.corregir("corrector, roto, flexible")
        self.assertIn("| A01 | 7 / 10 | 6 a 8 |", t["resumen"])  # medianas de (4, 5) y (2, 3)
        self.assertIn("El agente roto no pudo corregir", t["comentario"])

    def test_mas_agentes_que_el_tope_es_un_error_de_la_practica(self):
        errores, llamadas, t = self.corregir("corrector, estricto, flexible", tope_agentes=2)
        self.assertEqual(llamadas, [])
        self.assertEqual(len(errores), 1)
        self.assertIn("tiene 3 agentes y el tope es 2", errores[0])
        self.assertIn("IA_AGENTES_MAX", errores[0])
        self.assertEqual(t["resumen"], "")

    def test_con_un_solo_agente_el_issue_no_cambia(self):
        errores, llamadas, t = self.corregir("estricto")
        self.assertEqual(errores, [])
        self.assertEqual(sorted(llamadas), [("A01", "estricto"), ("A02", "estricto")])
        self.assertIn("| Alumno | Nota | Alertas |", t["resumen"])
        self.assertNotIn("Corrigen", t["resumen"])
        self.assertEqual(t["csv"].splitlines()[0], "alumno;nota;nota_maxima;alertas;error")
        self.assertNotIn("Nota de cada agente", t["comentario"])


    def test_una_entrega_con_error_no_se_envia_y_la_tabla_cuadra(self):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida, \
                mock.patch.object(corregir_entregas.corregir, "corregir", corrector_falso(llamadas)):
            raiz = repo_con_agentes(tmp, "corrector, estricto, flexible")
            (raiz / "practicas" / "sql" / "entregas" / "A03.zip").write_bytes(b"no es un zip")
            corregir_entregas.corregir_practicas({"sql": ["A01.sql", "A03.zip"]}, Path(salida), CONFIG, raiz=raiz,
                                                 paralelo=2, entorno={})
            resumen = (Path(salida) / "sql" / "resumen.md").read_text(encoding="utf-8")
        self.assertEqual({al for al, _ in llamadas}, {"A01"})
        fila = next(l for l in resumen.splitlines() if l.startswith("| A03 |"))
        self.assertEqual(fila.count("|"), 5)  # cuatro columnas, como la cabecera
        self.assertIn("Error:", fila)

    def test_un_tope_mal_escrito_no_afecta_a_una_practica_de_un_agente(self):
        errores, llamadas, _ = self.corregir_con_entorno("estricto", {"IA_AGENTES_MAX": "²"})
        self.assertEqual(errores, [])
        self.assertEqual(len(llamadas), 2)
        errores, llamadas, _ = self.corregir_con_entorno("corrector, estricto", {"IA_AGENTES_MAX": "²"})
        self.assertEqual(llamadas, [])
        self.assertIn("IA_AGENTES_MAX", errores[0])

    def corregir_con_entorno(self, agentes: str, entorno: dict):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as salida, \
                mock.patch.object(corregir_entregas.corregir, "corregir", corrector_falso(llamadas)):
            errores = corregir_entregas.corregir_practicas(
                {"sql": ["A01.sql", "A02.sql"]}, Path(salida), CONFIG, raiz=repo_con_agentes(tmp, agentes),
                paralelo=2, entorno=entorno)
        return errores, llamadas, None


if __name__ == "__main__":
    unittest.main()
