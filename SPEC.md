# SPEC — Dzhanibekov v1.1.0 (RE-RENDER, esqueleto maestro)

## Contexto

Re-render de `dzhanibekov` v1.0.0 a v1.1.0. La v1.0.0 NO cumple
el esqueleto maestro (guía de marca §2.3): dura 46 s, abre con
portada estática de 4 s («El efecto Dzhanibekov»), no tiene
fragmento de código a mitad del vídeo y la tarjeta de suscripción
aparece ya en t≈40 s (6 s antes del final). La física y los
números medidos NO cambian. El texto de publicación se conserva
tal cual. **Agendado mar 22 dic 2026 19:00 CST en las 5 redes.**

Repo: `/home/rixuko/dzhanibekov` (rama `dev`, remoto `origin`
Gitea `fpena/dzhanibekov`). Entorno Magi: el venv del proyecto
según README (scipy, pytest). Música: la del proyecto
(«Heroic Age» de Kevin MacLeod, CC-BY 3.0 — verificar en el repo).
Logo v2: `/home/rixuko/logotipo-horizontal-v2-blanco.png`.

## PROHIBIDO re-correr la simulación

La integración de las ecuaciones de Euler YA está medida
(|L| y energía conservados con deriva < 1e-6, periodo entre
vuelcos ~3 s). **NO se recalcula nada.** El re-render es SOLO un
re-corte del vídeo a partir de la integración que ya existe.

## Entrega

- Vídeo: `out/dzhanibekov-9x16-v110.mp4`, **45,0 s exactos**,
  1080×1920, 30 fps, h264, **con pista de audio real**
  (música CC0, sin voz genérica, sin narración).
- Español en pantalla, unidades SI (vueltas/s), **una cifra por
  plano**.
- Sin leyenda de crédito al autor original en el vídeo (tampoco
  «la marca del autor» del original).
- Toda función nueva o tocada lleva comentario/docstring en español.
- Tests en verde (pytest del proyecto).
- Commit en `dev` + push a `origin/dev`. Informe con HEAD, tests,
  md5 del vídeo y números medidos. Actualizar la estructura del
  `SPEC.md` al esqueleto maestro.

## Esqueleto maestro (45 s, guía §2.3)

Capas fijas: logo v2 (gráfico, no solo texto) en cabecera desde el
fotograma 0 junto a `REOX LAB`; pastilla «Simulado con Python»
bajo la cabecera (y ≈ 130–200); simulación a cuadro completo 9:16;
música CC0; zonas seguras libres.

1. **0–3 s — Gancho:** el objeto en T YA girando y volteándose
   desde el fotograma 0 (giro sobre el eje intermedio, con la
   flecha L dorada fija), con la pregunta en grande encima
   (1 línea): «¿Por qué se voltea sola?». Cero código. Nada de
   portada estática de 4 s.
2. **3–10 s — Referencia:** se señalan el objeto en T, su eje
   intermedio (el mango rosa, ω₂) y la flecha L fija en el
   espacio; la condición que se va a variar es el eje de giro.
3. **10–20 s — Cambio:** el giro sobre el eje intermedio con la
   gráfica en vivo de ω₁/ω₂/ω₃ y el contador de vuelcos; se ven
   los primeros vuelcos (uno cada ~3 s).
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   FIJO de 1–6 líneas clave del código real, letra grande, sin
   recortar. Usar líneas reales de `src/dzhanibekov/fisica.py`
   (las ecuaciones de Euler, p. ej.
   `I2 * domega2/dt = (I3 - I1) * omega3 * omega1`).
   El archivo completo queda en el repo y enlazado en la descripción.
5. **24–36 s — Contraste:** el giro sobre el eje intermedio
   (inestable, se voltea) frente al giro sobre el eje mayor o
   menor (estable, no se voltea), misma escala; la gráfica muestra
   ω₂ oscilando entre +1,19 y −1,19 vueltas/s.
6. **36–42 s — Veredicto:** se responde la pregunta inicial:
   «El cuerpo se voltea. L conserva su dirección.» El giro sobre
   el eje intermedio es inestable: cualquier bamboleo crece hasta
   voltear el objeto (teorema de la raqueta; Dzhanibekov, 1985).
   Cifra: I₁ = 0,51 < I₂ = 0,67 < I₃ = 1,18.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E`, «¡Suscríbete!» en dorado, lema «Ciencia y tecnología
   sin humo» en blanco, `@reoxlab` en dorado. Solo al final
   (la v1.0.0 la mostraba desde t≈40: ahora solo 42–45 s).

## Números (NO cambian)

- I₁ = 0,51 ; I₂ = 0,67 ; I₃ = 1,18 (I₁ < I₂ < I₃).
- ω₂ = ±1,19 vueltas/s; un vuelco cada ~3 s (al menos 4 vuelcos
  visibles en el vídeo).
- Ecuaciones de Euler sin torque; |L| y energía cinética de
  rotación conservados (deriva relativa < 1e-6).

## Qué quitar respecto a v1.0.0

- La portada estática de 0–4 s.
- La duración 46 s (ahora 45,0 s exactos).
- La tarjeta de suscripción visible desde t≈40 s.
- Cualquier marca o mención visible al autor original.

## Render

Reutilizar `src/dzhanibekov/render.py` y `video.py` adaptando
duraciones y escenas al esqueleto de arriba (la física no cambia).
Añadir/actualizar tests: duración 45,0 s; 1080×1920; 30 fps;
pista de audio presente; primer fotograma con simulación en
movimiento (no portada); tarjeta final solo en los últimos 3 s.

## Verificación antes de entregar

- `ffprobe`: 1080×1920, 30 fps, 45,0 s, pista de audio presente.
- Fotogramas leídos: t≈0 (gancho en movimiento), t≈22 (núcleo
  técnico), t≈39 (veredicto), t≈43,5 (tarjeta).
- `md5sum` del vídeo anotado en el informe.
- `git log --oneline -3` y `git status` limpio tras el push;
  HEAD = origin/dev.
- Crons (SOLO tras verificar): actualizar la ruta del vídeo en sus
  3 crons (IG/Threads, FB/YT, X).
