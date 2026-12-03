"""Genera una comparación DEMO del canal K a dos lineaturas."""

import argparse
import hashlib
import json
from collections.abc import Sequence
from pathlib import Path

from PIL import Image, ImageDraw

from flexo_img.domain.halftone import tramado_am

ROOT = Path(__file__).resolve().parents[1]
ENTRADA_DEMO = ROOT / "tests/fixtures/foto-canal-k-demo.png"
PPP = 600
LPI_VALORES = (30, 60)
ANGULO = 0
TAMANO = (600, 600)


def _matriz(imagen: Image.Image) -> tuple[bytes, ...]:
    datos = imagen.tobytes()
    ancho, alto = imagen.size
    return tuple(datos[y * ancho : (y + 1) * ancho] for y in range(alto))


def _imagen_binaria(matriz: Sequence[Sequence[int]]) -> Image.Image:
    alto, ancho = len(matriz), len(matriz[0])
    datos = bytes(pixel for fila in matriz for pixel in fila)
    return Image.frombytes("L", (ancho, alto), datos).convert("1")


def _contar_componentes_tinta(matriz: Sequence[Sequence[int]]) -> int:
    alto, ancho = len(matriz), len(matriz[0])
    visitados = bytearray(alto * ancho)
    total = 0
    for inicio in range(alto * ancho):
        y, x = divmod(inicio, ancho)
        if matriz[y][x] != 0 or visitados[inicio]:
            continue
        total += 1
        visitados[inicio] = 1
        pendientes = [inicio]
        while pendientes:
            actual = pendientes.pop()
            cy, cx = divmod(actual, ancho)
            for ny, nx in (
                (cy - 1, cx),
                (cy + 1, cx),
                (cy, cx - 1),
                (cy, cx + 1),
            ):
                if 0 <= ny < alto and 0 <= nx < ancho:
                    vecino = ny * ancho + nx
                    if not visitados[vecino] and matriz[ny][nx] == 0:
                        visitados[vecino] = 1
                        pendientes.append(vecino)
    return total


def generar_demo(
    entrada: Path = ENTRADA_DEMO, salida: Path = ROOT / "evidencia/tramado"
) -> dict:
    """Procesa una vez el mismo canal y escribe salidas y comparación DEMO."""
    entrada = Path(entrada).resolve()
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    with Image.open(entrada) as original:
        dpi_original = original.info.get("dpi")
        modo_original = original.mode
        original = original.convert("L")
        tamano_original = original.size
        continuo = original.resize(TAMANO, Image.Resampling.BILINEAR)
    continuo.save(salida / "entrada_K_DEMO.png", dpi=(PPP, PPP))
    matriz_continua = _matriz(continuo)

    imagenes = [continuo]
    resultados = []
    for lpi in LPI_VALORES:
        matriz_tramada = tramado_am(
            matriz_continua, dpi_salida=PPP, lpi=lpi, angulo=ANGULO
        )
        imagen = _imagen_binaria(matriz_tramada)
        imagen.save(salida / f"tramado_{lpi}LPI_DEMO.png", dpi=(PPP, PPP))
        imagenes.append(imagen.convert("L"))
        tinta_pct = (
            100
            * sum(pixel == 0 for fila in matriz_tramada for pixel in fila)
            / (TAMANO[0] * TAMANO[1])
        )
        resultados.append(
            {
                "lpi": lpi,
                "periodo_px": PPP / lpi,
                "tinta_pct": round(tinta_pct, 4),
            }
        )

    panel = Image.new("RGB", (1800, 1110), "white")
    dibujo = ImageDraw.Draw(panel)
    dibujo.text(
        (12, 10),
        "DEMO - mismo canal K, 600 PPP, 25.4 mm, angulo 0 grados, negro=tinta",
        fill="black",
    )
    titulos = (
        "Gris continuo",
        "AM 30 LPI - periodo 20 px",
        "AM 60 LPI - periodo 10 px",
    )
    for columna, (imagen, titulo) in enumerate(zip(imagenes, titulos, strict=True)):
        x = columna * 600
        dibujo.text((x + 12, 40), titulo, fill="black")
        panel.paste(imagen.convert("RGB"), (x, 65))
        dibujo.text(
            (x + 12, 680),
            "Mismo recorte (180,180)-(300,300), ampliado 3x",
            fill="black",
        )
        recorte = imagen.crop((180, 180, 300, 300)).resize(
            (360, 360), Image.Resampling.NEAREST
        )
        panel.paste(recorte.convert("RGB"), (x + 120, 710))
    comparacion = salida / "comparacion_K_30-60LPI_DEMO.png"
    panel.save(comparacion)

    gris_medio = tuple(bytes([128]) * PPP for _ in range(PPP))
    puntos_intermedios = {}
    for lpi in LPI_VALORES:
        tramado = tramado_am(gris_medio, PPP, lpi, ANGULO)
        puntos_intermedios[str(lpi)] = _contar_componentes_tinta(tramado)

    resumen = {
        "estado": "DEMO",
        "entrada": {
            "archivo": str(entrada.relative_to(ROOT))
            if entrada.is_relative_to(ROOT)
            else entrada.name,
            "sha256": hashlib.sha256(entrada.read_bytes()).hexdigest(),
            "tamano_original_px": list(tamano_original),
            "modo_original": modo_original,
            "dpi_original": list(dpi_original) if dpi_original else None,
        },
        "preparacion": {
            "tamano_salida_px": list(TAMANO),
            "dpi_salida": PPP,
            "tamano_fisico_mm": [25.4, 25.4],
            "interpolacion_previa": "bilineal, aplicada una sola vez antes de comparar",
        },
        "tramado": {
            "algoritmo": "AM por celdas rotadas, selección radial de píxeles",
            "lpi": list(LPI_VALORES),
            "periodo_px": [PPP / lpi for lpi in LPI_VALORES],
            "angulo_grados": ANGULO,
            "polaridad": "0=negro/tinta; 255=blanco/sin tinta",
            "cobertura_tramada_pct": resultados,
        },
        "control_gris_intermedio": {
            "gris_entrada": 128,
            "tamano_px": [PPP, PPP],
            "angulo_grados": ANGULO,
            "componentes_de_tinta": puntos_intermedios,
            "puntos_por_pulgada_cuadrada_esperados": {"30": 900, "60": 3600},
        },
        "comparacion": comparacion.name,
        "limitaciones": [
            "El canal original mide 128x128 px; la ampliación bilineal no agrega detalle.",
            "El ángulo 0 grados y la polaridad digital son parámetros de DEMO, no del RIP.",
            "No se simulan ganancia de punto, exposición, plancha, tinta ni sustrato.",
            "No es una evaluación de aptitud para producción.",
        ],
    }
    return resumen


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=ENTRADA_DEMO)
    parser.add_argument("--salida", type=Path, default=ROOT / "evidencia/tramado")
    args = parser.parse_args()
    resultado = generar_demo(args.entrada, args.salida)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
