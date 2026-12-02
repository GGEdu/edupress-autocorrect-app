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
import sys
from pathlib import Path

import catalogo
import ia
import resultado

RAIZ = Path(__file__).resolve().parent.parent
URL_POR_DEFECTO = "https://integrate.api.nvidia.com/v1"
MODELO_POR_DEFECTO = "mistralai/mistral-large-4-1t-a52b"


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
    except (ValueError, resultado.SalidaInvalida) as error:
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
    }


def configuracion(entorno: dict) -> dict:
    def var(nombre: str, defecto: str = "") -> str:
        return (entorno.get(nombre) or "").strip() or defecto

    clave = var("IA_CLAVE")
    if not clave:
        raise ErrorCorreccion(
            "No hay clave: crea el secreto IA_CLAVE en Settings → Secrets and variables → Actions."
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
        (d / "error.txt").write_text(f"{error}\n", encoding="utf-8")
        print(error, file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 — el docente necesita un aviso, no un traceback mudo
        (d / "error.txt").write_text(f"Error inesperado ({type(error).__name__}). Mira el registro.\n", encoding="utf-8")
        raise
    (d / "resultado.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Nota: {datos['nota']:g} / {datos['nota_maxima']:g} ({datos['modelo']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
