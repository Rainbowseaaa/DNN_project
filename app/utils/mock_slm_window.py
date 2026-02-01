from PySide6 import QtWidgets, QtGui, QtCore
import numpy as np


class MockSlmWindow(QtWidgets.QWidget):
    def __init__(self, screen_index, title="Mock SLM"):
        super().__init__()
        self.setWindowTitle(title)
        self.label = QtWidgets.QLabel()
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.label)
        self.screen_index = screen_index

    def show_fullscreen(self):
        screen = QtWidgets.QApplication.screens()[self.screen_index]
        self.setGeometry(screen.geometry())
        self.showFullScreen()

    def set_image(self, data):
        if data is None:
            return
        if data.ndim == 2:
            h, w = data.shape
            img = data
            if img.dtype != np.uint8:
                img = (255 * (img - img.min()) / (img.max() - img.min() + 1e-9)).astype(np.uint8)
            qimg = QtGui.QImage(img.data, w, h, w, QtGui.QImage.Format_Grayscale8)
        else:
            h, w = data.shape[:2]
            qimg = QtGui.QImage(data.data, w, h, w * 3, QtGui.QImage.Format_RGB888)
        pix = QtGui.QPixmap.fromImage(qimg)
        self.label.setPixmap(pix)
