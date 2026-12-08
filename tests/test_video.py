"""Verificación del render del esqueleto maestro (45 s) y del MP4 exportado."""

import json
from pathlib import Path
import subprocess

import numpy as np
import pygame

from dzhanibekov import render as r
from dzhanibekov.video import DURACION, FPS, SALIDA, Video, lineas_nucleo


def test_cuadros():
    """Comprueba dimensiones y variación entre cuadros representativos de los 7 tramos."""
    video = Video()
    instantes = (0, 1.5, 3, 6, 10, 15, 20, 22, 24, 30, 36, 39, 41.5, 42)
    cuadros = [video.cuadro(int(t * FPS)).copy() for t in instantes]
    for cuadro in cuadros:
        assert cuadro.get_size() == (1080, 1920)
    for antes, despues in zip(cuadros[:-1], cuadros[1:]):
        assert pygame.image.tobytes(antes, "RGB") != pygame.image.tobytes(despues, "RGB")


def test_primer_fotograma_en_movimiento():
    """Verifica que el cuadro 0 muestra la simulación girando y no una portada estática."""
    video = Video()
    c0 = pygame.surfarray.array3d(video.cuadro(0).copy())
    c1 = pygame.surfarray.array3d(video.cuadro(1).copy())
    # La región central del cuerpo en T cambia inmediatamente entre el cuadro 0 y el cuadro 1.
    assert not np.array_equal(c0[180:820, 500:1150], c1[180:820, 500:1150])
    # La cabecera con el logotipo v2 y la pastilla ya están presentes desde el cuadro 0.
    assert np.any(c0[56:400, 44:180] > 40)


def test_nucleo_tecnico_codigo_real():
    """Verifica que el núcleo técnico usa de 1 a 6 líneas reales de fisica.py sin recortar."""
    codigo = lineas_nucleo()
    assert 1 <= len(codigo) <= 6
    contenido = Path(__file__).resolve().parents[1] / "src/dzhanibekov/fisica.py"
    fuente_fisica = contenido.read_text(encoding="utf-8")
    for linea, _ in codigo:
        assert linea.strip()
        assert linea in fuente_fisica

    video = Video()
    c20 = pygame.surfarray.array3d(video.cuadro(20 * FPS).copy())
    c22 = pygame.surfarray.array3d(video.cuadro(22 * FPS).copy())
    # La simulación detrás/arriba de la tarjeta se mueve entre t=20 s y t=22 s.
    assert not np.array_equal(c20[180:780, 360:700], c22[180:780, 360:700])


def test_tarjeta_final_ultimos_3_segundos():
    """Comprueba que la tarjeta final vino (#80001E) aparece solo en los últimos 3 s (42–45 s)."""
    video = Video()
    for t in (0, 15, 36, 40, 41.9):
        cuadro = video.cuadro(int(t * FPS))
        assert cuadro.get_at((10, 10))[:3] != r.VINO
        assert cuadro.get_at((1070, 1900))[:3] != r.VINO

    c42 = video.cuadro(42 * FPS).copy()
    c435 = video.cuadro(int(43.5 * FPS)).copy()
    c_fin = video.cuadro(DURACION * FPS - 1).copy()
    for cuadro in (c42, c435, c_fin):
        assert cuadro.get_at((10, 10))[:3] == r.VINO
        assert cuadro.get_at((1070, 1900))[:3] == r.VINO
    assert pygame.image.tobytes(c42, "RGB") == pygame.image.tobytes(c_fin, "RGB")


def test_mp4():
    """Comprueba tipo, duración exacta de 45 s, 1080×1920, 30 fps y pista de audio con ffprobe."""
    assert SALIDA.is_file()
    consulta = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(SALIDA)],
        check=True, capture_output=True, text=True,
    )
    datos = json.loads(consulta.stdout)
    video, = [pista for pista in datos["streams"] if pista["codec_type"] == "video"]
    audio, = [pista for pista in datos["streams"] if pista["codec_type"] == "audio"]
    assert video["codec_name"] == "h264"
    assert (video["width"], video["height"]) == (1080, 1920)
    assert video["avg_frame_rate"] == "30/1"
    assert int(video["nb_frames"]) == 1350
    assert abs(float(datos["format"]["duration"]) - 45) < 1 / 30
    assert audio["codec_name"] == "aac"
    assert abs(float(audio["duration"]) - 45) < 1 / 30
