"""Composición vertical y proyección ortográfica del cuerpo rígido para v1.1.0."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import pygame

ANCHO, ALTO = 1080, 1920
MARGEN_X = 56
DORADO = (204, 167, 87)
ROSA = (250, 130, 170)
AZUL = (116, 179, 255)
BLANCO = (247, 243, 239)
SUAVE = (194, 186, 195)
VINO = (128, 0, 30)
CARBON = (19, 19, 21)
FONDO_PASTILLA = (30, 29, 34)
LINEA_SEPARADOR = (52, 47, 49)
LEMA = "Ciencia y tecnología sin humo"

RAIZ = Path(__file__).resolve().parents[2]
FUENTE = Path("/home/rixuko/.fonts/Montserrat-Variable.ttf")
FUENTE_GRIEGO = Path("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf")
FUENTE_MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
LOGO_LOCAL = RAIZ / "assets/logotipo-horizontal-v2-blanco.png"
LOGO_SISTEMA = Path("/home/rixuko/logotipo-horizontal-v2-blanco.png")

# La segunda coordenada del cuerpo apunta casi hacia arriba en la imagen.
CAMARA = np.array([[1., 0., 0.], [0., .86, -.51], [0., .51, .86]])
CAMARA[1:] /= np.linalg.norm(CAMARA[1])
PUNTOS = np.array([[-1.55, 0, 0], [1.55, 0, 0], [0, 0, 0], [0, 1.35, 0]])
CENTRO = np.array([490, 638])
ESCALA = np.array([179, -179])


@lru_cache(maxsize=32)
def fuente(tamano, negrita=True, mono=False):
    """Devuelve la fuente Montserrat o monoespaciada de tamano (px) y peso dados."""
    if mono and FUENTE_MONO.is_file():
        return pygame.font.Font(FUENTE_MONO, tamano)
    ruta = FUENTE if FUENTE.is_file() else None
    tipografia = pygame.font.Font(ruta, tamano)
    if not mono:
        tipografia.set_bold(negrita)
    return tipografia


@lru_cache(maxsize=32)
def fuente_griego(tamano):
    """Devuelve la fuente de respaldo para símbolos griegos como ω en tamano (px)."""
    ruta = FUENTE_GRIEGO if FUENTE_GRIEGO.is_file() else Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    return pygame.font.Font(ruta if ruta.is_file() else None, tamano)


def _dividir_glifo(contenido):
    """Divide contenido en tramos contiguos según requieran fuente de respaldo griega."""
    tramos = []
    actual = []
    es_griego = None
    for ch in contenido:
        marca = ch == "ω"
        if marca != es_griego and actual:
            tramos.append(("".join(actual), es_griego))
            actual = []
        actual.append(ch)
        es_griego = marca
    if actual:
        tramos.append(("".join(actual), es_griego))
    return tramos


@lru_cache(maxsize=512)
def rotulo(contenido, tamano, color, negrita=True, mono=False):
    """Devuelve la superficie del contenido con tamano (px), color RGB y peso dados."""
    if mono or "ω" not in contenido:
        return fuente(tamano, negrita, mono=mono).render(contenido, True, color)
    base = fuente(tamano, negrita)
    respaldo = fuente_griego(tamano)
    ascent_base = base.get_ascent()
    ascent_resp = respaldo.get_ascent()
    piezas = []
    ancho_total = 0
    ascent_max = max(ascent_base, ascent_resp)
    descent_max = max(abs(base.get_descent()), abs(respaldo.get_descent()))
    for tramo, usar_resp in _dividir_glifo(contenido):
        tip = respaldo if usar_resp else base
        sup = tip.render(tramo, True, color)
        piezas.append((sup, ascent_max - (ascent_resp if usar_resp else ascent_base)))
        ancho_total += sup.get_width()
    alto_total = max(1, ascent_max + descent_max, *(sup.get_height() + dy for sup, dy in piezas))
    lienzo = pygame.Surface((max(1, ancho_total), alto_total), pygame.SRCALPHA)
    x = 0
    for sup, dy in piezas:
        lienzo.blit(sup, (x, dy))
        x += sup.get_width()
    return lienzo


def texto(lienzo, contenido, x, y, tamano, color=BLANCO, negrita=True, mono=False):
    """Dibuja contenido en lienzo desde (x, y) en píxeles y devuelve el ancho en px."""
    superficie = rotulo(contenido, tamano, color, negrita, mono=mono)
    lienzo.blit(superficie, (x, y))
    return superficie.get_width()


def texto_centrado(lienzo, contenido, cx, y, tamano, color=BLANCO, negrita=True,
                   ancho_max=None, interlineado=1.25):
    """Dibuja contenido centrado en cx desde y, con ajuste de línea opcional."""
    tipografia = fuente(tamano, negrita)
    if ancho_max is None:
        lineas = contenido.split("\n")
    else:
        lineas = []
        for parrafo in contenido.split("\n"):
            actual = ""
            for palabra in parrafo.split():
                prueba = f"{actual} {palabra}".strip()
                if tipografia.size(prueba)[0] <= ancho_max:
                    actual = prueba
                else:
                    if actual:
                        lineas.append(actual)
                    actual = palabra
            if actual:
                lineas.append(actual)
    yy = y
    for linea in lineas:
        superficie = rotulo(linea, tamano, color, negrita)
        lienzo.blit(superficie, (cx - superficie.get_width() // 2, yy))
        yy += int(tamano * interlineado)
    return yy


def texto_envuelto(lienzo, contenido, x, y, tamano, color=BLANCO, negrita=True,
                   ancho_max=900, interlineado=1.28):
    """Dibuja contenido alineado a la izquierda en (x, y) ajustado a ancho_max px."""
    tipografia = fuente(tamano, negrita)
    yy = y
    for parrafo in contenido.split("\n"):
        actual = ""
        for palabra in parrafo.split():
            prueba = f"{actual} {palabra}".strip()
            if tipografia.size(prueba)[0] <= ancho_max:
                actual = prueba
            else:
                if actual:
                    texto(lienzo, actual, x, yy, tamano, color, negrita)
                    yy += int(tamano * interlineado)
                actual = palabra
        if actual:
            texto(lienzo, actual, x, yy, tamano, color, negrita)
            yy += int(tamano * interlineado)
    return yy


@lru_cache(maxsize=4)
def preparar_logo(alto_obj=72):
    """Carga, recorta y escala el logotipo horizontal v2 reforzando el icono R."""
    ruta = LOGO_LOCAL if LOGO_LOCAL.is_file() else LOGO_SISTEMA
    crudo = pygame.image.load(str(ruta))
    alfa = pygame.surfarray.array_alpha(crudo)
    xs, ys = np.where(alfa > 10)
    recorte = crudo.subsurface((
        int(xs.min()), int(ys.min()),
        int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1),
    ))
    ancho_obj = round(recorte.get_width() * alto_obj / recorte.get_height())
    escalado = pygame.transform.smoothscale(recorte, (ancho_obj, alto_obj))
    # Refuerza la opacidad del circuito R (primer 22 % del ancho) tras escalar.
    alfa_esc = pygame.surfarray.pixels_alpha(escalado)
    limite_r = round(ancho_obj * 0.22)
    alfa_esc[:limite_r, :] = np.clip(
        alfa_esc[:limite_r, :].astype(np.int32) * 3, 0, 255
    ).astype(np.uint8)
    del alfa_esc
    return escalado


def cabecera(lienzo, etiqueta_derecha=None):
    """Dibuja el logo v2, la pastilla «Simulado con Python» y el separador superior."""
    lienzo.blit(preparar_logo(72), (MARGEN_X, 44))
    etiqueta = rotulo("Simulado con Python", 24, BLANCO, True)
    ancho_p = etiqueta.get_width() + 44
    alto_p = 46
    y_p = 132
    pygame.draw.rect(lienzo, FONDO_PASTILLA, (MARGEN_X, y_p, ancho_p, alto_p),
                     border_radius=alto_p // 2)
    pygame.draw.rect(lienzo, DORADO, (MARGEN_X, y_p, ancho_p, alto_p),
                     2, border_radius=alto_p // 2)
    lienzo.blit(etiqueta, (MARGEN_X + 22, y_p + (alto_p - etiqueta.get_height()) // 2))
    if etiqueta_derecha:
        rot = rotulo(etiqueta_derecha, 26, DORADO, True)
        lienzo.blit(rot, (ANCHO - MARGEN_X - rot.get_width(), y_p + 7))
    pygame.draw.line(lienzo, LINEA_SEPARADOR, (MARGEN_X, 198), (ANCHO - MARGEN_X, 198), 2)


def barra_progreso(lienzo, fraccion, y=1660, color=DORADO):
    """Dibuja la barra de avance por encima de la zona segura inferior."""
    ancho_total = ANCHO - 2 * MARGEN_X
    pygame.draw.rect(lienzo, (46, 46, 52), (MARGEN_X, y, ancho_total, 10), border_radius=5)
    ancho = int(ancho_total * max(0.0, min(1.0, fraccion)))
    if ancho > 0:
        pygame.draw.rect(lienzo, color, (MARGEN_X, y, ancho, 10), border_radius=5)


def fondo():
    """Devuelve un cielo opaco de 1080 × 1920 px, con estrellas reproducibles."""
    superficie = pygame.Surface((ANCHO, ALTO))
    superficie.fill((8, 7, 12))
    dados = np.random.default_rng(117)
    for x, y, luz in dados.integers([0, 0, 26], [ANCHO, ALTO, 118], (430, 3)):
        pygame.draw.circle(superficie, (luz, luz, min(luz + 15, 255)), (x, y), 1 + (luz > 102))
    return superficie


@lru_cache(maxsize=16)
def esfera(radio, color):
    """Devuelve una esfera sombreada de radio en píxeles y color base RGB."""
    y, x = np.mgrid[-radio:radio+1, -radio:radio+1] / radio
    distancia = x*x + y*y
    z = np.sqrt(np.maximum(0, 1 - distancia))
    luz = np.maximum(0, -.42*x - .5*y + .76*z)
    brillo = np.maximum(0, -.27*x - .32*y + .91*z) ** 35
    rgb = np.array(color) * (.24 + .76*luz[..., None]) + 88*brillo[..., None]
    capa = pygame.Surface(x.shape, pygame.SRCALPHA)
    pygame.surfarray.blit_array(capa, np.swapaxes(np.clip(rgb, 0, 255), 0, 1))
    alfa = pygame.surfarray.pixels_alpha(capa)
    alfa[:] = (255*np.clip((1 - np.sqrt(distancia))*radio, 0, 1)).T
    del alfa
    return capa


def objeto(lienzo, matriz, centro=CENTRO, escala=ESCALA):
    """Dibuja la T en lienzo según matriz, centro y escala dados. Devuelve None."""
    centro_arr = np.asarray(centro)
    escala_arr = np.asarray(escala)
    factor = abs(float(escala_arr[0])) / abs(float(ESCALA[0]))
    radios_esf = tuple(max(8, round(r * factor)) for r in (49, 49, 56, 38))
    radios_cil = tuple(max(4, round(r * factor)) for r in (17, 17, 19))
    desfase = max(1, round(4 * factor))

    puntos = (CAMARA @ matriz @ PUNTOS.T).T
    piezas = [(p[2], p, p, radio, color) for p, radio, color in
              zip(puntos, radios_esf, (DORADO, DORADO, AZUL, BLANCO))]
    for extremo, radio, color in zip((0, 1, 3), radios_cil, (DORADO, DORADO, ROSA)):
        muestras = np.linspace(puntos[2], puntos[extremo], 19)
        piezas.extend(((a[2]+b[2])/2, a, b, radio, color) for a, b in zip(muestras[:-1], muestras[1:]))
    for _, a, b, radio, color in sorted(piezas, key=lambda pieza: pieza[0]):
        xy = centro_arr + escala_arr*a[:2]
        if a is b:
            lienzo.blit(esfera(radio, color), xy - radio)
        else:
            extremo = centro_arr + escala_arr*b[:2]
            oscuro = tuple(int(c*.58) for c in color)
            pygame.draw.line(lienzo, oscuro, xy, extremo, 2*radio)
            pygame.draw.circle(lienzo, oscuro, xy, radio)
            pygame.draw.circle(lienzo, oscuro, extremo, radio)
            pygame.draw.line(lienzo, color, xy + (0, -desfase), extremo + (0, -desfase), radio)


def vector_fijo(lienzo, momento, base=(905, 733), longitud=216):
    """Dibuja en lienzo el vector espacial momento con origen gráfico en base."""
    direccion = (CAMARA @ momento)[:2] * (1, -1)
    direccion /= np.linalg.norm(direccion)
    origen = np.array(base, dtype=float)
    punta = origen + longitud*direccion
    normal = np.array([-direccion[1], direccion[0]])
    for paso in range(-210, 0, 23):
        pygame.draw.line(lienzo, DORADO, origen + paso*direccion, origen + (paso+9)*direccion, 3)
    pygame.draw.line(lienzo, DORADO, origen, punta, 5)
    pygame.draw.polygon(lienzo, DORADO, [punta, punta-25*direccion+12*normal, punta-25*direccion-12*normal])
    texto(lienzo, "L", int(punta[0]+22), int(punta[1]-22), 42, DORADO, True)


def grafica(lienzo, tiempos, velocidades, indice, top=1006):
    """Dibuja las velocidades (vueltas/s) hasta indice en una ventana de 14 s."""
    x, y, ancho, alto = 132, top + 114, 849, 310
    pygame.draw.rect(lienzo, CARBON, (55, top, 970, 490), border_radius=22)
    pygame.draw.rect(lienzo, (46, 42, 52), (55, top, 970, 490), 2, border_radius=22)
    for etiqueta, color, xx in zip(("ω₁", "ω₂", "ω₃"), (DORADO, ROSA, AZUL), (700, 795, 890)):
        texto(lienzo, etiqueta, xx, top + 27, 34, color, True)
    texto(lienzo, "Giro (vueltas/s)", 83, top + 29, 32, BLANCO, True)
    inicio = max(0, int(np.ceil(tiempos[indice]-14)))
    primero = np.searchsorted(tiempos, inicio)
    for valor in (-1.2, -.6, 0, .6, 1.2):
        yy = y + alto*(1.25-valor)/2.5
        pygame.draw.line(lienzo, (62, 55, 67), (x, yy), (x+ancho, yy), 1)
        texto(lienzo, f"{valor:g}".replace(".", ","), 70, yy-13, 22, SUAVE)
    for paso in range(0, 15, 2):
        xx = x + ancho*paso/14
        pygame.draw.line(lienzo, (49, 44, 53), (xx, y), (xx, y+alto))
        texto(lienzo, str(inicio+paso), xx-10, y+alto+12, 22, SUAVE)
    texto(lienzo, "s", 993, y+alto+12, 22, SUAVE)
    xs = x + ancho*(tiempos[primero:indice+1]-inicio)/14
    for curva, color in zip(velocidades, (DORADO, ROSA, AZUL)):
        ys = y + alto*(1.25-curva[primero:indice+1])/2.5
        if len(xs) > 1:
            pygame.draw.lines(lienzo, color, False, np.column_stack((xs, ys)), 4)
        pygame.draw.circle(lienzo, color, (xs[-1], ys[-1]), 6)


def tarjeta_final(lienzo):
    """Dibuja la tarjeta final de 3 s sobre fondo vino #80001E sin mención externa."""
    lienzo.fill(VINO)
    lienzo.blit(preparar_logo(72), (MARGEN_X, 48))
    texto_centrado(lienzo, "¡Suscríbete!", ANCHO // 2, 720, 78, DORADO, True)
    texto_centrado(lienzo, LEMA, ANCHO // 2, 900, 50, BLANCO, True)
    texto_centrado(lienzo, "@reoxlab", ANCHO // 2, 1070, 58, DORADO, True)
