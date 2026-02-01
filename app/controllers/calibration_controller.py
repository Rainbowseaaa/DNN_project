from PySide6 import QtCore
import numpy as np
from app.utils.logger_store import CalibrationLogger
from app.algorithms.lens_phase import lens_phase
from app.utils.image_pipeline import apply_compensation, apply_flip, wrap_phase


class CalibrationWorker(QtCore.QObject):
    log_ready = QtCore.Signal(dict)
    preview_phase = QtCore.Signal(object)
    state_changed = QtCore.Signal(str)

    def __init__(self, slm2_controller, camera_controller, logger):
        super().__init__()
        self.slm2_controller = slm2_controller
        self.camera_controller = camera_controller
        self.logger = logger
        self._stop = False

    @QtCore.Slot()
    def stop(self):
        self._stop = True

    @QtCore.Slot(dict)
    def center_scan(self, params):
        self._stop = False
        w, h = self.slm2_controller.device.get_size()
        cx0 = params["cx0"]
        cy0 = params["cy0"]
        dx = params["dx_range"]
        dy = params["dy_range"]
        step = params["step"]
        win_w = params["win_w"]
        win_h = params["win_h"]
        period = params["period"]
        comp = params.get("comp")
        flip_h = params.get("flip_h", False)
        flip_v = params.get("flip_v", False)

        xs = list(range(cx0 - dx, cx0 + dx + 1, step))
        ys = list(range(cy0 - dy, cy0 + dy + 1, step))
        heatmap = np.zeros((len(ys), len(xs)), dtype=np.float32)

        for yi, y in enumerate(ys):
            for xi, x in enumerate(xs):
                if self._stop:
                    self.state_changed.emit("stopped")
                    return
                phase = self._center_pattern(w, h, x, y, win_w, win_h, period)
                if comp is not None:
                    phase = apply_compensation(phase, comp, 1.0)
                if flip_h or flip_v:
                    phase = apply_flip(phase, flip_h, flip_v)
                phase = wrap_phase(phase)
                self.slm2_controller.show_phase(phase)
                self.preview_phase.emit(phase)
                frame = self.camera_controller.get_latest_frame()
                metric = float(np.sum(frame)) if frame is not None else 0.0
                heatmap[yi, xi] = metric
        best_idx = np.unravel_index(np.argmax(heatmap), heatmap.shape)
        best = (xs[best_idx[1]], ys[best_idx[0]])
        entry = self.logger.add_center_log(heatmap, best)
        self.log_ready.emit(entry)

    @QtCore.Slot(dict)
    def distance_scan(self, params):
        self._stop = False
        w, h = self.slm2_controller.device.get_size()
        z0 = params["z0"]
        z_range = params["z_range"]
        z_step = params["z_step"]
        comp = params.get("comp")
        flip_h = params.get("flip_h", False)
        flip_v = params.get("flip_v", False)
        zs = np.arange(z0 - z_range, z0 + z_range + z_step, z_step)
        metrics = []
        for z in zs:
            if self._stop:
                self.state_changed.emit("stopped")
                return
            phase = lens_phase(w, h, z, aperture=0.01)
            if comp is not None:
                phase = apply_compensation(phase, comp, 1.0)
            if flip_h or flip_v:
                phase = apply_flip(phase, flip_h, flip_v)
            phase = wrap_phase(phase)
            self.slm2_controller.show_phase(phase)
            self.preview_phase.emit(phase)
            frame = self.camera_controller.get_latest_frame()
            metric = float(np.sum(frame)) if frame is not None else 0.0
            metrics.append(metric)
        data = {"z": zs, "metric": np.array(metrics)}
        best_idx = int(np.argmax(metrics)) if metrics else 0
        best_z = float(zs[best_idx]) if len(zs) else 0.0
        entry = self.logger.add_distance_log(data, best_z)
        self.log_ready.emit(entry)

    def _center_pattern(self, w, h, cx, cy, win_w, win_h, period):
        phase = np.zeros((h, w), dtype=np.float32)
        xx = np.arange(w)
        grating = (2 * np.pi * xx / float(period)).astype(np.float32)
        phase[:] = grating
        x0 = max(0, int(cx - win_w // 2))
        x1 = min(w, int(cx + win_w // 2))
        y0 = max(0, int(cy - win_h // 2))
        y1 = min(h, int(cy + win_h // 2))
        phase[y0:y1, x0:x1] = 0.0
        return phase


class CalibrationController(QtCore.QObject):
    log_added = QtCore.Signal(dict)

    def __init__(self, slm2_controller, camera_controller, parent=None):
        super().__init__(parent)
        self.logger = CalibrationLogger()
        self.worker = CalibrationWorker(slm2_controller, camera_controller, self.logger)
        self.thread = QtCore.QThread()
        self.worker.moveToThread(self.thread)
        self.worker.log_ready.connect(self.log_added)
        self.thread.start()

    def start_center_scan(self, params):
        QtCore.QMetaObject.invokeMethod(self.worker, "center_scan", QtCore.Qt.QueuedConnection, QtCore.Q_ARG(dict, params))

    def start_distance_scan(self, params):
        QtCore.QMetaObject.invokeMethod(self.worker, "distance_scan", QtCore.Qt.QueuedConnection, QtCore.Q_ARG(dict, params))

    def stop(self):
        QtCore.QMetaObject.invokeMethod(self.worker, "stop", QtCore.Qt.QueuedConnection)
