import os
import sys
import numpy as np
from app.utils.mock_slm_window import MockSlmWindow


class HoloeyeSlmDevice:
    def __init__(self, screen_manager, mock=False):
        self.screen_manager = screen_manager
        self.mock = mock
        self._slm = None
        self._window = None

    def open(self):
        mapping = self.screen_manager.load_mapping()
        if "slm2" not in mapping:
            raise RuntimeError("SLM2 screen not mapped")
        if self.mock:
            self._open_mock(mapping.get("slm2", 2))
            return
        self._ensure_sdk_path()
        import HEDS
        from hedslib.heds_types import HEDSERR_NoError
        HEDS.SDK.Init(4, 1)
        self._slm = HEDS.SLM.Init("", True, 0.0)
        if self._slm.errorCode() != HEDSERR_NoError:
            raise RuntimeError(HEDS.SDK.ErrorString(self._slm.errorCode()))

    def close(self):
        if self.mock:
            if self._window:
                self._window.close()
            return
        self._slm = None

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
        return self._slm.width_px(), self._slm.height_px()

    def show(self, phase):
        if self.mock:
            if self._window:
                self._window.set_image(phase)
            return
        import HEDS
        from hedslib.heds_types import HEDSDTFMT_FLOAT_32
        data = HEDS.SLMDataField(phase.shape[1], phase.shape[0], HEDSDTFMT_FLOAT_32)
        data.data()[:] = phase.astype(np.float32)
        err = self._slm.showPhaseData(data=data, flags=None, phase_unit=2.0 * np.pi)
        if err != 0:
            raise RuntimeError(HEDS.SDK.ErrorString(err))

    def _open_mock(self, screen_index):
        self._window = MockSlmWindow(screen_index, title="SLM2 Mock")
        self._window.show_fullscreen()

    def _ensure_sdk_path(self):
        base = os.path.join(os.getcwd(), "Holoeye SLM Display SDK (Python) v4.1.0")
        api_path = os.path.join(base, "api", "python")
        if api_path not in sys.path:
            sys.path.append(api_path)
        if not os.path.exists(api_path):
            raise FileNotFoundError("Holoeye SDK path missing")
