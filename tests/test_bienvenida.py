import unittest
from urllib.parse import parse_qs, urlsplit

from apoyo import RAIZ

import bienvenida
import leer_issue

REPO = "https://github.com/profe/correcciones"


class Bienvenida(unittest.TestCase):
    def test_enlaces_directos_al_repo(self):
        texto = bienvenida.texto(REPO + "/")
        for enlace in ("/settings/secrets/actions/new)", "/issues/new?template=skill.yml)",
                       "/issues/new?template=agente.yml)", "/settings/variables/actions)"):
            self.assertIn(REPO + enlace, texto)
        self.assertIn("`IA_CLAVE`", texto)

    def test_no_dispara_ningun_workflow(self):
        texto = bienvenida.texto(REPO)
        self.assertFalse(texto.startswith("### "))

    def test_ejemplo_relleno_con_ids_del_formulario(self):
        url = urlsplit(bienvenida.enlace_ejemplo(REPO))
        campos = {k: v[0] for k, v in parse_qs(url.query).items()}
        self.assertEqual(f"{url.scheme}://{url.netloc}{url.path}", REPO + "/issues/new")
        self.assertEqual(campos["template"], "correccion.yml")
        self.assertEqual(campos["skills"], "revisar-php")
        entrega = (RAIZ / "ejemplos" / "primo" / "entrega.md").read_text(encoding="utf-8").strip()
        self.assertEqual(campos["entrega"], entrega)

    def test_los_ids_existen_en_el_formulario(self):
        formulario = (RAIZ / ".github" / "ISSUE_TEMPLATE" / "correccion.yml").read_text(encoding="utf-8")
        for campo, _ in bienvenida.CAMPOS_EJEMPLO:
            self.assertIn(f"    id: {campo}\n", formulario)
        self.assertEqual(len(leer_issue.FORMULARIOS["correccion"]), len(bienvenida.CAMPOS_EJEMPLO) + 1)

    def test_la_url_del_ejemplo_no_es_demasiado_larga(self):
        self.assertLess(len(bienvenida.enlace_ejemplo(REPO)), 8000)


if __name__ == "__main__":
    unittest.main()
