"""Composición vertical y proyección ortográfica del cuerpo rígido."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import pygame

ANCHO, ALTO = 1080, 1920
DORADO = (204, 167, 87)
ROSA = (250, 130, 170)
AZUL = (116, 179, 255)
BLANCO = (247, 243, 239)
SUAVE = (194, 186, 195)
VINO = (128, 0, 30)
CARBON = (19, 19, 21)
FUENTE = Path("/home/rixuko/.fonts/Montserrat-Variable.ttf")
# La segunda coordenada del cuerpo apunta casi hacia arriba en la imagen.
CAMARA = np.array([[1., 0., 0.], [0., .86, -.51], [0., .51, .86]])
CAMARA[1:] /= np.linalg.norm(CAMARA[1])
PUNTOS = np.array([[-1.55, 0, 0], [1.55, 0, 0], [0, 0, 0], [0, 1.35, 0]])
CENTRO = np.array([490, 638])
ESCALA = np.array([179, -179])


@lru_cache(maxsize=16)
def fuente(tamano, negrita):
    """Devuelve la fuente Montserrat de tamano (px) y peso indicado por negrita."""
    tipografia = pygame.font.Font(FUENTE, tamano)
    tipografia.set_bold(negrita)
    return tipografia


@lru_cache(maxsize=512)
def rotulo(contenido, tamano, color, negrita):
    """Devuelve la superficie del contenido con tamano (px), color RGB y peso dados."""
    return fuente(tamano, negrita).render(contenido, True, color)


def texto(lienzo, contenido, x, y, tamano, color=BLANCO, negrita=False):
    """Dibuja contenido en lienzo desde (x, y) en píxeles y devuelve None."""
    lienzo.blit(rotulo(contenido, tamano, color, negrita), (x, y))


def fondo():
    """Devuelve un cielo opaco de 1080 × 1920 px, con estrellas reproducibles."""
    superficie = pygame.Surface((ANCHO, ALTO))
    superficie.fill((8, 7, 12))
    dados = np.random.default_rng(117)
    for x, y, luz in dados.integers([0, 0, 26], [ANCHO, ALTO, 118], (430, 3)):
        pygame.draw.circle(superficie, (luz, luz, min(luz + 15, 255)), (x, y), 1 + (luz > 102))
    return superficie


@lru_cache(maxsize=8)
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


def objeto(lienzo, matriz):
    """Dibuja la T en lienzo según la matriz cuerpo→espacio y devuelve None.

    Se ordenan por profundidad las esferas y los segmentos de cada cilindro.
    """
    puntos = (CAMARA @ matriz @ PUNTOS.T).T
    piezas = [(p[2], p, p, radio, color) for p, radio, color in
              zip(puntos, (49, 49, 56, 38), (DORADO, DORADO, AZUL, BLANCO))]
    for extremo, radio, color in [(0, 17, DORADO), (1, 17, DORADO), (3, 19, ROSA)]:
        muestras = np.linspace(puntos[2], puntos[extremo], 19)
        piezas.extend(((a[2]+b[2])/2, a, b, radio, color) for a, b in zip(muestras[:-1], muestras[1:]))
    for _, a, b, radio, color in sorted(piezas, key=lambda pieza: pieza[0]):
        xy = CENTRO + ESCALA*a[:2]
        if a is b:
            lienzo.blit(esfera(radio, color), xy - radio)
        else:
            extremo = CENTRO + ESCALA*b[:2]
            oscuro = tuple(int(c*.58) for c in color)
            pygame.draw.line(lienzo, oscuro, xy, extremo, 2*radio)
            pygame.draw.circle(lienzo, oscuro, xy, radio)
            pygame.draw.circle(lienzo, oscuro, extremo, radio)
            pygame.draw.line(lienzo, color, xy + (0, -4), extremo + (0, -4), radio)


def vector_fijo(lienzo, momento):
    """Dibuja en lienzo el vector espacial momento con origen gráfico a la derecha."""
    direccion = (CAMARA @ momento)[:2] * (1, -1)
    direccion /= np.linalg.norm(direccion)
    base = np.array([932, 733])
    punta = base + 216*direccion
    normal = np.array([-direccion[1], direccion[0]])
    for paso in range(-210, 0, 23):
        pygame.draw.line(lienzo, DORADO, base + paso*direccion, base + (paso+9)*direccion, 3)
    pygame.draw.line(lienzo, DORADO, base, punta, 5)
    pygame.draw.polygon(lienzo, DORADO, [punta, punta-25*direccion+12*normal, punta-25*direccion-12*normal])
    texto(lienzo, "L", int(punta[0]+24), int(punta[1]-22), 42, DORADO, True)


def grafica(lienzo, tiempos, velocidades, indice):
    """Dibuja las velocidades (vueltas/s) hasta indice en una ventana de 14 s.

    tiempos contiene los instantes en segundos y velocidades tiene una fila por eje.
    """
    x, y, ancho, alto = 132, 1120, 849, 310
    pygame.draw.rect(lienzo, CARBON, (55, 1006, 970, 490), border_radius=22)
    for etiqueta, color, xx in zip(("ω₁", "ω₂", "ω₃"), (DORADO, ROSA, AZUL), (700, 795, 890)):
        texto(lienzo, etiqueta, xx, 1033, 34, color, True)
    texto(lienzo, "Giro (vueltas/s)", 83, 1035, 32, BLANCO, True)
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


def pie(lienzo):
    """Dibuja en lienzo la ecuación, las inercias y la marca. Devuelve None."""
    pygame.draw.line(lienzo, VINO, (62, 1551), (1018, 1551), 5)
    texto(lienzo, "I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁", 62, 1585, 43, BLANCO, True)
    texto(lienzo, "I₁ = 0,51  <  I₂ = 0,67  <  I₃ = 1,18", 62, 1660, 35, DORADO)
    texto(lienzo, "El giro sobre el eje intermedio es inestable.", 62, 1732, 32, SUAVE)
    texto(lienzo, "REOX LAB", 62, 1828, 27, DORADO, True)
