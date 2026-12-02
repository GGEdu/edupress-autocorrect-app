import unittest

from apoyo import RAIZ

import informe

RESULTADO = {
    "alumno": "A07", "nota": 7.5, "nota_maxima": 10,
    "criterios": [{"criterio": "Funciona | casos", "puntos": 4.5, "maximo": 5,
                   "evidencia": "return true;\nsiempre", "justificacion": "Falla con n = 1."}],
    "comentario_alumno": "Buen trabajo.", "alertas": [],
    "agente": "corrector", "skills": ["corregir-con-rubrica", "revisar-php"],
    "modelo": "falso/modelo", "tokens_entrada": 1200, "tokens_salida": 300,
}


class Informe(unittest.TestCase):
    def test_cabecera_con_nota_en_formato_espanol(self):
        self.assertIn("## Corrección de A07: 7,5 / 10", informe.informe(RESULTADO))

    def test_tabla_escapa_barras_y_pone_la_evidencia_en_codigo(self):
        self.assertIn("| Funciona \\| casos | 4,5 / 5 | ` return true; siempre ` |", informe.informe(RESULTADO))

    def test_evidencia_con_comillas_invertidas_usa_valla_mas_larga(self):
        self.assertEqual(informe.codigo("a `b` c"), "`` a `b` c ``")

    def test_neutraliza_menciones_imagenes_y_html(self):
        texto = informe.informe({**RESULTADO, "comentario_alumno": "@profe ![x](http://e/?k) <img src=x>"})
        for peligro in ("@profe", "![", "<img"):
            self.assertNotIn(peligro, texto)

    def test_alertas_solo_si_hay(self):
        self.assertNotIn("Alertas", informe.informe(RESULTADO))
        self.assertIn("### Alertas para el docente\n\n- Entrega incompleta",
                      informe.informe({**RESULTADO, "alertas": ["Entrega incompleta"]}))

    def test_pie_con_agente_skills_modelo_y_tokens(self):
        self.assertIn("Agente: corrector. Skills: corregir-con-rubrica, revisar-php. Modelo: falso/modelo. "
                      "Tokens: 1200 de entrada y 300 de salida.", informe.informe(RESULTADO))

    def test_aviso_de_fallo_neutraliza_el_error(self):
        texto = informe.aviso_de_fallo("Ha fallado.", "puntos: @alguien <img src=x> [x](http://e)", "https://registro")
        for peligro in ("@alguien", "<img", "](http"):
            self.assertNotIn(peligro, texto)
        self.assertTrue(texto.startswith("Ha fallado.\n\n> puntos:"))
        self.assertIn("Registro: https://registro", texto)

    def test_cli_de_fallo_no_publica_si_lleva_la_clave(self):
        import os
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            error = Path(tmp) / "error.txt"
            error.write_text("respuesta con nvapi-123456789", encoding="utf-8")
            r = subprocess.run([sys.executable, str(RAIZ / "corrector/informe.py"), "--fallo", "Falló.", str(error), "u"],
                               capture_output=True, text=True, env={**os.environ, "IA_CLAVE": "nvapi-123456789"})
        self.assertEqual((r.returncode, r.stdout), (3, ""))

    def test_detecta_la_clave_en_el_comentario(self):
        with self.assertRaises(informe.FugaDeSecreto):
            informe.comprobar_fugas("clave nvapi-123456789", {"IA_CLAVE": "nvapi-123456789"})
        informe.comprobar_fugas("nada", {"IA_CLAVE": "nvapi-123456789", "GH_TOKEN": ""})


if __name__ == "__main__":
    unittest.main()
