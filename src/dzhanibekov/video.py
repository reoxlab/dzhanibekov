"""Genera los fotogramas con pygame y monta el vídeo con FFmpeg."""

import argparse
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from . import render as r
from .fisica import INERCIAS, INICIAL, integrar, orientaciones

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "out/dzhanibekov-v010-9x16.mp4"
FPS = 30
DURACION = 46


class Video:
    """Precalcula la trayectoria y compone los cuatro segmentos del vídeo."""

    def __init__(self):
        """Inicializa pygame y las muestras a 30 fps. No recibe argumentos adicionales."""
        pygame.font.init()
        self.cielo = r.fondo()
        self.lienzo = pygame.Surface((r.ANCHO, r.ALTO), depth=24)
        solucion = integrar()
        self.tiempos = np.arange(26*FPS) / FPS
        estados = solucion.sol(self.tiempos)
        self.velocidades = estados[:3] / (2*np.pi)
        self.matrices = orientaciones(estados)
        self.cruces = solucion.t_events[0]
        self.momento = INERCIAS * INICIAL

    def cuadro(self, numero):
        """Devuelve la superficie reutilizable del cuadro numero, con índice desde cero."""
        self.lienzo.blit(self.cielo, (0, 0))
        t = numero / FPS
        if t < 4:
            self.portada()
        elif t < 30:
            self.escena(numero - 4*FPS)
        elif t < 40:
            self.explicacion(t - 30)
        else:
            self.cierre()
        return self.lienzo

    def portada(self):
        """Dibuja la portada en el lienzo inicializado y devuelve None."""
        r.texto(self.lienzo, "REOX LAB", 64, 197, 31, r.DORADO, True)
        r.texto(self.lienzo, "El efecto", 61, 291, 96, negrita=True)
        r.texto(self.lienzo, "Dzhanibekov", 58, 394, 123, r.DORADO, True)
        pygame.draw.rect(self.lienzo, r.VINO, (64, 572, 184, 8), border_radius=4)
        r.texto(self.lienzo, "gira sobre su eje intermedio...", 65, 630, 48)
        r.texto(self.lienzo, "y se voltea sola", 65, 705, 51, r.ROSA, True)
        ilustracion = pygame.Surface((980, 1000))
        ilustracion.set_colorkey((0, 0, 0))
        r.objeto(ilustracion, self.matrices[27])
        self.lienzo.blit(ilustracion, (50, 647))
        r.pie(self.lienzo)

    def escena(self, indice):
        """Compone la escena con la muestra indice de la trayectoria y devuelve None."""
        r.texto(self.lienzo, "El efecto Dzhanibekov", 61, 135, 66, negrita=True)
        valor = f"{self.velocidades[1, indice]:+.2f}".replace(".", ",").replace("-", "−")
        vuelcos = np.searchsorted(self.cruces, self.tiempos[indice], side="right")
        r.texto(self.lienzo, f"ω₂ = {valor} vueltas/s", 62, 253, 43, r.ROSA, True)
        r.texto(self.lienzo, f"Vuelcos  {vuelcos:02d}", 726, 260, 37, r.DORADO, True)
        r.objeto(self.lienzo, self.matrices[indice])
        r.vector_fijo(self.lienzo, self.momento)
        r.texto(self.lienzo, "L · Momento angular fijo", 62, 925, 31, r.DORADO)
        r.grafica(self.lienzo, self.tiempos, self.velocidades, indice)
        r.pie(self.lienzo)

    def explicacion(self, t):
        """Muestra ejes y ecuación durante t (s) de explicación, más historia o teorema."""
        r.texto(self.lienzo, "Los tres ejes", 62, 135, 85, negrita=True)
        angulo = np.deg2rad(32)
        coseno, seno = np.cos(angulo), np.sin(angulo)
        matriz = np.array([[coseno, 0, -seno], [0, 1, 0], [seno, 0, coseno]])
        r.objeto(self.lienzo, matriz)
        origen = r.CENTRO
        ejes = (r.CAMARA @ matriz)[:2].T * r.ESCALA
        for eje, color, longitud, desplazamiento in [
            (1, r.DORADO, 2.05, (14, -4)),
            (2, r.ROSA, 2.05, (16, -25)),
            (3, r.AZUL, 1.85, (-52, -6)),
        ]:
            punta = origen + longitud*ejes[eje-1]
            etiqueta = punta + desplazamiento
            direccion = np.array(punta) - origen
            direccion = direccion / np.linalg.norm(direccion)
            normal = np.array([-direccion[1], direccion[0]])
            pygame.draw.line(self.lienzo, color, origen, punta, 4)
            pygame.draw.polygon(self.lienzo, color,
                                [punta, punta-20*direccion+9*normal, punta-20*direccion-9*normal])
            r.texto(self.lienzo, ("e₁", "e₂", "e₃")[eje-1], *etiqueta, 40, color, True)
        for x, color, valor, tipo in [
            (62, r.DORADO, "I₁ = 0,51", "Menor · estable"),
            (379, r.ROSA, "I₂ = 0,67", "Intermedio · inestable"),
            (752, r.AZUL, "I₃ = 1,18", "Mayor · estable"),
        ]:
            r.texto(self.lienzo, valor, x, 874, 46, color, True)
            r.texto(self.lienzo, tipo, x, 943, 28, r.SUAVE)
        pygame.draw.rect(self.lienzo, r.CARBON, (56, 1060, 968, 412), border_radius=24)
        if t < 5:
            titulo = "Saliut 7 · 1985"
            lineas = ("El cosmonauta Vladimir Dzhanibekov",
                      "vio cómo una tuerca en giro libre",
                      "se volteaba a bordo de la estación.")
        else:
            titulo = "Teorema de la raqueta"
            lineas = ("El giro sobre el eje mayor o menor",
                      "es estable. En el eje intermedio,",
                      "un pequeño bamboleo puede crecer",
                      "hasta voltear el cuerpo.")
        r.texto(self.lienzo, titulo, 91, 1098, 53, r.DORADO, True)
        for fila, linea in enumerate(lineas):
            r.texto(self.lienzo, linea, 91, 1191+54*fila, 38, negrita=True)
        r.pie(self.lienzo)

    def cierre(self):
        """Dibuja en el lienzo la tarjeta final con la suscripción y los créditos."""
        r.texto(self.lienzo, "El cuerpo se voltea.", 65, 267, 69, negrita=True)
        r.texto(self.lienzo, "L conserva su dirección.", 65, 368, 62, r.DORADO, True)
        pygame.draw.rect(self.lienzo, r.CARBON, (56, 664, 968, 705), border_radius=26)
        pygame.draw.rect(self.lienzo, r.VINO, (56, 688, 968, 10))
        r.texto(self.lienzo, "REOX LAB", 100, 752, 32, r.DORADO, True)
        r.texto(self.lienzo, "Ciencia y tecnología", 99, 849, 69, negrita=True)
        r.texto(self.lienzo, "sin humo", 99, 939, 82, negrita=True)
        r.texto(self.lienzo, "Suscríbete a @reoxlab", 101, 1174, 47, r.ROSA, True)
        r.texto(self.lienzo, "Simulado con Python", 63, 1512, 40, negrita=True)
        r.texto(self.lienzo, "«Heroic Age» · Kevin MacLeod", 63, 1597, 37)
        r.texto(self.lienzo, "Incompetech · CC BY 4.0 · Extracto", 63, 1662, 31, r.SUAVE)


