from PySide6 import QtWidgets
from app.ui.load_page import LoadPage
from app.ui.calibration_page import CalibrationPage
from app.controllers.slm1_controller import Slm1Controller
from app.controllers.slm2_controller import Slm2Controller
from app.controllers.camera_controller import CameraController
from app.controllers.calibration_controller import CalibrationController
from app.utils.screen_manager import ScreenManager


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, mock=False, parent=None):
        super().__init__(parent)
        self.setWindowTitle("SLM + Camera Control")

        self.screen_manager = ScreenManager()
        self.slm1_controller = Slm1Controller(screen_manager=self.screen_manager, mock=mock)
        self.slm2_controller = Slm2Controller(screen_manager=self.screen_manager, mock=mock)
        self.camera_controller = CameraController(mock=mock)
        self.calibration_controller = CalibrationController(
            slm2_controller=self.slm2_controller,
            camera_controller=self.camera_controller,
        )

        self.tabs = QtWidgets.QTabWidget()
        self.load_page = LoadPage(
            screen_manager=self.screen_manager,
            slm1_controller=self.slm1_controller,
            slm2_controller=self.slm2_controller,
            camera_controller=self.camera_controller,
        )
        self.calibration_page = CalibrationPage(
            screen_manager=self.screen_manager,
            slm1_controller=self.slm1_controller,
            slm2_controller=self.slm2_controller,
            camera_controller=self.camera_controller,
            calibration_controller=self.calibration_controller,
        )

        self.tabs.addTab(self.load_page, "Load")
        self.tabs.addTab(self.calibration_page, "Calibration")

        self.setCentralWidget(self.tabs)
