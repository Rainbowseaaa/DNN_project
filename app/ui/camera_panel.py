from PySide6 import QtWidgets
from app.ui.widgets import ImagePreviewWidget, SectionTitle


class CameraPanel(QtWidgets.QGroupBox):
    def __init__(self, camera_controller, title="Camera", parent=None):
        super().__init__(title, parent)
        self.camera_controller = camera_controller

        layout = QtWidgets.QVBoxLayout(self)

        layout.addWidget(SectionTitle("Device"))
        btns = QtWidgets.QHBoxLayout()
        self.btn_connect = QtWidgets.QPushButton("Connect")
        self.btn_disconnect = QtWidgets.QPushButton("Disconnect")
        self.btn_start = QtWidgets.QPushButton("Start Stream")
        self.btn_stop = QtWidgets.QPushButton("Stop Stream")
        btns.addWidget(self.btn_connect)
        btns.addWidget(self.btn_disconnect)
        btns.addWidget(self.btn_start)
        btns.addWidget(self.btn_stop)
        layout.addLayout(btns)

        self.state_label = QtWidgets.QLabel("State: idle")
        self.stats_label = QtWidgets.QLabel("FPS: - | Res: -")
        layout.addWidget(self.state_label)
        layout.addWidget(self.stats_label)

        layout.addWidget(SectionTitle("Exposure/Gain"))
        form = QtWidgets.QFormLayout()
        self.exposure = QtWidgets.QDoubleSpinBox()
        self.exposure.setRange(1.0, 1e6)
        self.exposure.setValue(10000)
        self.gain = QtWidgets.QDoubleSpinBox()
        self.gain.setRange(0.0, 24.0)
        self.gain.setValue(0.0)
        self.auto_exp = QtWidgets.QCheckBox("Auto Exposure")
        self.auto_gain = QtWidgets.QCheckBox("Auto Gain")
        self.btn_apply = QtWidgets.QPushButton("Apply")
        form.addRow("Exposure", self.exposure)
        form.addRow("Gain", self.gain)
        form.addRow(self.auto_exp)
        form.addRow(self.auto_gain)
        form.addRow(self.btn_apply)
        layout.addLayout(form)

        layout.addWidget(SectionTitle("ROI"))
        roi_form = QtWidgets.QFormLayout()
        self.roi_x = QtWidgets.QSpinBox()
        self.roi_y = QtWidgets.QSpinBox()
        self.roi_w = QtWidgets.QSpinBox()
        self.roi_h = QtWidgets.QSpinBox()
        self.roi_w.setRange(1, 10000)
        self.roi_h.setRange(1, 10000)
        self.btn_roi = QtWidgets.QPushButton("Apply ROI")
        roi_form.addRow("x", self.roi_x)
        roi_form.addRow("y", self.roi_y)
        roi_form.addRow("w", self.roi_w)
        roi_form.addRow("h", self.roi_h)
        roi_form.addRow(self.btn_roi)
        layout.addLayout(roi_form)

        layout.addWidget(SectionTitle("Trigger"))
        trig_row = QtWidgets.QHBoxLayout()
        self.trigger_mode = QtWidgets.QComboBox()
        self.trigger_mode.addItems(["continuous", "software"])
        self.btn_trigger = QtWidgets.QPushButton("Software Trigger")
        trig_row.addWidget(self.trigger_mode)
        trig_row.addWidget(self.btn_trigger)
        layout.addLayout(trig_row)

        layout.addWidget(SectionTitle("Display"))
        flip_row = QtWidgets.QHBoxLayout()
        self.flip_h = QtWidgets.QCheckBox("Horizontal")
        self.flip_v = QtWidgets.QCheckBox("Vertical")
        flip_row.addWidget(self.flip_h)
        flip_row.addWidget(self.flip_v)
        layout.addLayout(flip_row)

        layout.addWidget(SectionTitle("Save"))
        save_row = QtWidgets.QHBoxLayout()
        self.save_folder = QtWidgets.QLineEdit("configs/captures")
        self.btn_browse = QtWidgets.QPushButton("Browse")
        self.btn_save = QtWidgets.QPushButton("Save Frame")
        save_row.addWidget(self.save_folder)
        save_row.addWidget(self.btn_browse)
        save_row.addWidget(self.btn_save)
        layout.addLayout(save_row)

        self.preview = ImagePreviewWidget("Camera Preview")
        layout.addWidget(self.preview)

        self.btn_connect.clicked.connect(self.camera_controller.connect)
        self.btn_disconnect.clicked.connect(self.camera_controller.disconnect)
        self.btn_start.clicked.connect(self.camera_controller.start)
        self.btn_stop.clicked.connect(self.camera_controller.stop)
        self.btn_apply.clicked.connect(self.apply_params)
        self.btn_roi.clicked.connect(self.apply_roi)
        self.trigger_mode.currentTextChanged.connect(self.on_trigger_mode)
        self.btn_trigger.clicked.connect(self.camera_controller.software_trigger)
        self.flip_h.toggled.connect(self.on_flip)
        self.flip_v.toggled.connect(self.on_flip)
        self.btn_browse.clicked.connect(self.browse_folder)
        self.btn_save.clicked.connect(self.save_frame)

        self.camera_controller.state_changed.connect(self.on_state)
        self.camera_controller.frame_ready.connect(self.on_frame)
        self.camera_controller.stats_ready.connect(self.on_stats)

    def apply_params(self):
        self.camera_controller.set_exposure(self.exposure.value())
        self.camera_controller.set_gain(self.gain.value())
        self.camera_controller.set_auto_exposure(self.auto_exp.isChecked())
        self.camera_controller.set_auto_gain(self.auto_gain.isChecked())

    def apply_roi(self):
        self.camera_controller.set_roi(
            self.roi_x.value(),
            self.roi_y.value(),
            self.roi_w.value(),
            self.roi_h.value(),
        )

    def on_trigger_mode(self, mode):
        self.camera_controller.set_trigger_mode(mode)

    def on_flip(self):
        self.camera_controller.set_flip(self.flip_h.isChecked(), self.flip_v.isChecked())

    def browse_folder(self):
        path = QtWidgets.QFileDialog.getExistingDirectory(self, "Select Folder", self.save_folder.text())
        if path:
            self.save_folder.setText(path)

    def save_frame(self):
        self.camera_controller.save_current(self.save_folder.text().strip() or "configs/captures")

    def on_frame(self, frame):
        self.preview.set_image(frame)

    def on_stats(self, stats):
        shape = stats.get("shape")
        fps = stats.get("fps", 0.0)
        if shape is not None:
            self.stats_label.setText(f"FPS: {fps:.1f} | Res: {shape[1]}x{shape[0]}")

    def on_state(self, text):
        self.state_label.setText(f"State: {text}")
