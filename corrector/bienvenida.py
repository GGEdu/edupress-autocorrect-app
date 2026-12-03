"""Texto del issue «Empieza aquí»: pasos de configuración con enlaces directos al repo.

Uso: python3 corrector/bienvenida.py <url del repo>   (por ejemplo, https://github.com/usuario/repo)

El docente no necesita git: los enlaces llevan a la página de secretos de su repo y a
un formulario de corrección ya relleno con el ejemplo de ejemplos/primo.
"""

import sys
from pathlib import Path
from urllib.parse import quote, urlencode

RAIZ = Path(__file__).resolve().parent.parent
EJEMPLO = RAIZ / "ejemplos" / "primo"
TITULO = "Empieza aquí: configura la corrección"

# id del campo en .github/ISSUE_TEMPLATE/correccion.yml -> fichero del ejemplo
CAMPOS_EJEMPLO = (
    ("alumno", "alumno.txt"),
    ("skills", "skills.txt"),
    ("enunciado", "enunciado.md"),
    ("solucion", "solucion.md"),
    ("rubrica", "rubrica.md"),
    ("entrega", "entrega.md"),
)


def enlace_ejemplo(repo: str, ejemplo: Path = EJEMPLO) -> str:
    """URL del formulario «Nueva corrección» con los campos rellenos con el ejemplo."""
    campos = {"template": "correccion.yml", "title": "Corrección: A99 (ejemplo)"}
    for campo, fichero in CAMPOS_EJEMPLO:
        campos[campo] = (ejemplo / fichero).read_text(encoding="utf-8").strip()
    return f"{repo}/issues/new?{urlencode(campos, quote_via=quote)}"


def texto(repo: str) -> str:
    repo = repo.rstrip("/")
    return f"""Este repo corrige entregas con IA desde formularios. Antes de empezar solo hay que darle una clave de IA. No hace falta git: todo se hace desde la web.

### 1. Consigue una clave gratuita

Abre [la página de claves de NVIDIA](https://build.nvidia.com/settings/api-keys), inicia sesión o crea una cuenta, y genera una clave. Cópiala: empieza por `nvapi-`.

### 2. Guárdala en tu repo

Abre [la página de secretos de este repo]({repo}/settings/secrets/actions/new). En **Name** escribe `IA_CLAVE`, en **Secret** pega la clave y pulsa **Add secret**.

> Pega la clave solo ahí, nunca en un issue ni en un comentario. Los issues quedan a la vista (en un fork, de cualquiera) y en el historial. En la página de secretos queda cifrada y nadie puede volver a verla, ni siquiera tú: si la pierdes, crea otra.

### 3. Prueba con el ejemplo

Abre [este formulario, ya relleno con un ejemplo]({enlace_ejemplo(repo)}), y pulsa **Create**. En unos minutos aparecerá la corrección como comentario del issue.

### Y después

- **Corregir muchas entregas a la vez** (ficheros, PDF, Word o un ZIP): crea una [Nueva práctica]({repo}/issues/new?template=practica.yml). Te responderá con el enlace para subir las entregas, y cada subida se corrige sola.
- **Corregir una entrega pegando el texto:** [Nueva corrección]({repo}/issues/new?template=correccion.yml).
- **Explicar cómo se corrige un tipo de práctica:** [Nueva skill]({repo}/issues/new?template=skill.yml).
- **Tener un corrector propio** (pocas veces hace falta): [Nuevo agente]({repo}/issues/new?template=agente.yml).
- **Usar otro proveedor** (Gemini, Cloudflare…): crea las variables `IA_URL` e `IA_MODELO` en [Variables]({repo}/settings/variables/actions). Los valores están en el [README]({repo}#proveedores).

Cierra este issue cuando hayas terminado.
"""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    sys.stdout.write(texto(sys.argv[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