def exportar(salida):
    """Genera el MP4 en salida y devuelve None tras cerrar y verificar FFmpeg.

    El archivo temporal comparte el directorio de salida para permitir un reemplazo atómico.
    """
    os.nice(max(0, 19 - os.nice(0)))
    video = Video()
    salida.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=salida.parent) as temporal:
        mp4 = Path(temporal) / salida.name
        comando = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-filter_threads", "1",
            "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{r.ANCHO}x{r.ALTO}",
            "-framerate", str(FPS), "-i", "pipe:0", "-i", str(RAIZ / "assets/heroic-age.mp3"),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "veryfast",
            "-threads", "2", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-af", "volume=0.58,afade=t=in:d=0.8,afade=t=out:st=43:d=3",
            "-t", str(DURACION), "-movflags", "+faststart", str(mp4),
        ]
        with subprocess.Popen(comando, stdin=subprocess.PIPE) as proceso:
            try:
                for numero in range(FPS*DURACION):
                    proceso.stdin.write(pygame.image.tobytes(video.cuadro(numero), "RGB"))
                    if (numero+1) % 300 == 0:
                        print(f"{(numero+1)//FPS}/{DURACION} s", flush=True)
            except BaseException:
                proceso.terminate()
                raise
            finally:
                proceso.stdin.close()
            if proceso.wait() != 0:
                raise RuntimeError("FFmpeg no pudo generar el vídeo")
        mp4.replace(salida)


def main():
    """Interpreta la ruta opcional de salida, exporta el vídeo y devuelve None."""
    opciones = argparse.ArgumentParser(description="Genera el vídeo del efecto Dzhanibekov")
    opciones.add_argument("--salida", default=SALIDA, type=Path, help="ruta del archivo MP4")
    exportar(opciones.parse_args().salida)


if __name__ == "__main__":
    main()
