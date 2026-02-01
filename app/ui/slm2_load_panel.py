from PySide6 import QtWidgets
from app.ui.widgets import ImagePreviewWidget, SectionTitle
from app.utils.image_pipeline import load_image


class Slm2LoadPanel(QtWidgets.QGroupBox):
    def __init__(self, slm2_controller, title="SLM2", parent=None):
        super().__init__(title, parent)
        self.slm2_controller = slm2_controller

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

        layout.addWidget(SectionTitle("Region Settings"))
        self.table = QtWidgets.QTableWidget(4, 6)
        self.table.setHorizontalHeaderLabels(["cx", "cy", "w", "h", "flipH", "flipV"])
        for r in range(4):
            for c in range(4):
                self.table.setItem(r, c, QtWidgets.QTableWidgetItem("0"))
            self.table.setItem(r, 4, QtWidgets.QTableWidgetItem("0"))
            self.table.setItem(r, 5, QtWidgets.QTableWidgetItem("0"))
        layout.addWidget(self.table)

        btn_region = QtWidgets.QHBoxLayout()
        self.btn_default = QtWidgets.QPushButton("Default Layout")
        self.btn_fill = QtWidgets.QPushButton("Fill 4 Regions")
        btn_region.addWidget(self.btn_default)
        btn_region.addWidget(self.btn_fill)
        layout.addLayout(btn_region)

        layout.addWidget(SectionTitle("Image Source"))
        src_row = QtWidgets.QHBoxLayout()
        self.src_path = QtWidgets.QLineEdit()
        self.btn_browse = QtWidgets.QPushButton("Browse")
        src_row.addWidget(self.src_path)
        src_row.addWidget(self.btn_browse)
        layout.addLayout(src_row)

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
        layout.addWidget(self.comp_enable)

        layout.addWidget(SectionTitle("Overall Flip"))
        flip_row = QtWidgets.QHBoxLayout()
        self.flip_h = QtWidgets.QCheckBox("Horizontal")
        self.flip_v = QtWidgets.QCheckBox("Vertical")
        flip_row.addWidget(self.flip_h)
        flip_row.addWidget(self.flip_v)
        layout.addLayout(flip_row)

        self.btn_apply = QtWidgets.QPushButton("Apply to SLM2")
        layout.addWidget(self.btn_apply)

        self.preview = ImagePreviewWidget("SLM2 Preview")
        layout.addWidget(self.preview)

        self.btn_browse.clicked.connect(self.browse_file)
        self.btn_comp.clicked.connect(self.browse_comp)
        self.btn_init.clicked.connect(self.init_device)
        self.btn_close.clicked.connect(self.close_device)
        self.btn_rebuild.clicked.connect(self.rebuild_window)
        self.btn_apply.clicked.connect(self.apply)
        self.btn_default.clicked.connect(self.set_default_layout)
        self.btn_fill.clicked.connect(self.fill_all_regions)

        self.slm2_controller.state_changed.connect(self.on_state)
        self.slm2_controller.preview_ready.connect(self.preview.set_image)

    def browse_file(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.bmp *.tif *.tiff *.npy)")
        if path:
            self.src_path.setText(path)

    def browse_comp(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Compensation", "", "Images (*.png *.bmp *.tif *.tiff *.npy)")
        if path:
            self.comp_path.setText(path)

    def init_device(self):
        self.slm2_controller.init_device()

    def close_device(self):
        self.slm2_controller.close_device()

    def rebuild_window(self):
        self.slm2_controller.rebuild_window()

    def set_default_layout(self):
        layout = self.slm2_controller.default_regions()
        for r, reg in enumerate(layout):
            self.table.setItem(r, 0, QtWidgets.QTableWidgetItem(str(reg['cx'])))
            self.table.setItem(r, 1, QtWidgets.QTableWidgetItem(str(reg['cy'])))
            self.table.setItem(r, 2, QtWidgets.QTableWidgetItem(str(reg['w'])))
            self.table.setItem(r, 3, QtWidgets.QTableWidgetItem(str(reg['h'])))
            self.table.setItem(r, 4, QtWidgets.QTableWidgetItem("0"))
            self.table.setItem(r, 5, QtWidgets.QTableWidgetItem("0"))

    def fill_all_regions(self):
        self.apply(fill_all=True)

    def _read_regions(self):
        regions = []
        for r in range(4):
            try:
                cx = int(self.table.item(r, 0).text())
                cy = int(self.table.item(r, 1).text())
                w = int(self.table.item(r, 2).text())
                h = int(self.table.item(r, 3).text())
                fh = int(self.table.item(r, 4).text())
                fv = int(self.table.item(r, 5).text())
            except Exception:
                continue
            regions.append({"cx": cx, "cy": cy, "w": w, "h": h, "flip_h": bool(fh), "flip_v": bool(fv)})
        return regions

    def apply(self, fill_all=False):
        source_path = self.src_path.text().strip()
        if not source_path:
            QtWidgets.QMessageBox.warning(self, "SLM2", "No source image.")
            return
        source = load_image(source_path)
        comp = None
        if self.comp_enable.isChecked() and self.comp_path.text().strip():
            comp = load_image(self.comp_path.text().strip())
        regions = self._read_regions()
        self.slm2_controller.apply_regions(
            source=source,
            regions=regions,
            scale_mode=self.scale_mode.currentText(),
            comp=comp,
            flip_h=self.flip_h.isChecked(),
            flip_v=self.flip_v.isChecked(),
            fill_all=fill_all,
        )

    def on_state(self, text):
        self.state_label.setText(f"State: {text}")
