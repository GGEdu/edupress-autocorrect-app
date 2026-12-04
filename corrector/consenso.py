"""Junta en una sola corrección las de varios agentes sobre la misma entrega.

Cada criterio recibe la mediana de los puntos que le dan los agentes; la nota es la
suma de esas medianas, como en una corrección normal. La evidencia y la justificación
de cada criterio son las del agente que más se acerca a la mediana, y el comentario
para el alumno, el del agente cuya nota total más se acerca a la de consenso.
Si los agentes discrepan mucho en un criterio, se avisa en las alertas: suele señalar
un criterio de la rúbrica que se puede leer de varias formas.
"""

import re
import unicodedata

import informe

# Hay desacuerdo cuando entre la nota más alta y la más baja de un criterio hay
# al menos esta fracción de su máximo (con un máximo de 4, dos puntos).
UMBRAL_DESACUERDO = 0.5


def mediana(valores: list[float]) -> float:
    orden = sorted(valores)
    mitad = len(orden) // 2
    if len(orden) % 2:
        return orden[mitad]
    return (orden[mitad - 1] + orden[mitad]) / 2


def _clave(nombre: str) -> str:
    """El nombre sin tildes, mayúsculas ni signos. Si no queda nada (otro alfabeto), el nombre tal cual."""
    sin_tildes = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode()
    clave = " ".join(re.sub(r"[^a-z0-9]+", " ", sin_tildes.lower()).split())
    return clave or " ".join(str(nombre).lower().split())


def emparejar(referencia: list[dict], otros: list[dict]) -> tuple[list[dict | None], list[dict]]:
    """Para cada criterio de la referencia, el del otro agente: primero por nombre y, si los dos
    listan el mismo número, por posición entre los que quedan. Cada criterio ajeno se usa una vez.
    Devuelve los emparejados (None si no hay) y los criterios del otro que no encajan con ninguno."""
    pareja: list[dict | None] = [None] * len(referencia)
    libres = list(range(len(otros)))
    for i, c in enumerate(referencia):
        clave = _clave(c["criterio"])
        for j in libres:
            if _clave(otros[j]["criterio"]) == clave:
                pareja[i] = otros[j]
                libres.remove(j)
                break
    if len(otros) == len(referencia):
        for i in range(len(referencia)):
            if pareja[i] is None and i in libres:
                pareja[i] = otros[i]
                libres.remove(i)
    return pareja, [otros[j] for j in libres]


def _alertas_agrupadas(buenos: list[tuple[str, dict]]) -> list[str]:
    """Las alertas de todos los agentes, sin repetir: cada una dice qué agentes la dieron."""
    quienes: dict[str, list[str]] = {}
    for agente, r in buenos:
        for alerta in r.get("alertas", []):
            texto = " ".join(str(alerta).split())
            if texto and agente not in quienes.setdefault(texto, []):
                quienes[texto].append(agente)
    return [f"{texto} ({', '.join(agentes)})" for texto, agentes in quienes.items()]


def combinar(base: dict, por_agente: list[tuple[str, dict]]) -> dict:
    """base: alumno y ficheros. por_agente: (agente, corrección o {"error": …}) en el orden de la práctica."""
    buenos = [(a, r) for a, r in por_agente if "error" not in r]
    fallos = [(a, r["error"]) for a, r in por_agente if "error" in r]
    resumen_agentes = [
        {"agente": a, "error": r["error"]} if "error" in r
        else {"agente": a, "nota": r["nota"], "nota_maxima": r["nota_maxima"]}
        for a, r in por_agente
    ]
    if not buenos:
        detalle = "; ".join(f"{a}: {e}" for a, e in fallos)
        return {**base, "agentes": resumen_agentes, "error": f"Ningún agente pudo corregir la entrega. {detalle}"}

    _, referencia = buenos[0]
    parejas, sobrantes = {}, []
    for agente, r in buenos:
        parejas[agente], resto = emparejar(referencia["criterios"], r["criterios"])
        if resto:
            sobrantes.append(f"El agente {agente} puntuó criterios que no tienen los demás y no cuentan: "
                             + ", ".join(f"«{c['criterio']}»" for c in resto) + ".")
    criterios, desacuerdos, incompletos = [], [], []
    for i, c in enumerate(referencia["criterios"]):
        valores = [(agente, parejas[agente][i]) for agente, _ in buenos if parejas[agente][i] is not None]
        if len(valores) < len(buenos):
            incompletos.append(c["criterio"])
        puntos = [v["puntos"] for _, v in valores]
        consenso = round(mediana(puntos), 2)
        _, cercano = min(valores, key=lambda v: abs(v[1]["puntos"] - consenso))
        criterios.append({**cercano, "criterio": c["criterio"], "maximo": c["maximo"], "puntos": consenso})
        if c["maximo"] > 0 and max(puntos) - min(puntos) >= UMBRAL_DESACUERDO * c["maximo"]:
            notas = ", ".join(f"{a} {informe.numero(v['puntos'])}" for a, v in valores)
            desacuerdos.append(f"Los agentes discrepan en «{c['criterio']}» ({notas}): revisa ese criterio.")

    nota = round(sum(c["puntos"] for c in criterios), 2)
    nota_maxima = round(sum(c["maximo"] for c in criterios), 2)
    autor, del_comentario = min(buenos, key=lambda ar: abs(ar[1]["nota"] - nota))

    alertas = desacuerdos
    alertas += [f"El agente {a} no pudo corregir: {e}" for a, e in fallos]
    if incompletos:
        alertas.append("Algún agente no puntuó estos criterios, y su consenso sale de los demás: "
                       + ", ".join(f"«{c}»" for c in incompletos) + ".")
    alertas += sobrantes
    alertas += _alertas_agrupadas(buenos)

    entrada = [r.get("tokens_entrada") for _, r in buenos]
    salida = [r.get("tokens_salida") for _, r in buenos]
    return {
        **base,
        "criterios": criterios,
        "nota": nota,
        "nota_maxima": nota_maxima,
        "comentario_alumno": del_comentario["comentario_alumno"],
        "comentario_de": autor,
        "alertas": alertas,
        "agentes": resumen_agentes,
        "skills": referencia.get("skills", []),
        "modelo": referencia.get("modelo"),
        "tokens_entrada": sum(entrada) if all(isinstance(t, int) for t in entrada) else None,
        "tokens_salida": sum(salida) if all(isinstance(t, int) for t in salida) else None,
        "restantes": buenos[-1][1].get("restantes"),
    }
