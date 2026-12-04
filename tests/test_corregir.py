import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from apoyo import CORRECCION, RAIZ, ServidorFalso, respuesta_chat

import corregir
import ia

CONFIG = {"url": "http://falso/v1", "clave": "k", "modelo": "m"}


def trabajo(tmp: str, **extra) -> Path:
    d = Path(tmp) / "trabajo"
    shutil.copytree(RAIZ / "ejemplos" / "primo", d)
    for fichero, texto in extra.items():
        (d / fichero.replace("_", ".")).write_text(texto, encoding="utf-8")
    return d


def pedir_falso(textos, llamadas):
    def pedir(url, clave, modelo, mensajes):
        llamadas.append(mensajes)
        return ia.Respuesta(textos.pop(0), modelo, 100, 20)
    return pedir


class Corregir(unittest.TestCase):
    def test_compone_prompt_con_agente_y_skills_y_devuelve_resultado(self):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp:
            r = corregir.corregir(trabajo(tmp), CONFIG, pedir=pedir_falso([json.dumps(CORRECCION)], llamadas))
        sistema, usuario = llamadas[0][0]["content"], llamadas[0][1]["content"]
        self.assertIn("## Skill «corregir-con-rubrica»", sistema)
        self.assertIn("## Skill «revisar-php»", sistema)
        self.assertIn("esPrimo", usuario)
        self.assertEqual((r["nota"], r["alumno"], r["agente"]), (6, "A99", "corrector"))
        self.assertEqual(r["skills"], ["corregir-con-rubrica", "revisar-php"])

    def test_si_la_respuesta_no_vale_reintenta_una_vez_explicando_el_fallo(self):
        llamadas = []
        with tempfile.TemporaryDirectory() as tmp:
            r = corregir.corregir(trabajo(tmp), CONFIG, pedir=pedir_falso(["No sé.", json.dumps(CORRECCION)], llamadas))
        self.assertEqual(len(llamadas), 2)
        self.assertIn("Tu respuesta no sirve", llamadas[1][-1]["content"])
        self.assertEqual(r["nota"], 6)

    def test_dos_respuestas_malas_es_un_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(corregir.ErrorCorreccion):
                corregir.corregir(trabajo(tmp), CONFIG, pedir=pedir_falso(["no", "tampoco"], []))

    def test_una_respuesta_cortada_dice_que_se_corto(self):
        def pedir(url, clave, modelo, mensajes):
            return ia.Respuesta('{"nota": 6, "criterios": [', modelo, 100, 4096, cortada=True)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(corregir.ErrorCorreccion, "cortado a medias.*IA_MODELO"):
                corregir.corregir(trabajo(tmp), CONFIG, pedir=pedir)

    def test_skill_desconocida(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(corregir.catalogo.PiezaDesconocida, "Disponibles"):
                corregir.corregir(trabajo(tmp, skills_txt="redes"), CONFIG, pedir=pedir_falso([], []))

    def test_configuracion_sin_clave_y_por_defecto(self):
        with self.assertRaisesRegex(corregir.ErrorCorreccion, "IA_CLAVE"):
            corregir.configuracion({"IA_CLAVE": " "})
        entorno = {"GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "profe/repo"}
        with self.assertRaisesRegex(corregir.ErrorCorreccion, "https://github.com/profe/repo/settings/secrets/actions/new"):
            corregir.configuracion(entorno)
        c = corregir.configuracion({"IA_CLAVE": "k", "IA_URL": "", "IA_MODELO": ""})
        self.assertEqual((c["url"], c["modelo"]), (corregir.URL_POR_DEFECTO, corregir.MODELO_POR_DEFECTO))


class DeExtremoAExtremo(unittest.TestCase):
    def ejecutar(self, d: Path, url: str, clave: str = "clave-prueba"):
        entorno = {**os.environ, "IA_CLAVE": clave, "IA_URL": url, "IA_MODELO": "falso/modelo"}
        return subprocess.run([sys.executable, str(RAIZ / "corrector/corregir.py"), str(d)],
                              capture_output=True, text=True, env=entorno)

    def test_con_servidor_falso(self):
        with tempfile.TemporaryDirectory() as tmp, ServidorFalso([(200, respuesta_chat(json.dumps(CORRECCION)), None)]) as s:
            d = trabajo(tmp)
            r = self.ejecutar(d, s.url)
            self.assertEqual(r.returncode, 0, r.stderr)
            datos = json.loads((d / "resultado.json").read_text(encoding="utf-8"))
            informe = subprocess.run([sys.executable, str(RAIZ / "corrector/informe.py"), str(d / "resultado.json")],
                                     capture_output=True, text=True)
        self.assertEqual((datos["nota"], datos["tokens_entrada"]), (6, 1200))
        self.assertIn("## Corrección de A99: 6 / 10", informe.stdout)

    def test_fallo_del_proveedor_deja_error_txt(self):
        with tempfile.TemporaryDirectory() as tmp, ServidorFalso([(401, {"error": "bad"}, None)]) as s:
            d = trabajo(tmp)
            r = self.ejecutar(d, s.url)
            self.assertEqual(r.returncode, 1)
            self.assertIn("IA_CLAVE", (d / "error.txt").read_text(encoding="utf-8"))

    def test_clave_rechazada_en_actions_enlaza_a_los_secretos(self):
        with tempfile.TemporaryDirectory() as tmp, ServidorFalso([(403, {"error": "bad"}, None)]) as s:
            d = trabajo(tmp)
            entorno = {**os.environ, "IA_CLAVE": "k", "IA_URL": s.url, "GITHUB_SERVER_URL": "https://github.com",
                       "GITHUB_REPOSITORY": "profe/repo"}
            subprocess.run([sys.executable, str(RAIZ / "corrector/corregir.py"), str(d)], capture_output=True, env=entorno)
            self.assertIn("https://github.com/profe/repo/settings/secrets/actions.", (d / "error.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
