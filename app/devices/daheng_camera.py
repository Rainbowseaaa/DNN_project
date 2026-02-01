import numpy as np


class DahengCameraDevice:
    def __init__(self):
        self.device = None

    def open(self):
        import gxipy as gx
        manager = gx.DeviceManager()
        dev_num, _ = manager.update_device_list()
        if dev_num == 0:
            raise RuntimeError("No Daheng camera found")
        self.device = manager.open_device_by_index(1)
        self.device.stream_on()

    def close(self):
        if self.device:
            self.device.stream_off()
            self.device.close_device()
            self.device = None

    def get_frame(self):
        if not self.device:
            return None
        raw_image = self.device.data_stream[0].get_image()
        if raw_image is None:
            return None
        img = raw_image.get_numpy_array()
        if img is None:
            return None
        return img

    def set_exposure(self, value):
        if self.device:
            self.device.ExposureTime.set(value)

    def set_gain(self, value):
        if self.device:
            self.device.Gain.set(value)

    def set_auto_exposure(self, enable: bool):
        if self.device:
            try:
                self.device.ExposureAuto.set("Continuous" if enable else "Off")
            except Exception:
                pass

    def set_auto_gain(self, enable: bool):
        if self.device:
            try:
                self.device.GainAuto.set("Continuous" if enable else "Off")
            except Exception:
                pass

    def set_roi(self, x, y, w, h):
        if self.device:
            try:
                self.device.OffsetX.set(x)
                self.device.OffsetY.set(y)
                self.device.Width.set(w)
                self.device.Height.set(h)
            except Exception:
                pass

    def set_trigger_mode(self, mode: str):
        if self.device:
            try:
                if mode == "continuous":
                    self.device.TriggerMode.set("Off")
                else:
                    self.device.TriggerMode.set("On")
                    self.device.TriggerSource.set("Software")
            except Exception:
                pass

    def software_trigger(self):
        if self.device:
            try:
                self.device.TriggerSoftware.send_command()
            except Exception:
                pass


class MockCamera:
    def __init__(self):
        self._t = 0.0

    def open(self):
        pass

    def close(self):
        pass

    def get_frame(self):
        self._t += 0.1
        x = np.linspace(-1, 1, 512)
        X, Y = np.meshgrid(x, x)
        img = np.exp(-((X - 0.2 * np.sin(self._t)) ** 2 + (Y - 0.2 * np.cos(self._t)) ** 2) / 0.1)
        return (img * 255).astype(np.uint8)

    def set_exposure(self, value):
        pass

    def set_gain(self, value):
        pass

    def set_auto_exposure(self, enable: bool):
        pass

    def set_auto_gain(self, enable: bool):
        pass

    def set_roi(self, x, y, w, h):
        pass

    def set_trigger_mode(self, mode: str):
        pass

    def software_trigger(self):
        pass
