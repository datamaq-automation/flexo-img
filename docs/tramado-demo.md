# Tramado de semitonos — avance DEMO del Issue #5

Aporte de TrainPulga con asistencia de Codex. Este cambio implementa el primer paso de febrero: recibe una matriz de grises y genera puntos binarios AM según LPI y PPP de salida. No evalúa aptitud de plancha.

## Qué mirar

Abrí evidencia/tramado/comparacion_K_30-60LPI_DEMO.png. Arriba están el canal K continuo y las dos salidas; abajo, el mismo recorte ampliado con el mismo factor. El negro representa tinta y el blanco ausencia de tinta. El mayor LPI pone más puntos, de menor tamaño, en el mismo espacio.

El insumo es el canal K DEMO de la foto de M2, copiado a tests/fixtures/foto-canal-k-demo.png. La entrada M2 original mide 128×128 píxeles en gris L y tiene metadatos de 96,012 PPP. Para esta comparación se remuestrea una sola vez a 600×600 con interpolación bilineal. A 600 PPP equivale a 25,4×25,4 mm. Esa ampliación no recupera detalle que no estaba en los 128×128 originales.

Parámetros idénticos: 600 PPP, 25,4 mm, ángulo 0°, origen de retícula igual y polaridad 0=negro/tinta, 255=blanco/sin tinta. A 30 LPI el período ocupa 20 píxeles; a 60 LPI ocupa 10 píxeles. El programa produce salidas estrictamente binarias.

En una prueba separada con un cuadrado de gris 128 de una pulgada por lado, el recuento de componentes conectados de tinta fue 900 a 30 LPI y 3600 a 60 LPI. Es la respuesta esperada para una retícula cuadrada con una celda por punto: se duplican los puntos por pulgada lineal y se cuadruplican por pulgada cuadrada. Esta cuenta no es una medición impresa.

## Capas y algoritmo

src/flexo_img/domain/halftone.py contiene el cálculo puro: no conoce archivos, Pillow ni NumPy. Agrupa píxeles en celdas AM rotadas, calcula la cobertura media de cada celda y asigna tinta a los píxeles más cercanos al centro. Devuelve una matriz de enteros 0/255. La validación de entradas y parámetros también pertenece al dominio. scripts/demo_halftone.py es una herramienta externa de demostración: Pillow lee el PNG de prueba, prepara la matriz y compone la evidencia; depende del dominio, nunca al revés.

## Reproducir

Desde la raíz de una copia de esta rama:

    python3.12 -m venv .venv
    .venv/bin/python -m pip install Pillow==13.0.0 pytest==9.1.1 ruff==0.16.2
    PYTHONPATH=src .venv/bin/python -m pytest -q
    .venv/bin/ruff check --select E4,E7,E9,F,I,UP,B,SIM,C4,PIE src tests scripts
    .venv/bin/ruff format --check src tests scripts
    PYTHONPATH=src .venv/bin/python scripts/demo_halftone.py

La demo escribe en evidencia/tramado/ y puede regenerarse allí. El informe de parámetros y mediciones está en este documento; la demo también imprime un resumen JSON por salida estándar.

## Pruebas y límites

Las pruebas unitarias comprueban blanco sin tinta, negro con tinta, salida binaria, tamaño, determinismo, entradas inválidas y respuesta de la lineatura en gris intermedio. La prueba de la demo confirma parámetros, archivos y los recuentos de 900/3600 puntos.

El algoritmo conserva cobertura media redondeada a un píxel por celda; los bordes usan la parte visible. La matriz tiene un límite de DEMO de dos millones de píxeles para acotar memoria. No modela ganancia de punto, corrección de color, ángulos de separación CMYK, exposición, plancha, tinta, sustrato o comportamiento del RIP. El ángulo 0° se eligió para hacer visible la comparación, no como especificación del taller. No hay dictamen APTO/NO APTO.

Antes de usarlo en producción, el taller debe confirmar lineaturas, resolución y formato de filmación, ángulos, polaridad de exposición, RIP y máquina; luego habrá que contrastar puntos y líneas finas en una plancha física. El límite de dos píxeles por período es una condición de representación del prototipo, no una validación industrial.


## Resultado de validación

En Ubuntu/WSL, Python 3.12.3, Pillow 13.0.0, pytest 9.1.1 y Ruff 0.16.2:

- 28 pruebas aprobadas en 2,72 s: 26 del dominio y 2 de la demo.
- Ruff check con la selección del proyecto: aprobado.
- Ruff format --check: aprobado.
- La suite previa del prototipo, test_tramar.py, también se ejecutó antes de adaptarlo: 20 pruebas aprobadas.
- El canal K copiado tiene SHA-256 cdab9d5c5fda84a3978af8c2cfded2cdc8af36bb9db52e34ee9b412308b41ef0.
- Cobertura del canal tramado: 35,7156 % a 30 LPI y 35,7122 % a 60 LPI. La diferencia pequeña refleja el redondeo de cobertura por celda; no mide tinta impresa.

Python 3.10 no se ejecutó en esta validación. El CI remoto se informará por separado cuando GitHub lo inicie. La evidencia no confirma el resultado en una máquina real.
