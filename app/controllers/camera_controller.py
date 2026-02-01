from PySide6 import QtCore
import time
from app.devices.daheng_camera import DahengCameraDevice, MockCamera
from app.utils.image_pipeline import apply_flip


class SaveTask(QtCore.QRunnable):
    def __init__(self, frame, folder, prefix):
        super().__init__()
        self.frame = frame
        self.folder = folder
        self.prefix = prefix

    def run(self):
        import os
        import numpy as np
        from PIL import Image
        os.makedirs(self.folder, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        base = os.path.join(self.folder, f"{self.prefix}_{timestamp}")
        np.save(base + ".npy", self.frame)
        img = Image.fromarray(self.frame)
        img.save(base + ".png")


class CameraWorker(QtCore.QObject):
    frame_ready = QtCore.Signal(object)
    stats_ready = QtCore.Signal(dict)
    state_changed = QtCore.Signal(str)
    error = QtCore.Signal(str)

    def __init__(self, device):
        super().__init__()
        self.device = device
        self._running = False
        self._flip_h = False
        self._flip_v = False
        self._count = 0
        self._last_time = time.time()

    @QtCore.Slot()
    def start(self):
        self._running = True
        self.state_changed.emit("streaming")
        while self._running:
            try:
                frame = self.device.get_frame()
                if frame is None:
                    continue
                if self._flip_h or self._flip_v:
                    frame = apply_flip(frame, self._flip_h, self._flip_v)
                self.frame_ready.emit(frame)
                self._count += 1
                now = time.time()
                if now - self._last_time >= 1.0:
                    fps = self._count / (now - self._last_time)
                    self.stats_ready.emit({"fps": fps, "shape": frame.shape})
                    self._count = 0
                    self._last_time = now
            except Exception as e:
                self.error.emit(str(e))
                self._running = False

    @QtCore.Slot()
    def stop(self):
        self._running = False
        self.state_changed.emit("stopped")

    def set_flip(self, h, v):
        self._flip_h = h
        self._flip_v = v


class CameraController(QtCore.QObject):
    frame_ready = QtCore.Signal(object)
    stats_ready = QtCore.Signal(dict)
    state_changed = QtCore.Signal(str)

    def __init__(self, mock=False, parent=None):
        super().__init__(parent)
        self.device = MockCamera() if mock else DahengCameraDevice()
        self.worker = CameraWorker(self.device)
        self.thread = QtCore.QThread()
        self.worker.moveToThread(self.thread)
        self.worker.frame_ready.connect(self._on_frame)
        self.worker.stats_ready.connect(self.stats_ready)
        self.worker.state_changed.connect(self.state_changed)
        self.worker.error.connect(self._on_error)
        self.thread.started.connect(self.worker.start)
        self._latest_frame = None
        self._lock = QtCore.QMutex()
        self._pool = QtCore.QThreadPool.globalInstance()

    def connect(self):
        try:
            self.device.open()
            self.state_changed.emit("connected")
        except Exception as e:
            self.state_changed.emit(f"error: {e}")

    def disconnect(self):
        self.stop()
        self.device.close()
        self.state_changed.emit("disconnected")

    def start(self):
        if not self.thread.isRunning():
            self.thread.start()

    def stop(self):
        if self.thread.isRunning():
            self.worker.stop()
            self.thread.quit()
            self.thread.wait()

    def set_exposure(self, value):
        self.device.set_exposure(value)

    def set_gain(self, value):
        self.device.set_gain(value)

    def set_auto_exposure(self, enable: bool):
        self.device.set_auto_exposure(enable)

    def set_auto_gain(self, enable: bool):
        self.device.set_auto_gain(enable)

    def set_roi(self, x, y, w, h):
        self.device.set_roi(x, y, w, h)

    def set_trigger_mode(self, mode: str):
        self.device.set_trigger_mode(mode)

    def software_trigger(self):
        self.device.software_trigger()

    def set_flip(self, h, v):
        self.worker.set_flip(h, v)

    def get_latest_frame(self):
        self._lock.lock()
        frame = self._latest_frame
        self._lock.unlock()
        return frame

    def save_current(self, folder, prefix="frame"):
        frame = self.get_latest_frame()
        if frame is None:
            return
        task = SaveTask(frame.copy(), folder, prefix)
        self._pool.start(task)

    def _on_frame(self, frame):
        self._lock.lock()
        self._latest_frame = frame
        self._lock.unlock()
        self.frame_ready.emit(frame)

    def _on_error(self, err):
        self.state_changed.emit(f"error: {err}")
