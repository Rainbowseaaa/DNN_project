from PySide6 import QtWidgets
from app.utils.screen_manager import ScreenManager


class ScreenMappingWidget(QtWidgets.QGroupBox):
    def __init__(self, screen_manager: ScreenManager, parent=None):
        super().__init__("Screen Mapping", parent)
        self.screen_manager = screen_manager

        layout = QtWidgets.QVBoxLayout(self)
        self.list = QtWidgets.QListWidget()
        layout.addWidget(self.list)

        form = QtWidgets.QFormLayout()
        self.combo_ui = QtWidgets.QComboBox()
        self.combo_slm1 = QtWidgets.QComboBox()
        self.combo_slm2 = QtWidgets.QComboBox()
        form.addRow("UI Screen", self.combo_ui)
        form.addRow("SLM1 Screen", self.combo_slm1)
        form.addRow("SLM2 Screen", self.combo_slm2)
        layout.addLayout(form)

        btns = QtWidgets.QHBoxLayout()
        self.btn_refresh = QtWidgets.QPushButton("Refresh")
        self.btn_blink = QtWidgets.QPushButton("Blink Test")
        self.btn_save = QtWidgets.QPushButton("Save Mapping")
        btns.addWidget(self.btn_refresh)
        btns.addWidget(self.btn_blink)
        btns.addWidget(self.btn_save)
        layout.addLayout(btns)

        self.status = QtWidgets.QLabel("")
        layout.addWidget(self.status)

        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_blink.clicked.connect(self.blink)
        self.btn_save.clicked.connect(self.save)

        self.refresh()
        self.load_saved()

    def refresh(self):
        screens = self.screen_manager.enumerate_screens()
        self.list.clear()
        self.combo_ui.clear()
        self.combo_slm1.clear()
        self.combo_slm2.clear()
        for s in screens:
            desc = f"{s['index']} | {s['name']} | {s['width']}x{s['height']} @ ({s['x']},{s['y']})"
            if s.get("is_primary"):
                desc += " [Primary]"
            self.list.addItem(desc)
            self.combo_ui.addItem(desc, s['index'])
            self.combo_slm1.addItem(desc, s['index'])
            self.combo_slm2.addItem(desc, s['index'])

        changed = self.screen_manager.mapping_needs_review(screens)
        if changed:
            self.status.setText("Screen layout changed. Please re-confirm mapping.")
        else:
            self.status.setText("")

    def blink(self):
        index = self.combo_slm1.currentData()
        if index is None:
            return
        self.screen_manager.blink_screen(index)

    def save(self):
        ui = self.combo_ui.currentData()
        slm1 = self.combo_slm1.currentData()
        slm2 = self.combo_slm2.currentData()
        if slm1 == slm2:
            self.status.setText("SLM1 and SLM2 cannot be the same screen.")
            return
        mapping = {"ui": ui, "slm1": slm1, "slm2": slm2}
        self.screen_manager.save_mapping(mapping)
        self.status.setText("Mapping saved.")

    def load_saved(self):
        mapping = self.screen_manager.load_mapping()
        if not mapping:
            return
        self._set_combo(self.combo_ui, mapping.get("ui"))
        self._set_combo(self.combo_slm1, mapping.get("slm1"))
        self._set_combo(self.combo_slm2, mapping.get("slm2"))

    def _set_combo(self, combo, value):
        if value is None:
            return
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)
