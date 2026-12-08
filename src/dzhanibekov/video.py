"""Genera los fotogramas con pygame para el esqueleto maestro y monta el MP4 con FFmpeg."""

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
SALIDA = RAIZ / "out/dzhanibekov-9x16-v110.mp4"
FPS = 30
DURACION = 45
# Giro analítico estable alrededor del eje mayor e₃ a 1,19 vueltas/s (sin torque ni perturbación).
OMEGA_ESTABLE = 2 * np.pi * 1.19
ROT_EJE_MAYOR = np.array([[1., 0., 0.], [0., 0., 1.], [0., -1., 0.]])


def lineas_nucleo():
    """Lee las 6 líneas reales de las ecuaciones de Euler desde src/dzhanibekov/fisica.py."""
    ruta = Path(__file__).with_name("fisica.py")
    todas = ruta.read_text(encoding="utf-8").splitlines()
    # Líneas reales 16, 17, 19, 20, 21 y 22 (índices base 0) sin la sangría externa de la función.
    indices = (15, 16, 18, 19, 20, 21)
    colores = (r.BLANCO, r.DORADO, r.SUAVE, r.DORADO, r.ROSA, r.AZUL)
    return [(todas[idx][4:], color) for idx, color in zip(indices, colores)]


def matriz_estable(t_local):
    """Devuelve la matriz cuerpo→espacio del giro estable puro alrededor de e₃ en t_local (s)."""
    angulo = OMEGA_ESTABLE * t_local
    c, s = np.cos(angulo), np.sin(angulo)
    rot_z = np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]])
    return ROT_EJE_MAYOR @ rot_z


