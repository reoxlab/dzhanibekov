# SPEC — dzhanibekov v1.0.0 (Reox Lab)

## Proyecto
Vídeo vertical 1080x1920, 30 fps, unos 46 segundos, del efecto Dzhanibekov
(teorema de la raqueta de tenis). Adaptación del reel de @physmagic
«The Dzhanibekov effect» (14 s en bucle), con la física real integrada:
las ecuaciones de Euler del cuerpo rígido, no vuelcos actuados a mano.

## El original (referencia, NO copiar su música ni su texto en inglés)
- Objeto en forma de T: barra larga dorada con esfera dorada en cada
  extremo, esfera central azul, y perpendicular un mango cilíndrico rosa
  con esfera blanca en la punta.
- Gira alrededor del mango rosa (su eje intermedio, omega2).
- A la derecha, fija en el espacio, una flecha dorada marcada L con una
  línea punteada dorada: el momento angular, que NUNCA se mueve.
- Lectura «omega2 = ±1,19 turns/s» y contador «flips: 0, 1, 2, 3, 4...».
- Gráfica en vivo t = 0 a 14 s, «spin (turns/s)» de -1,0 a +1,19:
  curva rosa (omega2, casi cuadrada), dorada (omega1, picos de ±1,18 en
  cada vuelco), azul (omega3, picos de unos 0,45).
- Abajo siempre visibles: ecuación «I2 omega2_punto = (I3 - I1) omega3 omega1»,
  valores «I1 = 0,51 < I2 = 0,67 < I3 = 1,18», frase sobre la inestabilidad
  del eje intermedio y la marca del autor.
- Un vuelco cada unos 3 s. Historia: en 1985 el cosmonauta Vladimir
  Dzhanibekov vio una tuerca girando en la estación espacial hacer esto.

## Física (obligatoria, con tests)
Ecuaciones de Euler sin torque, en el sistema del cuerpo:
  I1 * domega1/dt = (I2 - I3) * omega2 * omega3
  I2 * domega2/dt = (I3 - I1) * omega3 * omega1
  I3 * domega3/dt = (I1 - I2) * omega1 * omega2
Momentos de inercia (unidades arbitrarias, documentadas en docs/modelo.md):
  I1 = 0,51 ; I2 = 0,67 ; I3 = 1,18  (I1 < I2 < I3).
Condición inicial: giro alrededor del eje intermedio,
  omega2 = +1,19 vueltas/s (= 1,19 * 2pi rad/s),
  con una perturbación pequeña en omega1 y omega3 (del orden de 0,02
  vueltas/s) para sembrar la inestabilidad.
Integrar con scipy solve_ivp (método DOP853 o RK45, tolerancias 1e-10)
y la orientación con cuaterniones (q_punto = 0,5 * q (x) (0, omega_cuerpo)).
Ajustar la perturbación inicial de modo que el periodo entre vuelcos sea
de unos 3 s y omega2 oscile entre +1,19 y -1,19 vueltas/s; documentar
en docs/modelo.md la perturbación elegida y cualquier desviación respecto
al original.
Conservación a verificar con tests: el módulo del momento angular |L|
y la energía cinética de rotación se conservan (deriva relativa menor
que 1e-6 en toda la integración). Detectar los vuelcos como los cruces
por cero de omega2 y medir el periodo medio entre vuelcos.

## Estructura del vídeo (46 s, en español, todo en pantalla)
1. Portada (0-4 s): título «El efecto Dzhanibekov» y subtítulo
   «gira sobre su eje intermedio... y se voltea sola».
2. La escena (4-30 s): el objeto en T girando sobre fondo negro
   estrellado, la flecha L dorada fija a la derecha, la gráfica en vivo
   de omega1/omega2/omega3, el contador de vuelcos y la lectura de omega2.
   Se ven al menos 4 vuelcos, uno cada unos 3 s.
