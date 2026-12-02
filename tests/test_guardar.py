import tempfile
import unittest
from pathlib import Path

from apoyo import RAIZ  # noqa: F401  (añade corrector/ al path)

import catalogo
import guardar


def datos(tmp: str, **ficheros) -> Path:
    d = Path(tmp) / "trabajo"
    d.mkdir()
    for nombre, texto in ficheros.items():
        (d / nombre.replace("_", ".")).write_text(texto, encoding="utf-8")
    return d


class NombreValido(unittest.TestCase):
    def test_normaliza(self):
        self.assertEqual(guardar.nombre_valido("Montaje de PC (SMR)"), "montaje-de-pc-smr")
        self.assertEqual(guardar.nombre_valido("Corrección"), "correccion")

    def test_una_ruta_queda_reducida_a_un_nombre(self):
        self.assertEqual(guardar.nombre_valido("../../etc/passwd"), "etc-passwd")

    def test_vacio_falla(self):
        with self.assertRaises(guardar.DatosInvalidos):
            guardar.nombre_valido("¡¡!!")


class Guardar(unittest.TestCase):
    def test_skill_nueva_se_lee_con_el_catalogo(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp) / "repo"
            d = datos(tmp, nombre_txt="Montaje PC", descripcion_txt='Piezas "compatibles".\nSegunda línea',
                      instrucciones_md="Comprueba el socket.", referencia_md="| CPU | Socket |")
            ruta, existia = guardar.guardar("skill", d, raiz)
            skill = catalogo.cargar_skill(raiz, "montaje-pc")
            self.assertFalse(existia)
            self.assertEqual(ruta, raiz / "skills" / "montaje-pc" / "SKILL.md")
            self.assertEqual(skill.descripcion, 'Piezas "compatibles". Segunda línea')
            self.assertEqual(skill.instrucciones, "Comprueba el socket.")
            self.assertEqual(skill.referencias, (("referencia.md", "| CPU | Socket |"),))
            _, existia = guardar.guardar("skill", d, raiz)
            self.assertTrue(existia)

    def test_reemplazar_sin_referencia_quita_la_vieja(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp) / "repo"
            d = datos(tmp, nombre_txt="pc", descripcion_txt="x", instrucciones_md="v1", referencia_md="tabla vieja")
            guardar.guardar("skill", d, raiz)
            (d / "referencia.md").unlink()
            (d / "instrucciones.md").write_text("v2", encoding="utf-8")
            guardar.guardar("skill", d, raiz)
            skill = catalogo.cargar_skill(raiz, "pc")
            self.assertEqual((skill.instrucciones, skill.referencias), ("v2", ()))

    def test_practica_crea_carpeta_con_entregas_y_enlace_de_subida(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp) / "repo"
            (raiz / "skills" / "php").mkdir(parents=True)
            (raiz / "skills" / "php" / "SKILL.md").write_text("---\nname: php\n---\nx", encoding="utf-8")
            d = datos(tmp, nombre_txt="DWES UT2 Primos", enunciado_md="E", solucion_md="S", rubrica_md="R", skills_txt="php")
            ruta, existia = guardar.guardar("practica", d, raiz)
            carpeta = raiz / "practicas" / "dwes-ut2-primos"
            self.assertEqual((ruta, existia), (carpeta / "enunciado.md", False))
            self.assertEqual((carpeta / "skills.txt").read_text(encoding="utf-8"), "php\n")
            self.assertTrue((carpeta / "entregas" / ".gitkeep").exists())
            self.assertFalse((carpeta / "agente.txt").exists())
            texto = guardar.comentario("practica", "dwes-ut2-primos", Path("x"), False,
                                       {"GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "p/r", "RAMA": "main"})
            self.assertIn("(https://github.com/p/r/upload/main/practicas/dwes-ut2-primos/entregas)", texto)

    def test_practica_con_agente_inexistente_falla(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = datos(tmp, nombre_txt="p", enunciado_md="E", solucion_md="S", rubrica_md="R", agente_txt="otro")
            with self.assertRaisesRegex(guardar.DatosInvalidos, "otro"):
                guardar.guardar("practica", d, Path(tmp) / "repo")

    def test_agente_con_skill_inexistente_falla(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp) / "repo"
            d = datos(tmp, nombre_txt="smr", descripcion_txt="x", instrucciones_md="y", skills_txt="redes")
            with self.assertRaisesRegex(guardar.DatosInvalidos, "redes"):
                guardar.guardar("agente", d, raiz)

    def test_agente_se_lee_con_el_catalogo(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp) / "repo"
            (raiz / "skills" / "base").mkdir(parents=True)
            (raiz / "skills" / "base" / "SKILL.md").write_text("---\nname: base\n---\nx", encoding="utf-8")
            d = datos(tmp, nombre_txt="Corrector SMR", descripcion_txt="Corrige SMR.", instrucciones_md="Eres...", skills_txt="base")
            guardar.guardar("agente", d, raiz)
            agente = catalogo.cargar_agente(raiz, "corrector-smr")
            self.assertEqual((agente.skills, agente.instrucciones), (("base",), "Eres..."))


if __name__ == "__main__":
    unittest.main()
