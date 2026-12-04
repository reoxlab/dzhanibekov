"""Dinámica de un cuerpo rígido libre con ejes principales dextrógiros."""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation

INERCIAS = np.array([0.51, 0.67, 1.18])
INICIAL = 2 * np.pi * np.array([0.03, 1.19, -0.03])


def derivada(t, estado):
    """Devuelve las derivadas de ω (rad/s) y q para el estado a tiempo t (s).

    El cuaternión de Hamilton empieza por el escalar.
    """
    w1, w2, w3 = omega = estado[:3]
    i1, i2, i3 = INERCIAS
    escalar, vector = estado[3], estado[4:]
    return np.r_[
        (i2 - i3) * w2 * w3 / i1,
        (i3 - i1) * w3 * w1 / i2,
        (i1 - i2) * w1 * w2 / i3,
        -0.5 * (vector @ omega),
        0.5 * (escalar * omega + np.cross(vector, omega)),
    ]


def cruce(t, estado):
    """Devuelve ω₂ (rad/s) a tiempo t (s) para localizar sus ceros en ambos sentidos."""
    return estado[1]


def integrar(duracion=26):
    """Devuelve la solución densa y los cruces de ω₂ hasta duracion (s).

    La orientación inicial es la identidad y los ángulos se integran en radianes.
    """
    solucion = solve_ivp(
        derivada, (0, duracion), np.r_[INICIAL, 1., 0., 0., 0.],
        method="DOP853", dense_output=True, events=cruce, atol=1e-10, rtol=1e-10,
    )
    if not solucion.success:
        raise RuntimeError(solucion.message)
    return solucion


def orientaciones(estados):
    """Devuelve las matrices cuerpo→espacio de los estados en columnas.

    SciPy usa cuaterniones dextrógiros con escalar al final. Se reordena la
    representación para conservar el mismo operador y SciPy normaliza q.
    """
    return Rotation.from_quat(np.column_stack((estados[4:].T, estados[3]))).as_matrix()
