# flexo-img

**Preparación, separación de color, tramado LPI y validación técnica de archivos gráficos para fotopolímeros en flexografía.**

Proyecto para Técnicas de Procesamiento Digital de Imágenes y Prácticas Profesionalizantes — 3° Año ISFT 199.

## Objetivos del Sistema

1. **Inspección e Ingesta:** Lectura y caracterización de archivos gráficos (PDF, JPG, PNG, SVG) extrayendo dimensiones, resolución (DPI), espacio de color y naturaleza vectorial/raster.
2. **Separación de Color:** Conversión de RGB a cuatricromía (CMYK) y extracción de canales independientes en escala de grises.
3. **Tramado LPI:** Generación de tramas de semitono (halftoning) con lineatura por pulgada (LPI) configurable según el proceso de impresión.
4. **Validación de Aptitud (Fotopolímeros):** Reglas de control de calidad para producción flexográfica (cobertura total de tinta, grosor mínimo de trazos y cálculo de resolución mínima en función del LPI). Emisión de informe técnico *Apto / No apto*.

## Requisitos y Configuración

- Python 3.10+
- OpenCV / Pillow / NumPy


## Avance de febrero: tramado AM (DEMO)

El cálculo puro está en src/flexo_img/domain/halftone.py; recibe una matriz de grises, LPI, PPP de salida y ángulo, y devuelve píxeles binarios (0 tinta, 255 sin tinta). La comparación y sus límites se describen en docs/tramado-demo.md.

Para repetirla desde esta rama:

    python3.12 -m venv .venv
    .venv/bin/python -m pip install Pillow==13.0.0 pytest==9.1.1 ruff==0.16.2
    PYTHONPATH=src .venv/bin/python -m pytest -q
    .venv/bin/ruff check --select E4,E7,E9,F,I,UP,B,SIM,C4,PIE src tests scripts
    .venv/bin/ruff format --check src tests scripts
    PYTHONPATH=src .venv/bin/python scripts/demo_halftone.py

La imagen evidencia/tramado/comparacion_K_30-60LPI_DEMO.png compara 30 y 60 LPI con los demás parámetros fijos. Las salidas son DEMO, no archivos validados para una máquina.
