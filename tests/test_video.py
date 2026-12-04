"""Verificación del render y del MP4 exportado."""

import json
import subprocess

import pygame

from dzhanibekov.video import SALIDA, Video


def test_cuadros():
    """Comprueba los tamaños y el contenido de cuadros representativos. Sin parámetros."""
    video = Video()
    cuadros = [video.cuadro(t*30).copy() for t in (0, 4, 6, 17, 29, 30, 35, 40)]
    for cuadro in cuadros:
        assert cuadro.get_size() == (1080, 1920)
    for antes, despues in zip(cuadros[:-1], cuadros[1:]):
        assert pygame.image.tobytes(antes, "RGB") != pygame.image.tobytes(despues, "RGB")


def test_mp4():
    """Comprueba tipo, duración, dimensiones, tasa, cuadros y audio con ffprobe."""
    assert SALIDA.is_file()
    consulta = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(SALIDA)],
        check=True, capture_output=True, text=True,
    )
    datos = json.loads(consulta.stdout)
    video, = [pista for pista in datos["streams"] if pista["codec_type"] == "video"]
    audio, = [pista for pista in datos["streams"] if pista["codec_type"] == "audio"]
    assert (video["width"], video["height"]) == (1080, 1920)
    assert video["avg_frame_rate"] == "30/1"
    assert int(video["nb_frames"]) == 1380
    assert abs(float(datos["format"]["duration"]) - 46) < 1/30
    assert audio["codec_name"] == "aac"
    assert abs(float(audio["duration"]) - 46) < 1/30
