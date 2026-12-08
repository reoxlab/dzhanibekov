# El efecto Dzhanibekov · Reox Lab v1.1.0

Se integra el giro libre de un cuerpo rígido sobre su eje intermedio y se representa con una T. La flecha dorada indica la dirección del momento angular en el espacio. Las curvas, la orientación y los nueve vuelcos se obtienen de una misma trayectoria. Entre cruces consecutivos de la velocidad angular intermedia se miden 3,004771 s en promedio.

**Simulado con Python.** Se emplea DOP853 en SciPy para resolver las ecuaciones de Euler y la orientación por cuaterniones. Con pygame se proyecta la T, la comparativa con el eje mayor estable y la gráfica en vivo siguiendo el esqueleto maestro. FFmpeg codifica 1 350 fotogramas de 1080 × 1920 px a 30 fps y mezcla el audio para un total de 45 s exactos.

## Reproducción

Desde la raíz del proyecto, con FFmpeg y ffprobe disponibles y Montserrat instalada en `/home/rixuko/.fonts/Montserrat-Variable.ttf`:

```bash
export OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src
PY=/home/rixuko/venvs/wifi-es-luz/bin/python
nice -n 19 "$PY" -c 'import pygame, numpy, scipy, matplotlib, pytest'
nice -n 19 "$PY" -m dzhanibekov.video
nice -n 19 "$PY" -m pytest -q
nice -n 19 graphify extract . --code-only
nice -n 19 graphify cluster-only . --no-label
```

El vídeo se escribe en `out/dzhanibekov-9x16-v110.mp4`. Las pruebas de conservación se ejecutan sobre 26 001 instantes, con una separación de 1 ms. Se obtiene una deriva relativa máxima de 2,18 × 10⁻¹⁰ para el módulo del momento angular y de 4,36 × 10⁻¹⁰ para la energía. El [modelo](docs/modelo.md) especifica las condiciones iniciales y los cruces. El [texto de publicación](docs/texto-publicacion.md) queda sujeto a revisión de Francisco.

## Créditos

Referencia visual indicada para la adaptación · «The Dzhanibekov effect», @physmagic.

«Heroic Age» · Kevin MacLeod, Incompetech. Se usa un extracto del MP3 proporcionado, con ajuste de nivel y fundidos. La ficha actual del autor publica la pista bajo CC BY 4.0. [Ficha de Incompetech](https://incompetech.com/music/royalty-free/index.html?Search=Search&isrc=USUAN1100848) · [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es).
