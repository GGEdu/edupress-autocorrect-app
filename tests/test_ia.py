import json
import unittest

from apoyo import CORRECCION, ServidorFalso, respuesta_chat

import ia

MENSAJES = [{"role": "user", "content": "hola"}]


def sin_espera(_segundos):
    pass


class Pedir(unittest.TestCase):
    def test_envia_modelo_clave_y_modo_json(self):
        with ServidorFalso([(200, respuesta_chat('{"a": 1}'), None)]) as s:
            r = ia.pedir(s.url, "clave-x", "m/1", MENSAJES, esperar=sin_espera)
        p = s.peticiones[0]
        self.assertEqual(p["ruta"], "/v1/chat/completions")
        self.assertEqual(p["autorizacion"], "Bearer clave-x")
        self.assertEqual(p["cuerpo"]["model"], "m/1")
        self.assertEqual(p["cuerpo"]["response_format"], {"type": "json_object"})
        self.assertEqual((r.texto, r.tokens_entrada, r.tokens_salida), ('{"a": 1}', 1200, 300))

    def test_si_no_admite_modo_json_repite_sin_el(self):
        with ServidorFalso([(400, {"error": "response_format not supported"}, None),
                            (200, respuesta_chat("{}"), None)]) as s:
            ia.pedir(s.url, "k", "m", MENSAJES, esperar=sin_espera)
        self.assertNotIn("response_format", s.peticiones[1]["cuerpo"])

    def test_reintenta_429_respetando_retry_after(self):
        esperas = []
        with ServidorFalso([(429, {"error": "slow down"}, {"Retry-After": "2"}),
                            (200, respuesta_chat("{}"), None)]) as s:
            ia.pedir(s.url, "k", "m", MENSAJES, esperar=esperas.append)
        self.assertEqual(esperas, [2.0])

    def test_clave_rechazada_da_un_mensaje_claro(self):
        with ServidorFalso([(401, {"error": "bad key"}, None)]) as s:
            with self.assertRaisesRegex(ia.ErrorIA, "IA_CLAVE"):
                ia.pedir(s.url, "k", "m", MENSAJES, esperar=sin_espera)

    def test_429_persistente_explica_la_cuota(self):
        with ServidorFalso([(429, {}, None)] * 3) as s:
            with self.assertRaisesRegex(ia.ErrorIA, "cuota gratuita"):
                ia.pedir(s.url, "k", "m", MENSAJES, esperar=sin_espera)


    def test_quitar_el_modo_json_no_gasta_intento(self):
        esperas = []
        with ServidorFalso([(400, {"error": "response_format"}, None), (429, {}, None), (429, {}, None),
                            (200, respuesta_chat("{}"), None)]) as s:
            ia.pedir(s.url, "k", "m", MENSAJES, intentos=3, esperar=esperas.append)
        self.assertEqual(len(s.peticiones), 4)
        self.assertEqual(len(esperas), 2)

    def test_un_200_que_no_es_json_se_reintenta_y_luego_falla_con_mensaje(self):
        html = "<html>Bad gateway</html>"
        with ServidorFalso([(200, html, None)] * 3) as s:
            with self.assertRaisesRegex(ia.ErrorIA, "No se pudo hablar"):
                ia.pedir(s.url, "k", "m", MENSAJES, esperar=sin_espera)
        self.assertEqual(len(s.peticiones), 3)

    def test_retry_after_invalido_usa_la_espera_por_defecto(self):
        esperas = []
        with ServidorFalso([(503, {}, {"Retry-After": "nan"}), (200, respuesta_chat("{}"), None)]) as s:
            ia.pedir(s.url, "k", "m", MENSAJES, esperar=esperas.append)
        self.assertEqual(esperas, [10.0])


class Anthropic(unittest.TestCase):
    def test_con_claude_no_envia_temperature_ni_modo_json(self):
        cuerpo = ia._cuerpo("https://api.anthropic.com/v1/", "claude-haiku-5-5", MENSAJES)
        self.assertNotIn("temperature", cuerpo)
        self.assertNotIn("response_format", cuerpo)
        self.assertEqual(cuerpo["max_tokens"], 8192)

    def test_otros_proveedores_siguen_igual(self):
        url = "https://api.cloudflare.com/client/v4/accounts/x/ai/v1"
        cuerpo = ia._cuerpo(url, "@cf/meta/llama-3.3-70b-instruct-fp8-fast", MENSAJES)
        self.assertEqual(cuerpo["temperature"], 0.2)
        self.assertEqual(cuerpo["response_format"], {"type": "json_object"})
        self.assertEqual(cuerpo["max_tokens"], 4096)


class Restantes(unittest.TestCase):
    def test_lee_las_cabeceras_de_openai_y_anthropic(self):
        self.assertEqual(ia.restantes({"x-ratelimit-remaining-tokens": "12000",
                                       "x-ratelimit-remaining-requests": "48"}), "12000 tokens y 48 peticiones")
        self.assertEqual(ia.restantes({"anthropic-ratelimit-tokens-remaining": "900"}), "900 tokens")

    def test_sin_cabeceras_no_dice_nada(self):
        self.assertIsNone(ia.restantes({}))

    def test_llega_hasta_la_respuesta(self):
        with ServidorFalso([(200, respuesta_chat("{}"), {"x-ratelimit-remaining-tokens": "500"})]) as s:
            r = ia.pedir(s.url, "k", "m", MENSAJES, esperar=sin_espera)
        self.assertEqual(r.restantes, "500 tokens")


class ExtraerJson(unittest.TestCase):
    def test_json_limpio(self):
        self.assertEqual(ia.extraer_json(json.dumps(CORRECCION))["nota"], 6)

    def test_con_razonamiento_y_bloque_de_codigo(self):
        texto = '<think>pienso {no json}</think>\n```json\n{"nota": 5}\n```'
        self.assertEqual(ia.extraer_json(texto), {"nota": 5})

    def test_sin_json_falla(self):
        with self.assertRaises(ValueError):
            ia.extraer_json("No puedo corregir esto.")


if __name__ == "__main__":
    unittest.main()
