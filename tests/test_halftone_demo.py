import hashlib

from PIL import Image

from scripts.demo_halftone import ENTRADA_DEMO, generar_demo


def test_demo_reproducible_registra_dos_lpi_y_salidas_binarias(tmp_path):
    informe = generar_demo(ENTRADA_DEMO, tmp_path)

    assert informe["estado"] == "DEMO"
    assert informe["entrada"]["archivo"] == "tests/fixtures/foto-canal-k-demo.png"
    assert informe["preparacion"]["tamano_salida_px"] == [600, 600]
    assert informe["preparacion"]["dpi_salida"] == 600
    assert informe["preparacion"]["tamano_fisico_mm"] == [25.4, 25.4]
    assert informe["tramado"]["lpi"] == [30, 60]
    assert informe["tramado"]["periodo_px"] == [20, 10]
    assert informe["tramado"]["angulo_grados"] == 0
    assert informe["tramado"]["polaridad"] == "0=negro/tinta; 255=blanco/sin tinta"
    assert informe["control_gris_intermedio"]["componentes_de_tinta"] == {
        "30": 900,
        "60": 3600,
    }
    assert (tmp_path / "comparacion_K_30-60LPI_DEMO.png").is_file()

    for nombre in ("tramado_30LPI_DEMO.png", "tramado_60LPI_DEMO.png"):
        with Image.open(tmp_path / nombre) as salida:
            assert salida.size == (600, 600)
            assert salida.mode == "1"
            assert all(abs(ppp - 600) < 1 for ppp in salida.info["dpi"])
            assert set(salida.convert("L").tobytes()) <= {0, 255}


def test_entrada_m2_es_el_mismo_canal_k_de_128_pixeles():
    with Image.open(ENTRADA_DEMO) as entrada:
        assert entrada.mode == "L"
        assert entrada.size == (128, 128)
    assert hashlib.sha256(ENTRADA_DEMO.read_bytes()).hexdigest() == (
        "cdab9d5c5fda84a3978af8c2cfded2cdc8af36bb9db52e34ee9b412308b41ef0"
    )
