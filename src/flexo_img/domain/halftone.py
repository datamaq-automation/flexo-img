"""Tramado AM puro: no abre archivos ni depende de bibliotecas de imagen."""

from collections.abc import Sequence
from math import cos, floor, isfinite, radians, sin
from numbers import Real

MAX_PIXELES = 2_000_000


def _numero(nombre: str, valor: object) -> float:
    if isinstance(valor, bool) or not isinstance(valor, Real):
        raise ValueError(f"{nombre} debe ser numérico")
    try:
        resultado = float(valor)
    except (OverflowError, TypeError, ValueError) as error:
        raise ValueError(f"{nombre} debe ser finito") from error
    if not isfinite(resultado):
        raise ValueError(f"{nombre} debe ser finito")
    return resultado


def tramado_am(
    canal: Sequence[Sequence[int]],
    dpi_salida: int | float,
    lpi: int | float,
    angulo: int | float = 0,
) -> tuple[tuple[int, ...], ...]:
    """Convierte gris continuo en puntos binarios de amplitud modulada.

    La entrada usa gris 0 para cobertura completa y 255 para ausencia de tinta,
    como las vistas grises DEMO de M2. La salida usa 0=negro/tinta y
    255=blanco/sin tinta. El período de trama se calcula como dpi_salida / lpi.
    Cada celda conserva su cobertura media redondeada al píxel y asigna tinta
    primero a los píxeles más cercanos a su centro. Los bordes usan la parte
    visible de cada celda. No modela ganancia de punto ni un RIP.
    """
    dpi = _numero("dpi_salida", dpi_salida)
    lineatura = _numero("lpi", lpi)
    grados = _numero("angulo", angulo)
    if dpi <= 0 or lineatura <= 0 or dpi / lineatura < 2:
        raise ValueError("dpi_salida / lpi debe ser al menos 2")
    if not 0 <= grados < 180:
        raise ValueError("angulo debe estar en [0, 180)")
    if isinstance(canal, (str, bytes, bytearray)) or not isinstance(canal, Sequence):
        raise ValueError("canal debe ser una matriz rectangular de grises")
    if not canal:
        raise ValueError("canal no puede estar vacío")
    if any(isinstance(fila, str) or not isinstance(fila, Sequence) for fila in canal):
        raise ValueError("cada fila del canal debe ser una secuencia de píxeles")

    alto = len(canal)
    ancho = len(canal[0])
    if ancho == 0 or any(len(fila) != ancho for fila in canal):
        raise ValueError("canal debe ser una matriz rectangular no vacía")
    if ancho * alto > MAX_PIXELES:
        raise ValueError(f"canal supera el límite DEMO de {MAX_PIXELES} píxeles")
    if any(
        isinstance(valor, bool) or not isinstance(valor, int) or not 0 <= valor <= 255
        for fila in canal
        for valor in fila
    ):
        raise ValueError("cada píxel debe ser un entero entre 0 y 255")

    periodo = dpi / lineatura
    coseno = cos(radians(grados))
    seno = sin(radians(grados))
    celdas: dict[tuple[int, int], list[tuple[float, int, int, int]]] = {}
    for y, fila in enumerate(canal):
        for x, gris in enumerate(fila):
            u = ((x + 0.5) * coseno + (y + 0.5) * seno) / periodo
            v = (-(x + 0.5) * seno + (y + 0.5) * coseno) / periodo
            indice_u, indice_v = floor(u), floor(v)
            distancia = (u - indice_u - 0.5) ** 2 + (v - indice_v - 0.5) ** 2
            celdas.setdefault((indice_u, indice_v), []).append(
                (distancia, y, x, 255 - gris)
            )

    salida = [[255] * ancho for _ in range(alto)]
    for pixeles in celdas.values():
        cantidad = round(sum(pixel[3] for pixel in pixeles) / 255)
        ordenados = sorted(pixeles, key=lambda pixel: pixel[:3])
        for _, y, x, _ in ordenados[:cantidad]:
            salida[y][x] = 0
    return tuple(tuple(fila) for fila in salida)
