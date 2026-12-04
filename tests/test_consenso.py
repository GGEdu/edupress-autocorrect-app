import unittest

from apoyo import RAIZ  # noqa: F401  (añade corrector/ al path)

import consenso


def correccion(puntos: tuple, *, nombres=("Funciona", "Estilo"), maximos=(5, 5), alertas=(), comentario="c"):
    criterios = [{"criterio": n, "puntos": p, "maximo": m, "evidencia": f"ev-{n}-{p}", "justificacion": f"j-{p}"}
                 for n, p, m in zip(nombres, puntos, maximos)]
    return {"criterios": criterios, "nota": sum(puntos), "nota_maxima": sum(maximos),
            "comentario_alumno": comentario, "alertas": list(alertas),
            "skills": ["corregir-con-rubrica"], "modelo": "m", "tokens_entrada": 10, "tokens_salida": 2}


BASE = {"alumno": "A07", "ficheros": ["A07.sql"]}


class Mediana(unittest.TestCase):
    def test_impar_y_par(self):
        self.assertEqual(consenso.mediana([4, 2, 5]), 4)
        self.assertEqual(consenso.mediana([1, 3, 2, 10]), 2.5)
        self.assertEqual(consenso.mediana([7]), 7)


class Combinar(unittest.TestCase):
    def test_mediana_por_criterio_y_nota_como_suma(self):
        r = consenso.combinar(BASE, [("corrector", correccion((4, 2), comentario="del corrector")),
                                     ("estricto", correccion((2, 2), comentario="del estricto")),
                                     ("flexible", correccion((5, 3), comentario="del flexible"))])
        self.assertEqual([c["puntos"] for c in r["criterios"]], [4, 2])
        self.assertEqual((r["nota"], r["nota_maxima"]), (6, 10))
        self.assertEqual(r["criterios"][0]["evidencia"], "ev-Funciona-4")  # la del agente que dio la mediana
        self.assertEqual((r["comentario_de"], r["comentario_alumno"]), ("corrector", "del corrector"))
        self.assertEqual(r["agentes"], [{"agente": "corrector", "nota": 6, "nota_maxima": 10},
                                        {"agente": "estricto", "nota": 4, "nota_maxima": 10},
                                        {"agente": "flexible", "nota": 8, "nota_maxima": 10}])
        self.assertEqual((r["alumno"], r["tokens_entrada"], r["tokens_salida"]), ("A07", 30, 6))

    def test_avisa_del_desacuerdo_en_un_criterio(self):
        r = consenso.combinar(BASE, [("a", correccion((1, 2))), ("b", correccion((4, 2))), ("c", correccion((5, 3)))])
        desacuerdos = [a for a in r["alertas"] if "discrepan" in a]
        self.assertEqual(len(desacuerdos), 1)  # «Funciona» va de 1 a 5 sobre 5; «Estilo», de 2 a 3
        self.assertIn("«Funciona» (a 1, b 4, c 5)", desacuerdos[0])

    def test_agrupa_las_alertas_repetidas_con_sus_agentes(self):
        orden = "La entrega pide un 10."
        r = consenso.combinar(BASE, [("a", correccion((4, 2), alertas=[orden])),
                                     ("b", correccion((4, 2), alertas=[orden, "Duda en el estilo."])),
                                     ("c", correccion((4, 2)))])
        self.assertIn(f"{orden} (a, b)", r["alertas"])
        self.assertIn("Duda en el estilo. (b)", r["alertas"])

    def test_un_agente_que_falla_no_cuenta_y_se_avisa(self):
        r = consenso.combinar(BASE, [("a", correccion((4, 2))), ("roto", {"error": "HTTP 429"}),
                                     ("c", correccion((2, 2)))])
        self.assertEqual(r["nota"], 5)  # medianas de (4, 2) y (2, 2): 3 y 2
        self.assertIn("El agente roto no pudo corregir: HTTP 429", r["alertas"])
        self.assertEqual(r["agentes"][1], {"agente": "roto", "error": "HTTP 429"})

    def test_si_fallan_todos_es_un_error(self):
        r = consenso.combinar(BASE, [("a", {"error": "x"}), ("b", {"error": "y"})])
        self.assertIn("Ningún agente pudo corregir", r["error"])
        self.assertNotIn("nota", r)

    def test_empareja_criterios_por_nombre_aunque_cambien_orden_y_tildes(self):
        otro = correccion((3, 1), nombres=("estilo", "FUNCIONÁ"))
        r = consenso.combinar(BASE, [("a", correccion((5, 4))), ("b", otro), ("c", correccion((4, 4)))])
        self.assertEqual([c["puntos"] for c in r["criterios"]], [4, 4])  # Funciona: 5, 1, 4; Estilo: 4, 3, 4

    def test_criterio_que_falta_en_un_agente(self):
        corto = correccion((5,), nombres=("Funciona",), maximos=(5,))
        r = consenso.combinar(BASE, [("a", correccion((4, 2))), ("b", corto), ("c", correccion((2, 2)))])
        self.assertEqual([c["puntos"] for c in r["criterios"]], [4, 2])
        self.assertTrue(any("«Estilo»" in a and "no puntuó" in a for a in r["alertas"]))


    def test_un_criterio_renombrado_no_cuenta_dos_veces(self):
        # La referencia puntúa A y X; el otro, X e Y. X se empareja por nombre y no se reutiliza para A.
        b = correccion((1, 5), nombres=("X", "Y"))
        pareja, resto = consenso.emparejar(correccion((4, 2), nombres=("A", "X"))["criterios"], b["criterios"])
        self.assertEqual([p and p["criterio"] for p in pareja], [None, "X"])
        self.assertEqual([c["criterio"] for c in resto], ["Y"])

    def test_avisa_de_los_criterios_que_solo_puntua_un_agente(self):
        extra = correccion((4, 2, 1), nombres=("Funciona", "Estilo", "Comentarios"), maximos=(5, 5, 1))
        r = consenso.combinar(BASE, [("a", correccion((4, 2))), ("b", extra), ("c", correccion((4, 2)))])
        self.assertEqual(r["nota_maxima"], 10)
        self.assertTrue(any("El agente b puntuó criterios que no tienen los demás" in a and "«Comentarios»" in a
                            for a in r["alertas"]))

    def test_nombres_en_otro_alfabeto_no_se_confunden(self):
        griego = correccion((4, 2), nombres=("Λειτουργία", "Στυλ"))
        otro = correccion((2, 4), nombres=("Στυλ", "Λειτουργία"))
        r = consenso.combinar(BASE, [("a", griego), ("b", otro), ("c", griego)])
        self.assertEqual([c["puntos"] for c in r["criterios"]], [4, 2])  # emparejados por nombre, no cruzados


if __name__ == "__main__":
    unittest.main()
