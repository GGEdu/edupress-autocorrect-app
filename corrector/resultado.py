"""Comprueba y ajusta la corrección que devuelve el modelo.

La nota publicada es siempre la suma de los criterios, cada uno acotado entre 0 y
su máximo. Si el modelo dio otra cifra, se avisa en las alertas.
"""

import math


class SalidaInvalida(Exception):
    pass


def _numero(valor: object, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise SalidaInvalida(f"«{campo}» no es un número válido.")
    return float(valor)


def _criterio(c: object) -> tuple[dict, bool]:
    if not isinstance(c, dict):
        raise SalidaInvalida("Un criterio no es un objeto.")
    for campo in ("criterio", "justificacion"):
        if not isinstance(c.get(campo), str) or not c[campo].strip():
            raise SalidaInvalida(f"Un criterio no trae «{campo}».")
    maximo = max(_numero(c.get("maximo"), "maximo"), 0.0)
    original = _numero(c.get("puntos"), "puntos")
    puntos = min(max(original, 0.0), maximo)
    return {**c, "puntos": puntos, "maximo": maximo, "evidencia": str(c.get("evidencia") or "")}, puntos != original


def _alertas(brutas: object) -> list[str]:
    """Una lista de textos. Hay modelos que mandan una sola alerta como texto, o cada alerta
    como objeto ({"tipo": …, "detalle": …}): no se pierde ninguna."""
    if brutas is None:
        return []
    lista = brutas if isinstance(brutas, list) else [brutas]
    textos = (" ".join(str(v) for v in a.values()) if isinstance(a, dict) else str(a) for a in lista)
    return [t for t in textos if t.strip()]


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
            f"El modelo dio {dada[0]} / {dada[1]}; la nota publicada es la suma de los criterios."
        )
    return {**correccion, "criterios": criterios, "nota": nota,
            "nota_maxima": nota_maxima, "alertas": alertas}


def _misma_nota(dada: tuple, calculada: tuple) -> bool:
    try:
        return all(abs(float(a) - b) < 0.01 for a, b in zip(dada, calculada))
    except (TypeError, ValueError):
        return False