class Video:
    """Reutiliza la trayectoria integrada y compone los 7 segmentos del esqueleto maestro."""

    def __init__(self):
        """Inicializa pygame, carga las muestras a 30 fps y lee el fragmento real de Euler."""
        pygame.font.init()
        self.cielo = r.fondo()
        self.lienzo = pygame.Surface((r.ANCHO, r.ALTO), depth=24)
        solucion = integrar()
        self.tiempos = np.arange(26 * FPS) / FPS
        estados = solucion.sol(self.tiempos)
        self.velocidades = estados[:3] / (2 * np.pi)
        self.matrices = orientaciones(estados)
        self.cruces = solucion.t_events[0]
        self.momento = INERCIAS * INICIAL
        self.codigo_euler = lineas_nucleo()

    def cuadro(self, numero):
        """Devuelve la superficie reutilizable del cuadro numero, con índice desde cero."""
        t = numero / FPS
        if t >= 42:
            r.tarjeta_final(self.lienzo)
            return self.lienzo

        self.lienzo.blit(self.cielo, (0, 0))
        if t < 3:
            self.gancho(numero, t)
        elif t < 10:
            self.referencia(numero, t)
        elif t < 20:
            self.cambio(numero - 10 * FPS, t)
        elif t < 24:
            self.nucleo_tecnico(numero - 10 * FPS, t)
        elif t < 36:
            self.contraste(numero - 10 * FPS, t)
        else:
            self.veredicto(t)
        return self.lienzo

    def gancho(self, indice, t):
        """Segmento 1 (0–3 s): T girando y volteándose desde el cuadro 0 con pregunta en 1 línea."""
        r.cabecera(self.lienzo, "Efecto Dzhanibekov")
        r.texto_centrado(self.lienzo, "¿Por qué se voltea sola?", r.ANCHO // 2, 250, 62, r.BLANCO, True)
        r.objeto(self.lienzo, self.matrices[indice], centro=(470, 860), escala=(195, -195))
        r.vector_fijo(self.lienzo, self.momento, base=(895, 950), longitud=220)
        r.texto_centrado(
            self.lienzo, "L conserva su dirección en el espacio",
            r.ANCHO // 2, 1410, 32, r.DORADO, True,
        )
        r.barra_progreso(self.lienzo, t / DURACION, color=r.DORADO)

    def referencia(self, indice, t):
        """Segmento 2 (3–10 s): señala la T, su eje intermedio (ω₂), L fijo y la condición a variar."""
        r.cabecera(self.lienzo, "Referencia")
        r.texto_centrado(
            self.lienzo, "Eje intermedio y momento angular",
            r.ANCHO // 2, 224, 42, r.BLANCO, True,
        )
        centro = np.array([470, 660])
        escala = np.array([172, -172])
        matriz = self.matrices[indice]
        r.objeto(self.lienzo, matriz, centro=centro, escala=escala)
        r.vector_fijo(self.lienzo, self.momento, base=(895, 750), longitud=200)

        # Señalización dinámica del mango rosa (eje intermedio ω₂).
        punta_rosa = centro + escala * (r.CAMARA @ matriz @ r.PUNTOS[3])[:2]
        pygame.draw.line(self.lienzo, r.ROSA, (295, 344), punta_rosa, 2)
        pygame.draw.circle(self.lienzo, r.ROSA, punta_rosa.astype(int), 9, 2)
        r.texto(self.lienzo, "Mango rosa · ω₂", r.MARGEN_X, 314, 27, r.ROSA, True)
        r.texto(self.lienzo, "L fijo", 785, 705, 26, r.DORADO, True)

        # Tarjeta 1: qué observamos.
        pygame.draw.rect(self.lienzo, r.CARBON, (r.MARGEN_X, 1085, 968, 200), border_radius=20)
        pygame.draw.rect(self.lienzo, (58, 52, 62), (r.MARGEN_X, 1085, 968, 200), 2, border_radius=20)
        r.texto(self.lienzo, "1. SISTEMA EN GIRO LIBRE", r.MARGEN_X + 32, 1110, 24, r.DORADO, True)
        r.texto_envuelto(
            self.lienzo,
            "La T gira alrededor del mango rosa (ω₂ = 1,19 vueltas/s) sin torque externo.",
            r.MARGEN_X + 32, 1158, 29, r.BLANCO, True, ancho_max=900,
        )

        # Tarjeta 2: condición que se va a variar.
        pygame.draw.rect(self.lienzo, (29, 20, 28), (r.MARGEN_X, 1315, 968, 245), border_radius=20)
        pygame.draw.rect(self.lienzo, r.ROSA, (r.MARGEN_X, 1315, 968, 245), 2, border_radius=20)
        r.texto(self.lienzo, "2. CONDICIÓN A VARIAR · EJE DE GIRO", r.MARGEN_X + 32, 1340, 24, r.ROSA, True)
        r.texto_envuelto(
            self.lienzo,
            "Observaremos primero el giro sobre el eje intermedio y después lo compararemos con el eje mayor.",
            r.MARGEN_X + 32, 1392, 29, r.BLANCO, True, ancho_max=900,
        )
        r.barra_progreso(self.lienzo, t / DURACION, color=r.DORADO)

    def cambio(self, indice, t):
        """Segmento 3 (10–20 s): primeros vuelcos (~3 s), contador en vivo y gráfica de ω₁/ω₂/ω₃."""
        r.cabecera(self.lienzo, "Cambio")
        vuelcos = int(np.searchsorted(self.cruces, self.tiempos[indice], side="right"))
        r.texto(self.lienzo, "Giro sobre el eje intermedio", r.MARGEN_X, 224, 37, r.BLANCO, True)
        r.texto(self.lienzo, "Un vuelco cada ~3 s · L no se mueve", r.MARGEN_X, 278, 26, r.SUAVE)

        # Pastilla del contador de vuelcos.
        pygame.draw.rect(self.lienzo, r.CARBON, (718, 218, 306, 86), border_radius=18)
        pygame.draw.rect(self.lienzo, r.DORADO, (718, 218, 306, 86), 2, border_radius=18)
        r.texto_centrado(self.lienzo, f"Vuelcos  {vuelcos:02d}", 871, 238, 36, r.DORADO, True)

        r.objeto(self.lienzo, self.matrices[indice], centro=(470, 610), escala=(165, -165))
        r.vector_fijo(self.lienzo, self.momento, base=(895, 700), longitud=190)
        r.grafica(self.lienzo, self.tiempos, self.velocidades, indice, top=985)
        r.texto_centrado(
            self.lienzo, "La curva rosa (ω₂) cambia de signo en cada vuelco",
            r.ANCHO // 2, 1520, 28, r.ROSA, True,
        )
        r.barra_progreso(self.lienzo, t / DURACION, color=r.ROSA)

    def nucleo_tecnico(self, indice, t):
        """Segmento 4 (20–24 s): fragmento fijo de 6 líneas reales de fisica.py sobre la simulación."""
        r.cabecera(self.lienzo, "Núcleo Python")
        r.texto_centrado(
            self.lienzo, "Núcleo técnico · ecuaciones de Euler",
            r.ANCHO // 2, 224, 40, r.BLANCO, True,
        )
        r.texto_centrado(
            self.lienzo, "Integración DOP853 sin torque externo",
            r.ANCHO // 2, 280, 26, r.DORADO, True,
        )

        # Simulación en movimiento detrás de la tarjeta de código.
        r.objeto(self.lienzo, self.matrices[indice], centro=(470, 610), escala=(172, -172))
        r.vector_fijo(self.lienzo, self.momento, base=(895, 700), longitud=190)

        # Tarjeta translúcida fija con 6 líneas reales de src/dzhanibekov/fisica.py.
        y_cod, h_cod = 710, 560
        capa = pygame.Surface((968, h_cod), pygame.SRCALPHA)
        pygame.draw.rect(capa, (19, 19, 25, 234), (0, 0, 968, h_cod), border_radius=20)
        pygame.draw.rect(capa, (*r.DORADO, 255), (0, 0, 968, h_cod), 2, border_radius=20)
        self.lienzo.blit(capa, (r.MARGEN_X, y_cod))

        r.texto(self.lienzo, "src/dzhanibekov/fisica.py · derivada", r.MARGEN_X + 36, y_cod + 28, 26, r.DORADO, True)
        pygame.draw.line(self.lienzo, (63, 58, 61), (r.MARGEN_X + 36, y_cod + 76), (r.ANCHO - r.MARGEN_X - 36, y_cod + 76), 2)

        for fila, (linea, color) in enumerate(self.codigo_euler):
            r.texto(self.lienzo, linea, r.MARGEN_X + 36, y_cod + 106 + fila * 58, 36, color, mono=True)

        r.texto(
            self.lienzo,
            "Archivo completo en el repositorio (enlazado en la descripción)",
            r.MARGEN_X + 36, y_cod + 492, 23, r.SUAVE,
        )

        r.texto_centrado(
            self.lienzo, "I₂ dω₂/dt = (I₃ − I₁) ω₃ ω₁",
            r.ANCHO // 2, 1345, 44, r.BLANCO, True,
        )
        r.texto_centrado(
            self.lienzo, "El acoplamiento no lineal amplifica perturbaciones en ω₂",
            r.ANCHO // 2, 1425, 27, r.SUAVE,
        )
        r.barra_progreso(self.lienzo, t / DURACION, color=r.DORADO)

    def contraste(self, indice, t):
        """Segmento 5 (24–36 s): eje intermedio (inestable) frente a eje mayor (estable) a igual escala."""
        r.cabecera(self.lienzo, "Contraste")
        r.texto_centrado(
            self.lienzo, "Eje intermedio vs. eje mayor",
            r.ANCHO // 2, 222, 42, r.BLANCO, True,
        )

        # Panel izquierdo: eje intermedio (inestable).
        pygame.draw.rect(self.lienzo, (26, 22, 29), (r.MARGEN_X, 294, 464, 520), border_radius=20)
        pygame.draw.rect(self.lienzo, r.ROSA, (r.MARGEN_X, 294, 464, 520), 2, border_radius=20)
        r.texto_centrado(self.lienzo, "Eje intermedio (ω₂)", 288, 318, 28, r.ROSA, True)
        r.texto_centrado(self.lienzo, "Inestable · se voltea", 288, 358, 24, r.SUAVE)
        r.objeto(self.lienzo, self.matrices[indice], centro=(288, 574), escala=(100, -100))

        # Panel derecho: eje mayor (estable, exactamente a la misma escala).
        pygame.draw.rect(self.lienzo, (20, 24, 32), (560, 294, 464, 520), border_radius=20)
        pygame.draw.rect(self.lienzo, r.AZUL, (560, 294, 464, 520), 2, border_radius=20)
        r.texto_centrado(self.lienzo, "Eje mayor (ω₃)", 792, 318, 28, r.AZUL, True)
        r.texto_centrado(self.lienzo, "Estable · no se voltea", 792, 358, 24, r.SUAVE)
        r.objeto(self.lienzo, matriz_estable(t - 24), centro=(792, 574), escala=(100, -100))

        r.grafica(self.lienzo, self.tiempos, self.velocidades, indice, top=855)
        r.texto_centrado(
            self.lienzo, "ω₂ oscila entre +1,19 y −1,19 vueltas/s",
            r.ANCHO // 2, 1392, 34, r.ROSA, True,
        )
        r.texto_centrado(
            self.lienzo, "Misma escala y rapidez inicial · solo cambia el eje de giro",
            r.ANCHO // 2, 1455, 26, r.SUAVE,
        )
        r.barra_progreso(self.lienzo, t / DURACION, color=r.AZUL)

    def veredicto(self, t):
        """Segmento 6 (36–42 s): respuesta, inercias I₁ < I₂ < I₃ y teorema de la raqueta (1985)."""
        r.cabecera(self.lienzo, "Veredicto")
        r.texto_centrado(self.lienzo, "VEREDICTO", r.ANCHO // 2, 224, 32, r.DORADO, True)
        r.texto_centrado(self.lienzo, "El cuerpo se voltea.", r.ANCHO // 2, 272, 62, r.BLANCO, True)
        r.texto_centrado(self.lienzo, "L conserva su dirección.", r.ANCHO // 2, 354, 52, r.DORADO, True)

        angulo = np.deg2rad(32)
        coseno, seno = np.cos(angulo), np.sin(angulo)
        matriz = np.array([[coseno, 0., -seno], [0., 1., 0.], [seno, 0., coseno]])
        centro = np.array([540, 682])
        escala = np.array([128, -128])
        r.objeto(self.lienzo, matriz, centro=centro, escala=escala)
        ejes = (r.CAMARA @ matriz)[:2].T * escala
        for eje, color, longitud, desplazamiento in [
            (1, r.DORADO, 2.05, (14, -4)),
            (2, r.ROSA, 2.05, (20, -18)),
            (3, r.AZUL, 1.85, (-52, -6)),
        ]:
            punta = centro + longitud * ejes[eje - 1]
            etiqueta = punta + desplazamiento
            direccion = (punta - centro) / np.linalg.norm(punta - centro)
            normal = np.array([-direccion[1], direccion[0]])
            pygame.draw.line(self.lienzo, color, centro, punta, 4)
            pygame.draw.polygon(
                self.lienzo, color,
                [punta, punta - 18 * direccion + 8 * normal, punta - 18 * direccion - 8 * normal],
            )
            r.texto(self.lienzo, ("e₁", "e₂", "e₃")[eje - 1], *etiqueta, 36, color, True)

        for cx, color, valor, tipo in [
            (200, r.DORADO, "I₁ = 0,51", "Menor · estable"),
            (540, r.ROSA, "I₂ = 0,67", "Intermedio · inestable"),
            (880, r.AZUL, "I₃ = 1,18", "Mayor · estable"),
        ]:
            r.texto_centrado(self.lienzo, valor, cx, 922, 42, color, True)
            r.texto_centrado(self.lienzo, tipo, cx, 982, 24, r.SUAVE)

        r.texto_centrado(
            self.lienzo, "I₁ = 0,51  <  I₂ = 0,67  <  I₃ = 1,18",
            r.ANCHO // 2, 1068, 34, r.DORADO, True,
        )

        # Tarjeta de cierre físico: teorema de la raqueta y Dzhanibekov 1985.
        pygame.draw.rect(self.lienzo, r.CARBON, (r.MARGEN_X, 1160, 968, 405), border_radius=22)
        pygame.draw.rect(self.lienzo, r.VINO, (r.MARGEN_X, 1160, 968, 10), border_top_left_radius=22, border_top_right_radius=22)
        r.texto_centrado(
            self.lienzo, "Teorema de la raqueta · Dzhanibekov, 1985",
            r.ANCHO // 2, 1205, 33, r.DORADO, True,
        )
        r.texto_centrado(
            self.lienzo,
            "El giro sobre el eje intermedio es inestable: cualquier bamboleo crece hasta voltear el objeto.",
            r.ANCHO // 2, 1280, 31, r.BLANCO, True, ancho_max=880,
        )
        r.texto_centrado(
            self.lienzo,
            "Sobre el eje mayor o menor, el movimiento permanece estable.",
            r.ANCHO // 2, 1470, 26, r.SUAVE, True, ancho_max=880,
        )
        r.barra_progreso(self.lienzo, t / DURACION, color=r.DORADO)


def exportar(salida):
    """Genera el MP4 en salida y devuelve None tras cerrar y verificar FFmpeg."""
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
            "-af", "volume=0.58,afade=t=in:d=0.6,afade=t=out:st=42:d=3",
            "-t", str(DURACION), "-movflags", "+faststart", str(mp4),
        ]
        with subprocess.Popen(comando, stdin=subprocess.PIPE) as proceso:
            try:
                for numero in range(FPS * DURACION):
                    proceso.stdin.write(pygame.image.tobytes(video.cuadro(numero), "RGB"))
                    if (numero + 1) % 300 == 0:
                        print(f"{(numero + 1) // FPS}/{DURACION} s", flush=True)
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
    opciones = argparse.ArgumentParser(description="Genera el vídeo del efecto Dzhanibekov v1.1.0")
    opciones.add_argument("--salida", default=SALIDA, type=Path, help="ruta del archivo MP4")
    exportar(opciones.parse_args().salida)


if __name__ == "__main__":
    main()
