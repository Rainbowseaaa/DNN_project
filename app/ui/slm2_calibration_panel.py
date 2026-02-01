from PySide6 import QtWidgets
from app.ui.widgets import ImagePreviewWidget, SectionTitle
from app.ui.log_viewer import HeatmapViewer, CurveViewer
from app.utils.image_pipeline import load_image


class Slm2CalibrationPanel(QtWidgets.QGroupBox):
    def __init__(self, slm2_controller, camera_controller, calibration_controller, title="SLM2 Calibration", parent=None):
        super().__init__(title, parent)
        self.slm2_controller = slm2_controller
        self.camera_controller = camera_controller
        self.calibration_controller = calibration_controller

        layout = QtWidgets.QVBoxLayout(self)

        layout.addWidget(SectionTitle("Compensation / Flip"))
        comp_row = QtWidgets.QHBoxLayout()
        self.comp_path = QtWidgets.QLineEdit()
        self.btn_comp = QtWidgets.QPushButton("Load")
        comp_row.addWidget(self.comp_path)
        comp_row.addWidget(self.btn_comp)
        layout.addLayout(comp_row)
        flip_row = QtWidgets.QHBoxLayout()
        self.flip_h = QtWidgets.QCheckBox("Horizontal")
        self.flip_v = QtWidgets.QCheckBox("Vertical")
        flip_row.addWidget(self.flip_h)
        flip_row.addWidget(self.flip_v)
        layout.addLayout(flip_row)

        layout.addWidget(SectionTitle("Center Calibration"))
        form = QtWidgets.QFormLayout()
        self.cx0 = QtWidgets.QSpinBox()
        self.cy0 = QtWidgets.QSpinBox()
        self.dx = QtWidgets.QSpinBox()
        self.dy = QtWidgets.QSpinBox()
        self.step = QtWidgets.QSpinBox()
        self.win_w = QtWidgets.QSpinBox()
        self.win_h = QtWidgets.QSpinBox()
        self.period = QtWidgets.QSpinBox()
        self.period.setValue(8)
        form.addRow("cx0", self.cx0)
        form.addRow("cy0", self.cy0)
        form.addRow("dx range", self.dx)
        form.addRow("dy range", self.dy)
        form.addRow("step", self.step)
        form.addRow("win_w", self.win_w)
        form.addRow("win_h", self.win_h)
        form.addRow("grating period", self.period)
        layout.addLayout(form)

        self.btn_center = QtWidgets.QPushButton("Start Center Scan")
        self.btn_center_stop = QtWidgets.QPushButton("Stop")
        row = QtWidgets.QHBoxLayout()
        row.addWidget(self.btn_center)
        row.addWidget(self.btn_center_stop)
        layout.addLayout(row)

        layout.addWidget(SectionTitle("Distance Calibration"))
        form2 = QtWidgets.QFormLayout()
        self.z0 = QtWidgets.QDoubleSpinBox()
        self.z0.setRange(1e-4, 10.0)
        self.z_range = QtWidgets.QDoubleSpinBox()
        self.z_range.setRange(1e-4, 10.0)
        self.z_step = QtWidgets.QDoubleSpinBox()
        self.z_step.setRange(1e-4, 2.0)
        self.z0.setValue(0.5)
        self.z_range.setValue(0.2)
        self.z_step.setValue(0.02)
        form2.addRow("z0", self.z0)
        form2.addRow("z range", self.z_range)
        form2.addRow("z step", self.z_step)
        layout.addLayout(form2)

        self.btn_dist = QtWidgets.QPushButton("Start Distance Scan")
        self.btn_dist_stop = QtWidgets.QPushButton("Stop")
        row2 = QtWidgets.QHBoxLayout()
        row2.addWidget(self.btn_dist)
        row2.addWidget(self.btn_dist_stop)
        layout.addLayout(row2)

        layout.addWidget(SectionTitle("Logs"))
        self.log_list = QtWidgets.QListWidget()
        layout.addWidget(self.log_list)

        self.preview = ImagePreviewWidget("SLM2 Preview")
        layout.addWidget(self.preview)

        self.btn_comp.clicked.connect(self.browse_comp)
        self.btn_center.clicked.connect(self.start_center)
        self.btn_center_stop.clicked.connect(self.calibration_controller.stop)
        self.btn_dist.clicked.connect(self.start_distance)
        self.btn_dist_stop.clicked.connect(self.calibration_controller.stop)
        self.log_list.itemClicked.connect(self.open_log)

        self.slm2_controller.preview_ready.connect(self.preview.set_image)
        self.calibration_controller.log_added.connect(self.add_log_item)

    def browse_comp(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Compensation", "", "Images (*.png *.bmp *.tif *.tiff *.npy)")
        if path:
            self.comp_path.setText(path)

    def _read_comp(self):
        if not self.comp_path.text().strip():
            return None
        return load_image(self.comp_path.text().strip())

    def start_center(self):
        params = {
            "cx0": self.cx0.value(),
            "cy0": self.cy0.value(),
            "dx_range": self.dx.value(),
            "dy_range": self.dy.value(),
            "step": self.step.value() or 1,
            "win_w": self.win_w.value() or 20,
            "win_h": self.win_h.value() or 20,
            "period": self.period.value() or 8,
            "comp": self._read_comp(),
            "flip_h": self.flip_h.isChecked(),
            "flip_v": self.flip_v.isChecked(),
        }
        self.calibration_controller.start_center_scan(params)

    def start_distance(self):
        params = {
            "z0": self.z0.value(),
            "z_range": self.z_range.value(),
            "z_step": self.z_step.value(),
            "comp": self._read_comp(),
            "flip_h": self.flip_h.isChecked(),
            "flip_v": self.flip_v.isChecked(),
        }
        self.calibration_controller.start_distance_scan(params)

    def add_log_item(self, entry):
        self.log_list.addItem(f"#{entry['id']} {entry['type']} {entry['summary']}")

    def open_log(self, item):
        entry = self.calibration_controller.logger.get_entry_by_text(item.text())
        if not entry:
            return
        if entry["type"] == "center":
            dlg = HeatmapViewer(entry["data"], title="Center Scan Heatmap", parent=self)
            dlg.exec()
        else:
            dlg = CurveViewer(entry["data"]["z"], entry["data"]["metric"], title="Distance Scan", parent=self)
            dlg.exec()
