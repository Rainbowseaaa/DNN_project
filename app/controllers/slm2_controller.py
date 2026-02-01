from PySide6 import QtCore
from app.devices.holoeye_slm import HoloeyeSlmDevice
from app.utils.image_pipeline import (
    apply_compensation,
    apply_flip,
    wrap_phase,
    to_phase,
    composite_regions,
)


class Slm2Worker(QtCore.QObject):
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
    def show(self, phase):
        try:
            self.device.show(phase)
        except Exception as e:
            self.error.emit(str(e))


class Slm2Controller(QtCore.QObject):
    state_changed = QtCore.Signal(str)
    preview_ready = QtCore.Signal(object)

    def __init__(self, screen_manager, mock=False, parent=None):
        super().__init__(parent)
        self.screen_manager = screen_manager
        self.device = HoloeyeSlmDevice(screen_manager=screen_manager, mock=mock)
        self._state = "idle"
        self._mock = mock
        self.worker = None
        self.thread = None
        if not mock:
            self.worker = Slm2Worker(self.device)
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

    def default_regions(self):
        w, h = self.device.get_size()
        rw = w // 3
        rh = h // 3
        centers = [
            (w // 4, h // 3),
            (3 * w // 4, h // 3),
            (w // 4, 2 * h // 3),
            (3 * w // 4, 2 * h // 3),
        ]
        return [{"cx": cx, "cy": cy, "w": rw, "h": rh} for cx, cy in centers]

    def apply_regions(self, source, regions, scale_mode, comp, flip_h, flip_v, fill_all=False):
        try:
            slm_w, slm_h = self.device.get_size()
            phase = to_phase(source)
            if fill_all:
                regions = self.default_regions()
            comp_phase = to_phase(comp) if comp is not None else None
            composite = composite_regions(phase, regions, slm_w, slm_h, scale_mode)
            if comp_phase is not None:
                composite = apply_compensation(composite, comp_phase, 1.0)
            if flip_h or flip_v:
                composite = apply_flip(composite, flip_h, flip_v)
            composite = wrap_phase(composite)
            self.preview_ready.emit(composite)
            self.show_phase(composite)
        except Exception as e:
            self.state_changed.emit(f"error: {e}")

    def show_phase(self, phase):
        if self._mock:
            self.device.show(phase)
        else:
            QtCore.QMetaObject.invokeMethod(self.worker, "show", QtCore.Qt.QueuedConnection, QtCore.Q_ARG(object, phase))
