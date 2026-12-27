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
        self.assertIn("| Funciona &#124; casos | 4,5 / 5 | ` return true; siempre ` |", informe.informe(RESULTADO))

    def test_evidencia_con_comillas_invertidas_usa_valla_mas_larga(self):
        self.assertEqual(informe.codigo("a `b` c"), "`` a `b` c ``")

    def test_neutraliza_menciones_imagenes_y_html(self):
        texto = informe.informe({**RESULTADO, "comentario_alumno": "@profe ![x](http://e/?k) <img src=x>"})
        for peligro in ("@profe", "![", "<img"):
            self.assertNotIn(peligro, texto)

    def test_las_comparaciones_no_se_escapan_y_el_html_si(self):
        self.assertEqual(informe.neutralizar("anio < 1970 y x <= 2"), "anio < 1970 y x <= 2")
        for etiqueta in ("<b>", "</b>", "<!-- x -->", "<?php", "<http://e>"):
            self.assertTrue(informe.neutralizar(etiqueta).startswith("&lt;"), etiqueta)

    def test_el_codigo_de_una_celda_se_ve_tal_cual(self):
        self.assertEqual(informe.celda("El filtro `anio < 1970` selecciona"),
                         "El filtro <code>anio &#60; 1970</code> selecciona")
        self.assertEqual(informe.celda("usa ``a ` b``"), "usa <code>a &#96; b</code>")

    def test_el_codigo_de_una_celda_no_abre_html_ni_parte_la_tabla(self):
        texto = informe.celda("`<img src=x onerror=alert(1)>` y `a|b` y `@profe` y c|d")
        for peligro in ("<img", "a|b", "@profe"):
            self.assertNotIn(peligro, texto)
        self.assertIn("c&#124;d", texto)

    def test_una_barra_invertida_delante_no_parte_la_tabla(self):
        for funcion in (informe.celda, informe.codigo):
            self.assertNotIn("|", funcion("a \\| 10 / 10 | b"), funcion.__name__)

    def test_neutraliza_los_enlaces_por_referencia(self):
        texto = informe.neutralizar("[aquí][x] y [aquí][]\n\n[x]: http://e")
        for peligro in ("][", "]:"):
            self.assertNotIn(peligro, texto)

    def test_una_comilla_sin_cierre_o_escapada_no_abre_codigo(self):
        self.assertEqual(informe.celda("a ` <b> c"), "a ` &lt;b> c")
        self.assertEqual(informe.celda("\\`<b>` c"), "\\`&lt;b>` c")

    def test_alertas_solo_si_hay(self):
        self.assertNotIn("Alertas", informe.informe(RESULTADO))
        self.assertIn("### Alertas para el docente\n\n- Entrega incompleta",
                      informe.informe({**RESULTADO, "alertas": ["Entrega incompleta"]}))

    def test_pie_con_agente_skills_modelo_y_tokens(self):
        self.assertIn("Agente: corrector. Skills: corregir-con-rubrica, revisar-php. Modelo: falso/modelo. "
                      "Tokens: 1200 de entrada y 300 de salida.", informe.informe(RESULTADO))
        self.assertNotIn("Límite del proveedor", informe.informe(RESULTADO))
        self.assertTrue(informe.pie({**RESULTADO, "restantes": "12000 tokens y 48 peticiones"}).endswith(
            " Límite del proveedor ahora mismo: quedan 12000 tokens y 48 peticiones."))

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
        with self.assertRaises(informe.FugaDeSecreto):
            informe.comprobar_fugas("clave nvapi-123456789", {"IA_CLAVE": "nvapi-123456789\n"})
        informe.comprobar_fugas("nada", {"IA_CLAVE": "nvapi-123456789", "GH_TOKEN": ""})


if __name__ == "__main__":
    unittest.main()
