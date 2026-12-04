import tempfile
import unittest
from pathlib import Path

from apoyo import RAIZ

import formularios
import leer_issue

try:
    import yaml
except ImportError:  # las pruebas de YAML se saltan si no está PyYAML
    yaml = None

PLANTILLA = """name: Prueba
body:
  - type: input
    id: alumno
    attributes:
      label: Alumno
  # <generado:skills-practica>
  - type: input
    id: skills
  # </generado:skills-practica>
  # <generado:agente>
  # </generado:agente>
  - type: textarea
    id: entrega
    attributes:
      label: Entrega
"""


def repo(tmp: str, skills: dict[str, str]) -> Path:
    raiz = Path(tmp)
    (raiz / ".github" / "ISSUE_TEMPLATE").mkdir(parents=True)
    (raiz / ".github" / "ISSUE_TEMPLATE" / "prueba.yml").write_text(PLANTILLA, encoding="utf-8")
    (raiz / "agentes").mkdir()
    (raiz / "agentes" / "corrector.md").write_text("---\nname: corrector\ndescription: Corrige.\nskills: base\n---\nx", encoding="utf-8")
    for nombre, descripcion in {"base": "Siempre.", **skills}.items():
        (raiz / "skills" / nombre).mkdir(parents=True)
        (raiz / "skills" / nombre / "SKILL.md").write_text(f'---\nname: {nombre}\ndescription: "{descripcion}"\n---\nx', encoding="utf-8")
    return raiz


class Regenerar(unittest.TestCase):
    def test_desplegables_sin_las_skills_del_corrector_e_idempotente(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = repo(tmp, {"php": "Revisa PHP.", "redes": "Subredes."})
            self.assertEqual(len(formularios.regenerar(raiz)), 1)
            texto = (raiz / ".github" / "ISSUE_TEMPLATE" / "prueba.yml").read_text(encoding="utf-8")
            self.assertEqual(formularios.regenerar(raiz), [])
        self.assertIn('        - "php"\n        - "redes"\n', texto)
        self.assertNotIn('- "base"', texto)
        self.assertIn("      multiple: true\n", texto)
        self.assertIn('        - "corrector"\n      default: 0\n', texto)
        self.assertTrue(texto.endswith("      label: Entrega\n"))

    def test_sin_opciones_queda_como_texto(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = repo(tmp, {})
            formularios.regenerar(raiz)
            texto = (raiz / ".github" / "ISSUE_TEMPLATE" / "prueba.yml").read_text(encoding="utf-8")
        self.assertIn("  - type: input\n    id: skills\n", texto)
        self.assertIn("Todavía no hay ninguna", texto)

    @unittest.skipUnless(yaml, "sin PyYAML")
    def test_descripciones_raras_no_rompen_el_yaml_ni_las_marcas(self):
        rara = 'Uno: dos \\"tres\\" # </generado:skills-practica> - [x] {y}'
        with tempfile.TemporaryDirectory() as tmp:
            raiz = repo(tmp, {"rara": rara})
            formularios.regenerar(raiz)
            formularios.regenerar(raiz)
            datos = yaml.safe_load((raiz / ".github" / "ISSUE_TEMPLATE" / "prueba.yml").read_text(encoding="utf-8"))
        campos = {b["id"]: b for b in datos["body"]}
        self.assertEqual(campos["skills"]["attributes"]["options"], ["rara"])
        self.assertEqual(campos["agente"]["type"], "dropdown")
        self.assertEqual([b["id"] for b in datos["body"]], ["alumno", "skills", "agente", "entrega"])

    def test_los_formularios_del_repo_estan_al_dia(self):
        for plantilla in sorted((RAIZ / ".github" / "ISSUE_TEMPLATE").glob("*.yml")):
            texto = plantilla.read_text(encoding="utf-8")
            regenerado = formularios.BLOQUE.sub(lambda m: m.group(1) + formularios.bloque(m.group(2)) + m.group(4), texto)
            with self.subTest(plantilla=plantilla.name):
                self.assertEqual(texto, regenerado, "Ejecuta python3 corrector/formularios.py")

    @unittest.skipUnless(yaml, "sin PyYAML")
    def test_los_formularios_del_repo_son_yaml_valido_con_las_etiquetas_que_lee_leer_issue(self):
        for nombre, campos in leer_issue.FORMULARIOS.items():
            datos = yaml.safe_load((RAIZ / ".github" / "ISSUE_TEMPLATE" / f"{nombre}.yml").read_text(encoding="utf-8"))
            etiquetas = [b["attributes"]["label"] for b in datos["body"] if b["type"] != "markdown"]
            with self.subTest(formulario=nombre):
                self.assertEqual(etiquetas, [etiqueta for etiqueta, _, _ in campos])

    def test_la_practica_admite_varios_agentes_y_la_correccion_uno(self):
        practica = (RAIZ / ".github" / "ISSUE_TEMPLATE" / "practica.yml").read_text(encoding="utf-8")
        correccion = (RAIZ / ".github" / "ISSUE_TEMPLATE" / "correccion.yml").read_text(encoding="utf-8")
        bloque_practica = practica[practica.index("<generado:agentes-practica>"):practica.index("</generado:agentes-practica>")]
        bloque_correccion = correccion[correccion.index("<generado:agente>"):correccion.index("</generado:agente>")]
        self.assertIn("label: Agentes", bloque_practica)
        self.assertIn("multiple: true", bloque_practica)
        self.assertIn("IA_AGENTES_MAX", bloque_practica)
        self.assertIn("label: Agente\n", bloque_correccion)
        self.assertNotIn("multiple: true", bloque_correccion)


class DesplegableVacio(unittest.TestCase):
    def test_none_cuenta_como_vacio_solo_en_desplegables(self):
        cuerpo = "### Nombre del agente\n\nx\n\n### Qué hace\n\ny\n\n### Skills que usa siempre\n\nNone\n\n### Instrucciones del agente\n\nNone\n"
        secciones = leer_issue.leer_secciones(cuerpo, "agente")
        self.assertEqual(secciones["Skills que usa siempre"], "")
        self.assertEqual(secciones["Instrucciones del agente"], "None")


class NombresRaros(unittest.TestCase):
    def test_solo_salen_nombres_validos_y_un_fichero_ilegible_no_rompe(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = repo(tmp, {"php": "Revisa PHP."})
            for raro in ("Mi Skill", 'a"b', "Mayus"):
                (raiz / "skills" / raro).mkdir()
                (raiz / "skills" / raro / "SKILL.md").write_text("---\nname: x\n---\nx", encoding="utf-8")
            (raiz / "agentes" / "README.md").write_text("léeme", encoding="utf-8")
            (raiz / "skills" / "latin").mkdir()
            (raiz / "skills" / "latin" / "SKILL.md").write_bytes("---\ndescription: año\n---\nx".encode("latin-1"))
            formularios.regenerar(raiz)
            texto = (raiz / ".github" / "ISSUE_TEMPLATE" / "prueba.yml").read_text(encoding="utf-8")
        self.assertIn('        - "latin"\n        - "php"\n', texto)
        for raro in ("Mi Skill", 'a\\"b', "Mayus", "README"):
            self.assertNotIn(raro, texto.split("options:")[1])


if __name__ == "__main__":
    unittest.main()
