# PPP efectivos al tamaño de impresión — avance DEMO del Issue #6

Aporte de TrainPulga con asistencia de Codex. Este avance evalúa solo el criterio inicial de resolución: resolución efectiva de los píxeles de origen >= 2 × LPI. No emite un dictamen final de aptitud de plancha.

La regla pura está en src/flexo_img/domain/resolucion.py. Calcula cada eje como píxeles originales × 25,4 / tamaño final en milímetros y compara ambos con 2 × LPI. El resultado indica si se cumple este criterio y explica los valores. No lee imágenes ni depende de Pillow/NumPy. Los 600 PPP de una exportación no son una entrada de la función y no pueden sustituir los píxeles originales.

## Ejemplo verificable

Misma foto raster original de 128 × 128 píxeles; LPI = 60; referencia inicial = 120 PPP por eje.

| Tamaño final | PPP efectivos X × Y | Criterio de resolución | Explicación |
| --- | ---: | --- | --- |
| 25,4 × 25,4 mm | 128 × 128 | Cumple | 128 PPP >= 120 PPP requeridos |
| 50,8 × 50,8 mm | 64 × 64 | No cumple | 64 PPP < 120 PPP requeridos |

Cambiar el tamaño físico duplica la longitud de impresión y reduce a la mitad los PPP efectivos. Guardar después la imagen en un archivo de salida con etiqueta 600 PPP no recupera los píxeles que faltan.

## Original vectorial SVG y rasterización

Un SVG original es vectorial: no tiene dimensiones originales en píxeles ni PPP efectivos intrínsecos para esta regla. No debe rellenarse el campo de píxeles originales con el tamaño elegido para rasterizarlo. Si se crea una copia rasterizada, se registran por separado el SVG original (vectorial) y los píxeles/PPP elegidos para esa copia; la regla se calcula sobre la copia y su tamaño final, identificándola como rasterizada. Los PPP de esa conversión describen la copia, no cambian la naturaleza ni la resolución intrínseca del SVG.

## Qué falta del Issue #6

- Cobertura total de tinta CMYK (TAC): medir la suma C+M+Y+K por píxel y configurar el máximo según sustrato/máquina. El 300 % del Issue es referencia inicial, no umbral confirmado por el taller.
- Punto mínimo imprimible: los 2–3 % indicados son una referencia pedagógica; falta acordar el umbral y comprobar qué puntos sobreviven en la plancha.
- Grosor y continuidad de líneas: anotar regiones de prueba y confirmar límites con el taller.
- Validar ICC, RIP, resolución/formato de salida, exposición, máquina, tinta, plancha y sustrato con parámetros y una prueba física.

Aunque este ejemplo cumple la regla de 2 × LPI, eso no certifica la producción. La aptitud global queda pendiente del taller.


## Validación ejecutada

En Ubuntu/WSL con Python 3.12.3, pytest 9.1.1 y Ruff 0.16.2:

- 10 pruebas nuevas aprobadas en 0,02 s. Incluyen los casos 128 PPP (cumple) y 64 PPP (no cumple), dimensiones inválidas y la separación entre un vector SVG y una imagen raster.
- Ruff check con las reglas del proyecto: aprobado.
- Ruff format --check: aprobado.
- El prototipo anterior de evaluación también se ejecutó antes de reutilizar su fórmula: 20 pruebas aprobadas.

El proyecto declara soporte desde Python 3.10, pero no había un intérprete 3.10 disponible en WSL o Windows para repetir esta validación. La prueba es local; no afirma que CI haya pasado.

La fórmula 2×LPI es una referencia inicial del Issue #6. Cumplirla solo informa la resolución; no decide si una plancha es APTO para producción.
