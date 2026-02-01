import json
import os
from PySide6 import QtWidgets, QtCore


class ScreenManager:
    def __init__(self, config_path=None):
        self.config_path = config_path or os.path.join("configs", "screen_mapping.json")
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        self._last_snapshot = None

    def enumerate_screens(self):
        screens = []
        for idx, s in enumerate(QtWidgets.QApplication.screens()):
            g = s.geometry()
            screens.append({
                "index": idx,
                "name": s.name(),
                "width": g.width(),
                "height": g.height(),
                "x": g.x(),
                "y": g.y(),
                "is_primary": s == QtWidgets.QApplication.primaryScreen(),
            })
        self._last_snapshot = screens
        return screens

    def save_mapping(self, mapping):
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump({"mapping": mapping, "snapshot": self._last_snapshot}, f, indent=2)

    def load_mapping(self):
        if not os.path.exists(self.config_path):
            return {}
        with open(self.config_path, "r", encoding="utf-8") as f:
            return json.load(f).get("mapping", {})

    def mapping_needs_review(self, screens):
        if not os.path.exists(self.config_path):
            return False
        with open(self.config_path, "r", encoding="utf-8") as f:
            saved = json.load(f).get("snapshot", [])
        if len(saved) != len(screens):
            return True
        for s0, s1 in zip(saved, screens):
            if (s0["name"], s0["width"], s0["height"], s0["x"], s0["y"]) != (
                s1["name"], s1["width"], s1["height"], s1["x"], s1["y"]
            ):
                return True
        return False

    def blink_screen(self, index, duration_ms=2000):
        screens = QtWidgets.QApplication.screens()
        if index >= len(screens):
            return
        screen = screens[index]
        w = QtWidgets.QWidget()
        w.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowStaysOnTopHint)
        w.setGeometry(screen.geometry())
        w.show()
        palette = w.palette()
        palette.setColor(w.backgroundRole(), QtCore.Qt.white)
        w.setPalette(palette)
        w.setAutoFillBackground(True)

        def toggle():
            nonlocal palette
            color = QtCore.Qt.black if palette.color(w.backgroundRole()) == QtCore.Qt.white else QtCore.Qt.white
            palette.setColor(w.backgroundRole(), color)
            w.setPalette(palette)

        timer = QtCore.QTimer()
        timer.timeout.connect(toggle)
        timer.start(250)

        QtCore.QTimer.singleShot(duration_ms, w.close)