3. La explicación (30-40 s): los tres ejes con sus momentos de inercia
   (I1 < I2 < I3), la ecuación de Euler del eje intermedio, la historia
   de Dzhanibekov 1985 y el teorema de la raqueta: sobre el eje mayor o
   menor el giro es estable, sobre el intermedio cualquier bamboleo crece
   hasta voltear el objeto.
4. Cierre (40-46 s): frase de cierre y tarjeta de suscripción SOLO al
   final: «Ciencia y tecnología sin humo» y @reoxlab, más el crédito
   «Simulado con Python» y la música acreditada.

## Diseño y marca
- Fondo negro estrellado. Colores del objeto como el original (barra
  dorada, esferas doradas, centro azul, mango rosa, punta blanca).
- Marca Reox Lab: vino #80001E, dorado #CCA757, carbón #131315,
  tipografía Montserrat (en /home/rixuko/.fonts/Montserrat-Variable.ttf).
- TODO el texto en pantalla EN ESPAÑOL y en sistema métrico (vueltas/s,
  sin unidades imperiales). Sin voz genérica: solo texto en pantalla.
- Música de fondo: assets/heroic-age.mp3 («Heroic Age» de Kevin MacLeod,
  CC-BY 3.0, acreditada en el cierre y en el README).

## Entorno y herramientas
- Python del venv /home/rixuko/venvs/wifi-es-luz/bin/python
  (pygame 2.6.1, numpy, scipy, matplotlib disponibles; verifica con
  python -c import antes de asumir).
- Render con pygame (proyección 3D propia, como en volumen-cilindricas),
  audio mezclado con ffmpeg si hace falta.
- Trabaja con nice 19: en Magi también corren la etapa F de la escudería,
  el CFD v0.2.0 de ventilador-dentro-fuera y el coordinador de
  triangulo-arrastre. No satures la máquina.

## Entregables (todo en /home/rixuko/dzhanibekov)
- src/dzhanibekov/: fisica.py (Euler + cuaterniones), render.py
  (escena 3D y gráfica), video.py (orquestación y mezcla con música).
- tests/: pytest con tests de conservación de |L| y energía, periodo
  entre vuelcos (unos 3 s), omega2 entre ±1,19 vueltas/s, y tests de
  render/vídeo (dimensiones 1080x1920, duración, existencia del mp4).
- README.md: método, números y cómo reproducir. docs/modelo.md:
  ecuaciones, perturbación elegida, periodo medido, desviaciones.
- docs/texto-publicacion.md: texto de publicación en español
  (Instagram/Threads/Facebook/YouTube), sin publicar nada.
- Nota Obsidian en el baúl /home/reox/reoxlab/ReoxLab/Notas/
  (carpeta Proyectos/dzhanibekov/), con permisos reox:reox 664 y ACL
  user:rixuko:rw- (usa sudo -n para chown/chmod/setfacl en ese orden).
- out/dzhanibekov-v010-9x16.mp4 (1080x1920, 30 fps, unos 46 s).
- .gitignore (out/, __pycache__, .pytest_cache, graphify-out/).
- Graphify local en graphify-out/ (graphify extract . --code-only y
  graphify cluster-only . --no-label; la llave Gemini está vacía, así
  que sin etiquetar).

## Reglas duras
- TODA función con docstring en español: qué hace, parámetros, qué
  devuelve y lo no obvio. Sin excepciones, incluyendo helpers y tests.
- Todo en español y sistema métrico. Citar la herramienta en pantalla
  y en docs («Simulado con Python»).
- NO inventar números: los vuelcos y las curvas salen de la integración.
- NO usar la música del original (karaoke con derechos); solo Heroic Age.
- NO publicar nada en redes. NO tocar nada fuera de este repo.
- Al terminar: git init, remote origin
  ssh://git@192.168.1.113:2222/fpena/dzhanibekov.git, commit en dev y
  push. Verifica con git ls-remote origin dev que coincida con el HEAD.
- Copia el vídeo final a ~/workspace/reoxlab/ NO: el vídeo final queda
  en out/ y el coordinador lo copiará al workspace; tú solo déjalo en out/.
