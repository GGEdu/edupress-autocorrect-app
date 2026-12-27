import unittest

from apoyo import CORRECCION

import resultado


def correccion(**cambios):
    return {**CORRECCION, "criterios": [dict(c) for c in CORRECCION["criterios"]], **cambios}


class Normalizar(unittest.TestCase):
    def test_nota_coherente_sin_alertas(self):
        r = resultado.normalizar(correccion())
        self.assertEqual((r["nota"], r["nota_maxima"], r["alertas"]), (6, 10, []))

    def test_la_nota_sale_de_los_criterios_aunque_el_modelo_diga_otra(self):
        r = resultado.normalizar(correccion(nota=10))
        self.assertEqual(r["nota"], 6)
        self.assertIn("El modelo dio 10 / 10", r["alertas"][-1])

    def test_acota_puntos_fuera_de_rango(self):
        c = correccion()
        c["criterios"][0]["puntos"], c["criterios"][1]["puntos"] = 9, -3
        r = resultado.normalizar(c)
        self.assertEqual([x["puntos"] for x in r["criterios"]], [5, 0])
        self.assertTrue(any("rango" in a for a in r["alertas"]))

    def test_alertas_como_texto_u_objetos_no_se_pierden(self):
        casos = [
            ("Entrega vacía.", ["Entrega vacía."]),
            ([{"tipo": "copia", "detalle": "igual a la solución"}], ["copia igual a la solución"]),
            (["", "  ", "Revisa el criterio 2."], ["Revisa el criterio 2."]),
            ("", []),
            (None, []),
        ]
        for brutas, esperadas in casos:
            self.assertEqual(resultado.normalizar(correccion(alertas=brutas))["alertas"], esperadas, brutas)

    def test_solo_pasan_los_campos_del_esquema(self):
        c = correccion(error=None, agentes=5, ficheros="x", alumno="otro")
        c["criterios"][0]["extra"] = "x"
        r = resultado.normalizar(c)
        self.assertEqual(set(r), {"nota", "nota_maxima", "criterios", "comentario_alumno", "alertas"})
        self.assertEqual(set(r["criterios"][0]), {"criterio", "puntos", "maximo", "evidencia", "justificacion"})

    def test_un_emoji_a_medias_no_impide_guardar(self):
        c = correccion(comentario_alumno="bien \ud83d", alertas=["ojo \ud83d"])
        c["criterios"][0]["evidencia"] = "\ud83d"
        r = resultado.normalizar(c)
        str(r).encode("utf-8")
        self.assertEqual(r["comentario_alumno"], "bien ?")

    def test_no_muta_la_entrada(self):
        c = correccion(nota=10)
        resultado.normalizar(c)
        self.assertEqual((c["nota"], c["alertas"]), (10, []))

    def test_salidas_invalidas(self):
        malas = [
            correccion(criterios=[]),
            correccion(criterios=[{**CORRECCION["criterios"][0], "puntos": "4"}]),
            correccion(criterios=[{**CORRECCION["criterios"][0], "justificacion": ""}]),
            correccion(criterios=["texto"]),
            correccion(comentario_alumno=None),
            correccion(criterios=[{**CORRECCION["criterios"][0], "maximo": float("nan")}]),
            correccion(criterios=[{**CORRECCION["criterios"][0], "puntos": float("inf")}]),
            correccion(criterios=[{**CORRECCION["criterios"][0], "puntos": 10 ** 400}]),
        ]
        for mala in malas:
            with self.subTest(mala=mala), self.assertRaises(resultado.SalidaInvalida):
                resultado.normalizar(mala)


if __name__ == "__main__":
    unittest.main()
