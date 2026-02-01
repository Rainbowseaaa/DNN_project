from PySide6 import QtCore
import numpy as np
from app.devices.upo_slm import UpoSlmDevice
from app.utils.image_pipeline import (
    scale_image,
    apply_compensation,
    apply_flip,
    wrap_phase,
    quantize_phase,
    to_phase,
)
from app.algorithms.hologram_wrapper import generate_hologram
from app.algorithms.lens_phase import lens_phase


class Slm1Worker(QtCore.QObject):
    state_changed = QtCore.Signal(str)
    error = QtCore.Signal(str)

    def __init__(self, device):
        super().__init__()
        self.device = device

    @QtCore.Slot()
    def open(self):
        try:
            self.device.open()
            self.state_changed.emit("connected")
        except Exception as e:
            self.error.emit(str(e))

    @QtCore.Slot()
    def close(self):
        try:
            self.device.close()
            self.state_changed.emit("closed")
        except Exception as e:
            self.error.emit(str(e))

    @QtCore.Slot()
    def rebuild(self):
        try:
            self.device.rebuild_window()
            self.state_changed.emit("window rebuilt")
        except Exception as e:
            self.error.emit(str(e))

    @QtCore.Slot(object)
    def show(self, data):
        try:
            self.device.show(data)
        except Exception as e:
            self.error.emit(str(e))


class Slm1Controller(QtCore.QObject):
    state_changed = QtCore.Signal(str)
    preview_ready = QtCore.Signal(object)

    def __init__(self, screen_manager, mock=False, parent=None):
        super().__init__(parent)
        self.screen_manager = screen_manager
        self.device = UpoSlmDevice(screen_manager=screen_manager, mock=mock)
        self._state = "idle"
        self._mock = mock
        self.worker = None
        self.thread = None
        if not mock:
            self.worker = Slm1Worker(self.device)
            self.thread = QtCore.QThread()
            self.worker.moveToThread(self.thread)
            self.worker.state_changed.connect(self.state_changed)
            self.worker.error.connect(lambda e: self.state_changed.emit(f"error: {e}"))
            self.thread.start()

    def init_device(self):
        if self._mock:
            try:
                self.device.open()
                self.state_changed.emit("connected")
            except Exception as e:
                self.state_changed.emit(f"error: {e}")
            return
        QtCore.QMetaObject.invokeMethod(self.worker, "open", QtCore.Qt.QueuedConnection)

    def close_device(self):
        if self._mock:
            try:
                self.device.close()
                self.state_changed.emit("closed")
            except Exception as e:
                self.state_changed.emit(f"error: {e}")
            return
        QtCore.QMetaObject.invokeMethod(self.worker, "close", QtCore.Qt.QueuedConnection)

    def rebuild_window(self):
        if self._mock:
            try:
                self.device.rebuild_window()
                self.state_changed.emit("window rebuilt")
            except Exception as e:
                self.state_changed.emit(f"error: {e}")
            return
        QtCore.QMetaObject.invokeMethod(self.worker, "rebuild", QtCore.Qt.QueuedConnection)

    def apply_pattern(self, source, mode, scale_mode, comp, comp_weight, flip_h, flip_v, lens_enable, lens_z, lens_aperture):
        try:
            slm_w, slm_h = self.device.get_size()
            if isinstance(source, tuple):
                amp, phase = source
                phase = to_phase(phase)
            else:
                phase = to_phase(source)
            phase = scale_image(phase, slm_w, slm_h, mode=scale_mode)

            if lens_enable:
                phase += lens_phase(slm_w, slm_h, lens_z, lens_aperture)

            if comp is not None:
                phase = apply_compensation(phase, comp, comp_weight)
            if flip_h or flip_v:
                phase = apply_flip(phase, flip_h, flip_v)

            phase = wrap_phase(phase)

            if mode == "hologram":
                amp = np.ones_like(phase)
                phase = generate_hologram(amp, phase, period=8)
                phase = wrap_phase(phase)

            self.preview_ready.emit(phase)
            data = quantize_phase(phase, bits=8)
            if self._mock:
                self.device.show(data)
            else:
                QtCore.QMetaObject.invokeMethod(self.worker, "show", QtCore.Qt.QueuedConnection, QtCore.Q_ARG(object, data))
        except Exception as e:
            self.state_changed.emit(f"error: {e}")
