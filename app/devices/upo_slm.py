import os
from app.utils.mock_slm_window import MockSlmWindow


class UpoSlmDevice:
    def __init__(self, screen_manager, mock=False):
        self.screen_manager = screen_manager
        self.mock = mock
        self._slm = None
        self._screen_index = None
        self._window = None

    def open(self):
        mapping = self.screen_manager.load_mapping()
        if "slm1" not in mapping:
            raise RuntimeError("SLM1 screen not mapped")
        self._screen_index = mapping.get("slm1", 1)
        if self.mock:
            self._open_mock()
            return
        self._ensure_sdk()
        from UPO_SLM_80Rplus.SLM_UPOLabs import SLM_UP
        self._slm = SLM_UP()
        self._slm.Open_window(self._screen_index)

    def close(self):
        if self.mock:
            if self._window:
                self._window.close()
            return
        if self._slm is not None and self._screen_index is not None:
            self._slm.Close_window(self._screen_index)

    def rebuild_window(self):
        self.close()
        self.open()

    def get_size(self):
        if self.mock:
            if self._window:
                return self._window.width(), self._window.height()
            return (1920, 1080)
        if self._slm is None:
            return (1920, 1080)
        return self._slm.Get_size(self._screen_index)

    def show(self, data):
        if self.mock:
            if self._window:
                self._window.set_image(data)
            return
        if self._slm is None:
            raise RuntimeError("SLM1 not initialized")
        self._slm.Disp_Data_Int(data, self._screen_index, bits=8)

    def _open_mock(self):
        self._window = MockSlmWindow(self._screen_index, title="SLM1 Mock")
        self._window.show_fullscreen()

    def _ensure_sdk(self):
        dll = os.path.join(os.getcwd(), "HDSLMFunc.dll")
        if not os.path.exists(dll):
            raise FileNotFoundError("HDSLMFunc.dll not found in project root")
