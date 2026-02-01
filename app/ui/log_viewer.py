from PySide6 import QtWidgets
import pyqtgraph as pg


class HeatmapViewer(QtWidgets.QDialog):
    def __init__(self, data, title="Heatmap", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        layout = QtWidgets.QVBoxLayout(self)
        self._view = pg.ImageView()
        self._view.setImage(data)
        self._view.ui.histogram.hide()
        layout.addWidget(self._view)


class CurveViewer(QtWidgets.QDialog):
    def __init__(self, x, y, title="Curve", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        layout = QtWidgets.QVBoxLayout(self)
        plot = pg.PlotWidget()
        plot.plot(x, y, pen='y')
        plot.showGrid(x=True, y=True)
        layout.addWidget(plot)
