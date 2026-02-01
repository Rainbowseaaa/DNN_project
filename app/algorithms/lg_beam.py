import numpy as np
from functions.OAM_gen import LG_beam


def generate_lg(nx, ny, w0, p, l, wavelength=532e-9, dx=8e-6):
    x = np.linspace(-dx * nx / 2, dx * nx / 2, nx)
    y = np.linspace(-dx * ny / 2, dx * ny / 2, ny)
    X, Y = np.meshgrid(x, y)
    r = np.hypot(X, Y)
    phi = np.arctan2(Y, X)
    zR = np.pi * w0 ** 2 / wavelength
    field = LG_beam(r, phi, wavelength, w0, zR, 0, [l], [p], True)
    amp = np.abs(field)
    phase = np.angle(field)
    return amp, phase
