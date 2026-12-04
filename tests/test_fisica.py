"""Validación de la dinámica durante los 26 s de la escena."""

import numpy as np
import pytest

from dzhanibekov.fisica import INERCIAS, integrar, orientaciones


@pytest.fixture(scope="module")
def trayectoria():
    """Devuelve solución y estados muestreados cada milisegundo. Sin parámetros."""
    solucion = integrar()
    return solucion, solucion.sol(np.linspace(0, 26, 26001))


def test_conservacion(trayectoria):
    """Verifica las derivas de energía y momento angular sobre la trayectoria densa."""
    _, estados = trayectoria
    omega = estados[:3].T
    momento = omega * INERCIAS
    modulo = np.linalg.norm(momento, axis=1)
    energia = 0.5 * np.sum(omega * momento, axis=1)
    espacial = np.einsum("nij,nj->ni", orientaciones(estados), momento)
    for invariante in (modulo, energia):
        assert np.max(np.abs(invariante/invariante[0] - 1)) < 1e-6
    assert np.max(np.linalg.norm(espacial-espacial[0], axis=1))/modulo[0] < 1e-6
    assert np.max(np.abs(np.linalg.norm(estados[3:], axis=0)-1)) < 1e-6


def test_vuelcos(trayectoria):
    """Verifica al menos cuatro cruces alternados y periodos cercanos a 3 s."""
    solucion, _ = trayectoria
    cruces = solucion.t_events[0]
    assert len(cruces) >= 4
    assert np.max(np.abs(solucion.sol(cruces)[1])) < 1e-10
    assert np.all(solucion.sol(cruces-.001)[1]*solucion.sol(cruces+.001)[1] < 0)
    np.testing.assert_allclose(np.diff(cruces), 3, atol=.1, rtol=0)


def test_amplitud_intermedia(trayectoria):
    """Comprueba los extremos de ω₂ de la trayectoria con tolerancia de 0,001 vueltas/s."""
    _, estados = trayectoria
    giro = estados[1] / (2*np.pi)
    np.testing.assert_allclose([giro.min(), giro.max()], [-1.19, 1.19], atol=.001, rtol=0)
