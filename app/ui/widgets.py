from PySide6 import QtWidgets
import pyqtgraph as pg
import numpy as np


class ImagePreviewWidget(QtWidgets.QWidget):
    def __init__(self, title="Preview", parent=None):
        super().__init__(parent)
        self._title = QtWidgets.QLabel(title)
        self._view = pg.ImageView()
        self._view.ui.histogram.hide()
        self._view.ui.roiBtn.hide()
        self._view.ui.menuBtn.hide()
        self._view.getView().setAspectLocked(True)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self._title)
        layout.addWidget(self._view)

    def set_image(self, img, auto_levels=True):
        if img is None:
            return
        if img.ndim == 3:
            img = img[..., 0]
        self._view.setImage(img, autoLevels=auto_levels)

    def set_title(self, title):
        self._title.setText(title)


class SectionTitle(QtWidgets.QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet("font-weight: bold;")
