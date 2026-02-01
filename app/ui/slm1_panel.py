from PySide6 import QtWidgets
from app.ui.widgets import ImagePreviewWidget, SectionTitle
from app.utils.image_pipeline import load_image


class Slm1Panel(QtWidgets.QGroupBox):
    def __init__(self, slm1_controller, title="SLM1", parent=None):
        super().__init__(title, parent)
        self.slm1_controller = slm1_controller
        self.current_image = None

        layout = QtWidgets.QVBoxLayout(self)

        layout.addWidget(SectionTitle("Device"))
        btns = QtWidgets.QHBoxLayout()
        self.btn_init = QtWidgets.QPushButton("Init")
        self.btn_close = QtWidgets.QPushButton("Close")
        self.btn_rebuild = QtWidgets.QPushButton("Rebuild Window")
        btns.addWidget(self.btn_init)
        btns.addWidget(self.btn_close)
        btns.addWidget(self.btn_rebuild)
        layout.addLayout(btns)

        self.state_label = QtWidgets.QLabel("State: idle")
        layout.addWidget(self.state_label)

        layout.addWidget(SectionTitle("Source"))
        self.source_file = QtWidgets.QLineEdit()
        self.btn_browse = QtWidgets.QPushButton("Browse")
        file_row = QtWidgets.QHBoxLayout()
        file_row.addWidget(self.source_file)
        file_row.addWidget(self.btn_browse)
        layout.addLayout(file_row)

        self.mode_direct = QtWidgets.QRadioButton("Direct")
        self.mode_holo = QtWidgets.QRadioButton("Hologram")
        self.mode_direct.setChecked(True)
        mode_row = QtWidgets.QHBoxLayout()
        mode_row.addWidget(self.mode_direct)
        mode_row.addWidget(self.mode_holo)
        layout.addLayout(mode_row)

        layout.addWidget(SectionTitle("LG Beam Generation"))
        form = QtWidgets.QFormLayout()
        self.lg_w0 = QtWidgets.QDoubleSpinBox()
        self.lg_w0.setRange(1e-6, 1.0)
        self.lg_w0.setValue(1e-3)
        self.lg_p = QtWidgets.QSpinBox()
        self.lg_p.setRange(0, 20)
        self.lg_l = QtWidgets.QSpinBox()
        self.lg_l.setRange(-20, 20)
        self.lg_l.setValue(1)
        self.lg_n = QtWidgets.QSpinBox()
        self.lg_n.setRange(64, 4096)
        self.lg_n.setValue(512)
        form.addRow("w0 (m)", self.lg_w0)
        form.addRow("p", self.lg_p)
        form.addRow("l", self.lg_l)
        form.addRow("N", self.lg_n)
        layout.addLayout(form)

        self.btn_gen_lg = QtWidgets.QPushButton("Generate LG")
        layout.addWidget(self.btn_gen_lg)

        layout.addWidget(SectionTitle("Lens Phase"))
        self.chk_lens = QtWidgets.QCheckBox("Enable lens phase")
        self.lens_z = QtWidgets.QDoubleSpinBox()
        self.lens_z.setRange(1e-4, 10.0)
        self.lens_z.setValue(0.5)
        self.lens_aperture = QtWidgets.QDoubleSpinBox()
        self.lens_aperture.setRange(1e-4, 0.05)
        self.lens_aperture.setValue(0.01)
        lens_form = QtWidgets.QFormLayout()
        lens_form.addRow(self.chk_lens)
        lens_form.addRow("z (m)", self.lens_z)
        lens_form.addRow("aperture (m)", self.lens_aperture)
        layout.addLayout(lens_form)

        layout.addWidget(SectionTitle("Scaling"))
        self.scale_mode = QtWidgets.QComboBox()
        self.scale_mode.addItems(["fit", "fill", "stretch"])
        layout.addWidget(self.scale_mode)

        layout.addWidget(SectionTitle("Compensation"))
        comp_row = QtWidgets.QHBoxLayout()
        self.comp_path = QtWidgets.QLineEdit()
        self.btn_comp = QtWidgets.QPushButton("Load")
        comp_row.addWidget(self.comp_path)
        comp_row.addWidget(self.btn_comp)
        layout.addLayout(comp_row)
        self.comp_enable = QtWidgets.QCheckBox("Enable")
        self.comp_weight = QtWidgets.QDoubleSpinBox()
        self.comp_weight.setRange(0.0, 10.0)
        self.comp_weight.setValue(1.0)
        comp_form = QtWidgets.QFormLayout()
        comp_form.addRow(self.comp_enable)
        comp_form.addRow("Weight", self.comp_weight)
        layout.addLayout(comp_form)

        layout.addWidget(SectionTitle("Flip"))
        flip_row = QtWidgets.QHBoxLayout()
        self.flip_h = QtWidgets.QCheckBox("Horizontal")
        self.flip_v = QtWidgets.QCheckBox("Vertical")
        flip_row.addWidget(self.flip_h)
        flip_row.addWidget(self.flip_v)
        layout.addLayout(flip_row)

        self.btn_apply = QtWidgets.QPushButton("Apply to SLM1")
        layout.addWidget(self.btn_apply)

        self.preview = ImagePreviewWidget("SLM1 Preview")
        layout.addWidget(self.preview)

        self.btn_browse.clicked.connect(self.browse_file)
        self.btn_comp.clicked.connect(self.browse_comp)
        self.btn_init.clicked.connect(self.init_device)
        self.btn_close.clicked.connect(self.close_device)
        self.btn_rebuild.clicked.connect(self.rebuild_window)
        self.btn_apply.clicked.connect(self.apply)
        self.btn_gen_lg.clicked.connect(self.generate_lg)

        self.slm1_controller.state_changed.connect(self.on_state)
        self.slm1_controller.preview_ready.connect(self.preview.set_image)

    def browse_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.bmp *.tif *.tiff *.npy)")
        if path:
            self.source_file.setText(path)

    def browse_comp(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Compensation", "", "Images (*.png *.bmp *.tif *.tiff *.npy)")
        if path:
            self.comp_path.setText(path)

    def init_device(self):
        self.slm1_controller.init_device()

    def close_device(self):
        self.slm1_controller.close_device()

    def rebuild_window(self):
        self.slm1_controller.rebuild_window()

    def generate_lg(self):
        from app.algorithms.lg_beam import generate_lg
        N = self.lg_n.value()
        amp, phase = generate_lg(N, N, self.lg_w0.value(), self.lg_p.value(), self.lg_l.value())
        self.current_image = (amp, phase)
        self.preview.set_image(phase)

    def apply(self):
        source_path = self.source_file.text().strip()
        source = None
        if source_path:
            source = load_image(source_path)
        elif self.current_image is not None:
            source = self.current_image
        if source is None:
            QtWidgets.QMessageBox.warning(self, "SLM1", "No source image or LG data.")
            return

        comp = None
        if self.comp_enable.isChecked() and self.comp_path.text().strip():
            comp = load_image(self.comp_path.text().strip())

        mode = "direct" if self.mode_direct.isChecked() else "hologram"
        self.slm1_controller.apply_pattern(
            source=source,
            mode=mode,
            scale_mode=self.scale_mode.currentText(),
            comp=comp,
            comp_weight=self.comp_weight.value(),
            flip_h=self.flip_h.isChecked(),
            flip_v=self.flip_v.isChecked(),
            lens_enable=self.chk_lens.isChecked(),
            lens_z=self.lens_z.value(),
            lens_aperture=self.lens_aperture.value(),
        )

    def on_state(self, text):
        self.state_label.setText(f"State: {text}")
