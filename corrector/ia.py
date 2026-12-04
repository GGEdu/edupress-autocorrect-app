"""Cliente mínimo para cualquier API compatible con OpenAI (POST <url>/chat/completions).

Sirve para NVIDIA, Google Gemini, Cloudflare Workers AI, Groq, OpenRouter, OpenAI,
Anthropic y cualquier otra que hable ese formato. Solo usa la librería estándar.
"""

import http.client
import json
import math
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

REINTENTABLES = (429, 500, 502, 503, 504)
# Segundos que se espera una respuesta. En las capas gratuitas, una corrección de varios miles de
# tokens tarda a veces más de dos minutos (probado con NVIDIA el 2026-12-02): con 120 s se perdían.
ESPERA_MAXIMA = 300


def _es_anthropic(url_base: str) -> bool:
    return "anthropic.com" in url_base.lower()


def _es_workers_ai(url_base: str) -> bool:
    """La API de Workers AI, directa o por AI Gateway. No cuenta AI Gateway hacia otro proveedor
    (…/openai, …/compat): a OpenAI no se le puede enviar max_tokens con sus modelos que razonan."""
    url = url_base.lower()
    return "api.cloudflare.com" in url or "/workers-ai" in url


def _cuerpo(url_base: str, modelo: str, mensajes: list[dict]) -> dict:
    """Cuerpo de la petición. La capa compatible de Anthropic rechaza (HTTP 400) `temperature`
    por debajo de 1 en los modelos actuales y `response_format` de tipo json_object, así que
    con Claude no se envían; el JSON se saca igualmente del texto con extraer_json. Los modelos
    Claude 5 razonan por defecto y ese razonamiento cuenta dentro de max_tokens: de ahí el margen."""
    if _es_anthropic(url_base):
        return {"model": modelo, "messages": mensajes, "max_tokens": 16000}
    cuerpo = {
        "model": modelo,
        "messages": mensajes,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }
    if _es_workers_ai(url_base):
        # Workers AI corta la salida en 256 tokens si no se indica otra cosa: el JSON llega roto.
        cuerpo["max_tokens"] = 4096
    return cuerpo


# Lo que se puede quitar si el proveedor responde 400. Hay modelos que solo admiten la temperatura
# por defecto (los de OpenAI que razonan, Claude 4.7 y posteriores) y proveedores sin modo JSON.
OPTATIVOS = ("temperature", "response_format")


def _sobrante(detalle: str, cuerpo: dict) -> str | None:
    """El parámetro que hay que quitar tras un 400: el que nombre el error o, si no nombra
    ninguno, el modo JSON, que es lo que más proveedores rechazan. None si no queda nada que quitar."""
    for parametro in OPTATIVOS:
        if parametro in cuerpo and parametro in detalle:
            return parametro
    return "response_format" if "response_format" in cuerpo else None


class ErrorIA(Exception):
    pass


@dataclass(frozen=True)
class Respuesta:
    texto: str
    modelo: str
    tokens_entrada: int | None
    tokens_salida: int | None
    restantes: str | None = None  # lo que queda del límite por minuto o por día, si el proveedor lo anuncia
    cortada: bool = False  # el modelo llegó a su límite de longitud y dejó la respuesta a medias


# Cabeceras con lo que queda del límite de uso (por minuto o por día, según el proveedor; no es el
# saldo de la cuenta). OpenAI, Groq y la capa compatible de Anthropic, entre otros, usan las
# x-ratelimit-*; la API propia de Anthropic, las suyas. Cloudflare y NVIDIA no lo anuncian.
CABECERAS_RESTANTES = (
    ("tokens", ("x-ratelimit-remaining-tokens", "anthropic-ratelimit-tokens-remaining")),
    ("peticiones", ("x-ratelimit-remaining-requests", "anthropic-ratelimit-requests-remaining")),
)


def restantes(cabeceras) -> str | None:
    """«12000 tokens y 48 peticiones», con lo que anuncie el proveedor; None si no anuncia nada."""
    partes = []
    for nombre, claves in CABECERAS_RESTANTES:
        for clave in claves:
            valor = (cabeceras.get(clave) or "").strip() if cabeceras else ""
            if valor.isdigit():
                partes.append(f"{valor} {nombre}")
                break
    return " y ".join(partes) or None


def _post(url: str, clave: str, cuerpo: dict, timeout: float) -> tuple:
    peticion = urllib.request.Request(
        url,
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {clave}",
            "User-Agent": "edupress-autocorrect-app",
        },
    )
    with urllib.request.urlopen(peticion, timeout=timeout) as r:
        return json.load(r), r.headers


