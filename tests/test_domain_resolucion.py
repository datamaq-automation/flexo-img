import math

import pytest

from flexo_img.domain.resolucion import evaluar_resolucion_efectiva


def test_foto_128px_a_25_4mm_cumple_60_lpi():
    resultado = evaluar_resolucion_efectiva((128, 128), (25.4, 25.4), 60)

    assert resultado.ppp_efectivos == (128, 128)
    assert resultado.ppp_minimos == 120
    assert resultado.cumple
    assert "Cumple el criterio inicial" in resultado.explicacion
    assert "128 × 128 PPP efectivos" in resultado.explicacion


def test_misma_foto_a_50_8mm_no_cumple_60_lpi():
    resultado = evaluar_resolucion_efectiva((128, 128), (50.8, 50.8), 60)

    assert resultado.ppp_efectivos == (64, 64)
    assert resultado.ppp_minimos == 120
    assert not resultado.cumple
    assert "No cumple el criterio inicial" in resultado.explicacion
    assert "64 PPP efectivos" in resultado.explicacion


def test_usa_pixeles_originales_y_no_ppp_de_exportacion():
    # La API recibe los 128 px originales; no acepta ni consulta los 600 PPP
    # de un archivo exportado o rasterizado posteriormente.
    resultado = evaluar_resolucion_efectiva((128, 128), (25.4, 25.4), 60)

    assert resultado.ppp_efectivos == (128, 128)
    assert resultado.ppp_efectivos != (600, 600)


def test_svg_vectorial_necesita_rasterizacion_separada_para_este_calculo():
    with pytest.raises(ValueError, match="dimensiones originales"):
        evaluar_resolucion_efectiva(None, (25.4, 25.4), 60)


@pytest.mark.parametrize(
    ("pixeles", "tamano_mm", "lpi"),
    [
        ((0, 128), (25.4, 25.4), 60),
        ((128, 128), (0, 25.4), 60),
        ((128, 128), (25.4, 25.4), 0),
        ((True, 128), (25.4, 25.4), 60),
        ((128, 128), (math.inf, 25.4), 60),
        ((128,), (25.4, 25.4), 60),
    ],
)
def test_rechaza_dimensiones_o_lineatura_invalidas(pixeles, tamano_mm, lpi):
    with pytest.raises(ValueError):
        evaluar_resolucion_efectiva(pixeles, tamano_mm, lpi)
