from PySide6 import QtWidgets, QtCore
from app.ui.screen_mapping_widget import ScreenMappingWidget
from app.ui.slm1_panel import Slm1Panel
from app.ui.slm2_calibration_panel import Slm2CalibrationPanel
from app.ui.camera_panel import CameraPanel


class CalibrationPage(QtWidgets.QWidget):
    def __init__(self, screen_manager, slm1_controller, slm2_controller, camera_controller, calibration_controller, parent=None):
        super().__init__(parent)
        layout = QtWidgets.QVBoxLayout(self)

        self.screen_mapping = ScreenMappingWidget(screen_manager=screen_manager)
        layout.addWidget(self.screen_mapping)

        splitter = QtWidgets.QSplitter()
        splitter.setOrientation(QtCore.Qt.Horizontal)

        self.slm1_panel = Slm1Panel(slm1_controller=slm1_controller, title="SLM1 (UPO)")
        self.slm2_panel = Slm2CalibrationPanel(
            slm2_controller=slm2_controller,
            camera_controller=camera_controller,
            calibration_controller=calibration_controller,
            title="SLM2 Calibration",
        )
        self.camera_panel = CameraPanel(camera_controller=camera_controller, title="Camera")

        splitter.addWidget(self.slm1_panel)
        splitter.addWidget(self.slm2_panel)
        splitter.addWidget(self.camera_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 1)

        layout.addWidget(splitter)
