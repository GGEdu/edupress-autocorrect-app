"""Comprueba y ajusta la corrección que devuelve el modelo.

La nota publicada es siempre la suma de los criterios, cada uno acotado entre 0 y
su máximo. Si el modelo dio otra cifra, se avisa en las alertas. Solo pasan los campos
de esquema.json: los demás (`error`, `agentes`…) los pone el corrector, no el modelo.
"""

import math


class SalidaInvalida(Exception):
    pass


def _numero(valor: object, campo: str) -> float:
    try:
        if not isinstance(valor, bool) and isinstance(valor, (int, float)) and math.isfinite(valor):
            return float(valor)
    except OverflowError:  # un entero de cientos de cifras
        pass
    raise SalidaInvalida(f"«{campo}» no es un número válido.")


def _texto(valor: object) -> str:
    """Un emoji a medias (\\ud83d sin su pareja) es JSON válido, pero no se puede guardar en UTF-8."""
    return str(valor).encode("utf-8", "replace").decode("utf-8")


def _criterio(c: object) -> tuple[dict, bool]:
    if not isinstance(c, dict):
        raise SalidaInvalida("Un criterio no es un objeto.")
    for campo in ("criterio", "justificacion"):
        if not isinstance(c.get(campo), str) or not c[campo].strip():
            raise SalidaInvalida(f"Un criterio no trae «{campo}».")
    maximo = max(_numero(c.get("maximo"), "maximo"), 0.0)
    original = _numero(c.get("puntos"), "puntos")
    puntos = min(max(original, 0.0), maximo)
    return {"criterio": _texto(c["criterio"]), "puntos": puntos, "maximo": maximo,
            "evidencia": _texto(c.get("evidencia") or ""), "justificacion": _texto(c["justificacion"])}, puntos != original


def _alertas(brutas: object) -> list[str]:
    """Una lista de textos. Hay modelos que mandan una sola alerta como texto, o cada alerta
    como objeto ({"tipo": …, "detalle": …}): no se pierde ninguna."""
    if brutas is None:
        return []
    lista = brutas if isinstance(brutas, list) else [brutas]
    textos = (" ".join(str(v) for v in a.values()) if isinstance(a, dict) else str(a) for a in lista)
    return [_texto(t) for t in textos if t.strip()]


def normalizar(correccion: dict) -> dict:
    criterios_brutos = correccion.get("criterios")
    if not isinstance(criterios_brutos, list) or not criterios_brutos:
        raise SalidaInvalida("La corrección no trae criterios.")
    if not isinstance(correccion.get("comentario_alumno"), str):
        raise SalidaInvalida("La corrección no trae «comentario_alumno».")
    pares = [_criterio(c) for c in criterios_brutos]
    criterios = [c for c, _ in pares]
    nota = round(sum(c["puntos"] for c in criterios), 2)
    nota_maxima = round(sum(c["maximo"] for c in criterios), 2)

    alertas = _alertas(correccion.get("alertas"))
    if any(ajustado for _, ajustado in pares):
        alertas.append("Se ha ajustado algún criterio al rango entre 0 y su máximo.")
    dada = (correccion.get("nota"), correccion.get("nota_maxima"))
    if not _misma_nota(dada, (nota, nota_maxima)):
        alertas.append(
            f"El modelo dio {_corto(dada[0])} / {_corto(dada[1])}; la nota publicada es la suma de los criterios."
        )
    return {"nota": nota, "nota_maxima": nota_maxima, "criterios": criterios,
            "comentario_alumno": _texto(correccion["comentario_alumno"]), "alertas": alertas}


def _corto(valor: object) -> str:
    try:
        return _texto(valor)[:30]
    except ValueError:  # un entero de más de 4300 cifras no se puede escribir
        return "un número imposible"


def _misma_nota(dada: tuple, calculada: tuple) -> bool:
    try:
        return all(abs(float(a) - b) < 0.01 for a, b in zip(dada, calculada))
    except (TypeError, ValueError, OverflowError):
        return False
