import math

import pytest

from flexo_img.domain.halftone import tramado_am


@pytest.mark.parametrize(("gris", "esperado"), [(255, 255), (0, 0)])
@pytest.mark.parametrize("angulo", [0, 15, 45, 75])
def test_extremos_son_blanco_sin_tinta_y_negro_con_tinta(gris, esperado, angulo):
    canal = tuple(bytes([gris]) * 80 for _ in range(80))
    salida = tramado_am(canal, dpi_salida=600, lpi=30, angulo=angulo)
    assert {pixel for fila in salida for pixel in fila} == {esperado}


def _componentes_de_tinta(canal):
    alto, ancho = len(canal), len(canal[0])
    visitados = bytearray(alto * ancho)
    total = 0
    for inicio, valor in enumerate(pixel for fila in canal for pixel in fila):
        if valor != 0 or visitados[inicio]:
            continue
        total += 1
        visitados[inicio] = 1
        pendientes = [inicio]
        while pendientes:
            actual = pendientes.pop()
            y, x = divmod(actual, ancho)
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                vecino = ny * ancho + nx
                if (
                    0 <= ny < alto
                    and 0 <= nx < ancho
                    and not visitados[vecino]
                    and canal[ny][nx] == 0
                ):
                    visitados[vecino] = 1
                    pendientes.append(vecino)
    return total


def test_lineatura_mayor_produce_mas_puntos_en_el_mismo_gris_y_tamano():
    gris_medio = tuple(bytes([128]) * 600 for _ in range(600))
    treinta = tramado_am(gris_medio, dpi_salida=600, lpi=30, angulo=0)
    sesenta = tramado_am(gris_medio, dpi_salida=600, lpi=60, angulo=0)

    assert _componentes_de_tinta(treinta) == 900
    assert _componentes_de_tinta(sesenta) == 3600
    assert 600 / 30 == 20
    assert 600 / 60 == 10


def test_la_salida_conserva_tamano_es_binaria_y_determinista():
    canal = (bytes([0, 64, 128, 192, 255]),) * 4
    primera = tramado_am(canal, 600, 30, 15)
    segunda = tramado_am(canal, 600, 30, 15)

    assert len(primera) == 4
    assert all(len(fila) == 5 for fila in primera)
    assert {pixel for fila in primera for pixel in fila} <= {0, 255}
    assert primera == segunda


@pytest.mark.parametrize(
    ("canal", "dpi", "lpi", "angulo"),
    [
        (((),), 600, 30, 0),
        ((), 600, 30, 0),
        (((0, 255), (0,)), 600, 30, 0),
        (((256,),), 600, 30, 0),
        (((-1,),), 600, 30, 0),
        (((True,),), 600, 30, 0),
        (((1.5,),), 600, 30, 0),
        (((0,),), 0, 30, 0),
        (((0,),), 600, 0, 0),
        (((0,),), 600, 400, 0),
        (((0,),), math.nan, 30, 0),
        (((0,),), 600, math.inf, 0),
        (((0,),), True, 30, 0),
        (((0,),), 600, 30, 180),
        (((0,),), 600, 30, math.inf),
    ],
)
def test_rechaza_matrices_y_parametros_invalidos(canal, dpi, lpi, angulo):
    with pytest.raises(ValueError):
        tramado_am(canal, dpi, lpi, angulo)


def test_rechaza_canales_que_no_son_matrices():
    with pytest.raises(ValueError, match="matriz"):
        tramado_am("255", 600, 30)
    with pytest.raises(ValueError, match="secuencia"):
        tramado_am((123,), 600, 30)
