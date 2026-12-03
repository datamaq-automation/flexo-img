"""Regla pura de resolución efectiva para el tamaño final de impresión."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from numbers import Real

MM_POR_PULGADA = 25.4


@dataclass(frozen=True)
class ResultadoResolucion:
    ppp_efectivos: tuple[float, float]
    ppp_minimos: float
    lpi: float
    cumple: bool
    explicacion: str


def _positivo(nombre: str, valor: object) -> float:
    if isinstance(valor, bool) or not isinstance(valor, Real):
        raise ValueError(f"{nombre} debe ser numérico")
    try:
        numero = float(valor)
    except (OverflowError, TypeError, ValueError) as error:
        raise ValueError(f"{nombre} debe ser positivo y finito") from error
    if not math.isfinite(numero) or numero <= 0:
        raise ValueError(f"{nombre} debe ser positivo y finito")
    return numero


def _par_pixeles(pixeles: Sequence[int]) -> tuple[int, int]:
    if isinstance(pixeles, (str, bytes, bytearray)) or not isinstance(
        pixeles, Sequence
    ):
        raise ValueError("Se requieren las dimensiones originales en píxeles")
    if len(pixeles) != 2:
        raise ValueError("Se requieren ancho y alto originales")
    ancho, alto = pixeles
    if any(
        isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0
        for valor in (ancho, alto)
    ):
        raise ValueError("Las dimensiones originales deben ser enteros positivos")
    return ancho, alto


def _par_mm(tamano_mm: Sequence[Real]) -> tuple[float, float]:
    if isinstance(tamano_mm, (str, bytes, bytearray)) or not isinstance(
        tamano_mm, Sequence
    ):
        raise ValueError("Se requieren las dimensiones finales en milímetros")
    if len(tamano_mm) != 2:
        raise ValueError("Se requieren ancho y alto finales")
    return (
        _positivo("ancho_final_mm", tamano_mm[0]),
        _positivo("alto_final_mm", tamano_mm[1]),
    )


def evaluar_resolucion_efectiva(
    pixeles_originales: Sequence[int],
    tamano_final_mm: Sequence[Real],
    lpi: int | float,
) -> ResultadoResolucion:
    """Compara los PPP de los píxeles originales con el criterio inicial 2×LPI.

    No recibe los PPP de una exportación posterior: la resolución efectiva
    depende de los píxeles de origen y del tamaño físico final.
    """
    ancho_px, alto_px = _par_pixeles(pixeles_originales)
    ancho_mm, alto_mm = _par_mm(tamano_final_mm)
    lineatura = _positivo("lpi", lpi)
    ppp_x = ancho_px * MM_POR_PULGADA / ancho_mm
    ppp_y = alto_px * MM_POR_PULGADA / alto_mm
    minimo = 2 * lineatura
    cumple = ppp_x >= minimo and ppp_y >= minimo

    if cumple:
        explicacion = (
            f"Cumple el criterio inicial de resolución: {ppp_x:g} × {ppp_y:g} "
            f"PPP efectivos; se requieren al menos {minimo:g} PPP "
            f"(2 × {lineatura:g} LPI)."
        )
    else:
        explicacion = (
            f"No cumple el criterio inicial de resolución: el eje más bajo "
            f"tiene {min(ppp_x, ppp_y):g} PPP efectivos; se requieren al menos "
            f"{minimo:g} PPP (2 × {lineatura:g} LPI)."
        )

    return ResultadoResolucion(
        ppp_efectivos=(ppp_x, ppp_y),
        ppp_minimos=minimo,
        lpi=lineatura,
        cumple=cumple,
        explicacion=explicacion,
    )
