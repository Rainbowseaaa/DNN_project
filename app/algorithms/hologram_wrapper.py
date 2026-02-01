import numpy as np
from functions.bolduc_hologram import bolduc_phase_encoding


def generate_hologram(amp, phase, period=8):
    amp = np.array(amp, dtype=np.float32)
    phase = np.array(phase, dtype=np.float32)
    amp = amp / (np.max(amp) + 1e-9)
    return bolduc_phase_encoding(amp, phase, period)
