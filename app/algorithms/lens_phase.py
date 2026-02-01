import numpy as np


def lens_phase(w, h, z, aperture, wavelength=532e-9, pixel_pitch=8e-6):
    x = (np.arange(w) - w / 2) * pixel_pitch
    y = (np.arange(h) - h / 2) * pixel_pitch
    X, Y = np.meshgrid(x, y)
    r2 = X ** 2 + Y ** 2
    phase = np.pi * r2 / (wavelength * z)
    if aperture is not None:
        mask = (X ** 2 + Y ** 2) <= (aperture / 2) ** 2
        phase = phase * mask
    return phase.astype(np.float32)
