"""Corrige una entrega con el agente y las skills del repo y una API compatible con OpenAI.

Uso: python3 corrector/corregir.py <dir_trabajo>

<dir_trabajo> tiene enunciado.md, solucion.md, rubrica.md y entrega.md, y opcionalmente
alumno.txt, agente.txt (por defecto «corrector») y skills.txt (skills de la práctica).
Deja la corrección en <dir_trabajo>/resultado.json o el motivo del fallo en error.txt.

Configuración por variables de entorno (las vacías cuentan como no definidas):
    IA_CLAVE   clave del proveedor (secreto)
    IA_URL     URL base de la API (por defecto, NVIDIA)
    IA_MODELO  modelo del proveedor
"""

import json
import os
import re
import sys
from pathlib import Path

import catalogo
import ia
import resultado

RAIZ = Path(__file__).resolve().parent.parent
URL_POR_DEFECTO = "https://integrate.api.nvidia.com/v1"
MODELO_POR_DEFECTO = "z-ai/glm-5.3-flash"


class ErrorCorreccion(Exception):
    pass


def _leer(d: Path, fichero: str, obligatorio: bool = True) -> str:
    ruta = d / fichero
    if ruta.is_file() and ruta.read_text(encoding="utf-8").strip():
        return ruta.read_text(encoding="utf-8")
    if obligatorio:
        raise ErrorCorreccion(f"Falta {fichero}.")
    return ""


def _interpretar(respuesta: ia.Respuesta) -> dict:
    try:
        return resultado.normalizar(ia.extraer_json(respuesta.texto))
    except (ValueError, RecursionError, resultado.SalidaInvalida) as error:
        if respuesta.cortada:  # el JSON llega roto: mejor decir por qué que el error de lectura
            raise ErrorCorreccion("La respuesta del modelo se ha cortado a medias porque ha llegado a su límite "
                                  "de longitud. Si vuelve a pasar, prueba otro modelo en la variable IA_MODELO.") from None
        raise ErrorCorreccion(str(error)) from None


def corregir(d: Path, config: dict, raiz: Path = RAIZ, pedir=ia.pedir) -> dict:
    documentos = {nombre: _leer(d, fichero) for nombre, fichero in catalogo.DOCUMENTOS}
    agente_nombre = (catalogo.lista_nombres(_leer(d, "agente.txt", False)) or ["corrector"])[0]
    agente, skills = catalogo.cargar(raiz, agente_nombre, catalogo.lista_nombres(_leer(d, "skills.txt", False)))
    esquema = (raiz / "corrector" / "esquema.json").read_text(encoding="utf-8")
    mensajes = [
        {"role": "system", "content": catalogo.prompt_sistema(agente, skills, esquema)},
        {"role": "user", "content": catalogo.mensaje_usuario(documentos)},
    ]

    def llamar(ms):
        return pedir(config["url"], config["clave"], config["modelo"], ms)

    respuesta = llamar(mensajes)
    try:
        correccion = _interpretar(respuesta)
    except ErrorCorreccion as error:  # un segundo intento, diciéndole qué falló
        respuesta = llamar(mensajes + [
            {"role": "assistant", "content": respuesta.texto},
            {"role": "user", "content": f"Tu respuesta no sirve: {error} Responde solo con el objeto JSON del esquema."},
        ])
        correccion = _interpretar(respuesta)

    return {
        **correccion,
        "alumno": _leer(d, "alumno.txt", False).strip(),
        "agente": agente.nombre,
        "skills": [s.nombre for s in skills],
        "modelo": respuesta.modelo,
        "tokens_entrada": respuesta.tokens_entrada,
        "tokens_salida": respuesta.tokens_salida,
        "restantes": respuesta.restantes,
    }


def pagina_secretos(entorno: dict, nueva: bool = True) -> str:
    """Dónde se crea (o se cambia) el secreto IA_CLAVE: el enlace directo si se sabe el repo."""
    servidor, repo = entorno.get("GITHUB_SERVER_URL"), entorno.get("GITHUB_REPOSITORY")
    if servidor and repo:
        return f"{servidor}/{repo}/settings/secrets/actions" + ("/new" if nueva else "")
    return "Settings → Secrets and variables → Actions"


def configuracion(entorno: dict) -> dict:
    def var(nombre: str, defecto: str = "") -> str:
        return (entorno.get(nombre) or "").strip() or defecto

    clave = var("IA_CLAVE")
    if not clave:
        raise ErrorCorreccion(
            f"Falta la clave de IA. Créala en {pagina_secretos(entorno)} con el nombre IA_CLAVE "
            "y la clave del proveedor como valor (los pasos están en el issue «Empieza aquí»)."
        )
    if not re.fullmatch(r"[!-~]+", clave):  # con un salto de línea en medio, el fallo de la petición la citaría
        raise ErrorCorreccion(
            "La clave de IA está mal guardada: lleva espacios, saltos de línea o signos raros en medio. "
            f"Vuelve a copiarla entera, en una sola línea, en IA_CLAVE ({pagina_secretos(entorno, nueva=False)})."
        )
    return {"clave": clave, "url": var("IA_URL", URL_POR_DEFECTO), "modelo": var("IA_MODELO", MODELO_POR_DEFECTO)}


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    d = Path(sys.argv[1])
    try:
        datos = corregir(d, configuracion(os.environ))
    except (ErrorCorreccion, catalogo.PiezaDesconocida, ia.ErrorIA) as error:
        mensaje = str(error)
        if isinstance(error, ia.ErrorIA) and "IA_CLAVE" in mensaje:
            mensaje += f" Para cambiarla, edita IA_CLAVE en {pagina_secretos(os.environ, nueva=False)}."
        (d / "error.txt").write_text(f"{mensaje}\n", encoding="utf-8")
        print(mensaje, file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 — el docente necesita un aviso, no un traceback mudo
        (d / "error.txt").write_text(f"Error inesperado ({type(error).__name__}). Mira el registro.\n", encoding="utf-8")
        raise
    (d / "resultado.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Nota: {datos['nota']:g} / {datos['nota_maxima']:g} ({datos['modelo']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