def _segundos_de_espera(error: urllib.error.HTTPError, intento: int) -> float:
    try:
        segundos = float(error.headers.get("Retry-After", ""))
    except ValueError:
        segundos = -1.0
    if not math.isfinite(segundos) or segundos < 0:
        return 10.0 * intento
    return min(segundos, 60.0)


def _mensaje_http(codigo: int, detalle: str, url_base: str) -> str:
    if codigo in (401, 403):
        return f"El proveedor rechaza la clave (HTTP {codigo}). Revisa el secreto IA_CLAVE para {url_base}."
    if codigo == 404:
        return f"El proveedor no encuentra el modelo o la ruta (HTTP 404). Revisa IA_URL ({url_base}) e IA_MODELO."
    if codigo == 429:
        return "El proveedor ha limitado las peticiones (HTTP 429): se ha agotado la cuota gratuita o hay demasiadas seguidas. Prueba más tarde o cambia de modelo."
    return f"El proveedor respondió HTTP {codigo}: {detalle[:300]}"


def _texto(datos: dict) -> str:
    try:
        contenido = datos["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise ErrorIA(f"Respuesta sin texto: {json.dumps(datos)[:300]}") from None
    if isinstance(contenido, list):  # algunos proveedores devuelven partes
        contenido = "".join(p.get("text", "") for p in contenido if isinstance(p, dict))
    if not contenido:
        raise ErrorIA("El modelo devolvió una respuesta vacía.")
    return contenido


def pedir(url_base: str, clave: str, modelo: str, mensajes: list[dict], *,
          intentos: int = 3, timeout: float = ESPERA_MAXIMA, esperar=time.sleep) -> Respuesta:
    """Una petición de chat. Reintenta 429, 5xx, cortes de red y respuestas que no son JSON.
    Si el proveedor rechaza la temperatura o el modo JSON, repite sin ellos (no cuenta como intento)."""
    url = url_base.rstrip("/") + "/chat/completions"
    cuerpo = _cuerpo(url_base, modelo, mensajes)
    fallidos = 0
    while True:
        try:
            datos, cabeceras = _post(url, clave, cuerpo, timeout)
        except urllib.error.HTTPError as error:
            detalle = error.read().decode("utf-8", "replace")
            error.close()
            sobra = _sobrante(detalle, cuerpo) if error.code in (400, 422) else None
            if sobra:
                cuerpo = {k: v for k, v in cuerpo.items() if k != sobra}
                continue
            fallidos += 1
            if error.code in REINTENTABLES and fallidos < intentos:
                esperar(_segundos_de_espera(error, fallidos))
                continue
            raise ErrorIA(_mensaje_http(error.code, detalle, url_base)) from None
        except (OSError, http.client.HTTPException, ValueError) as error:
            # OSError incluye URLError, timeouts y cortes; ValueError, un 200 que no es JSON.
            fallidos += 1
            if fallidos < intentos:
                esperar(10.0 * fallidos)
                continue
            raise ErrorIA(f"No se pudo hablar con {url_base}: {type(error).__name__}: {error}") from None
        if not isinstance(datos, dict):
            raise ErrorIA("El proveedor devolvió una respuesta que no es un objeto JSON.")
        break

    uso = datos.get("usage") or {}
    return Respuesta(
        texto=_texto(datos),
        modelo=datos.get("model") or modelo,
        tokens_entrada=uso.get("prompt_tokens"),
        tokens_salida=uso.get("completion_tokens"),
        restantes=restantes(cabeceras),
        cortada=_motivo_de_fin(datos) in ("length", "max_tokens"),
    )


def _motivo_de_fin(datos: dict) -> str | None:
    try:
        return datos["choices"][0].get("finish_reason")
    except (KeyError, IndexError, TypeError, AttributeError):
        return None


def extraer_json(texto: str) -> dict:
    """El primer objeto JSON del texto, aunque venga con razonamiento o en un bloque de código."""
    limpio = re.sub(r"<think>.*?</think>", "", texto, flags=re.DOTALL).strip()
    inicio, fin = limpio.find("{"), limpio.rfind("}")
    if inicio == -1 or fin <= inicio:
        raise ValueError("La respuesta no contiene un objeto JSON.")
    objeto = json.loads(limpio[inicio:fin + 1])
    if not isinstance(objeto, dict):
        raise ValueError("La respuesta no es un objeto JSON.")
    return objeto
