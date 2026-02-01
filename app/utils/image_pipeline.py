import numpy as np
from PIL import Image


def load_image(path):
    if path.lower().endswith('.npy'):
        return np.load(path)
    img = Image.open(path).convert('L')
    return np.array(img)


def to_phase(data):
    if data is None:
        return None
    if isinstance(data, tuple):
        data = data[1]
    arr = np.array(data)
    if arr.dtype == np.uint8:
        return arr.astype(np.float32) / 255.0 * (2 * np.pi)
    if arr.dtype == np.uint16:
        return arr.astype(np.float32) / 65535.0 * (2 * np.pi)
    return arr.astype(np.float32)


def scale_image(img, target_w, target_h, mode="fit"):
    h, w = img.shape[:2]
    if mode == "stretch":
        return np.array(Image.fromarray(img).resize((target_w, target_h), Image.BILINEAR))
    scale = min(target_w / w, target_h / h) if mode == "fit" else max(target_w / w, target_h / h)
    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))
    resized = np.array(Image.fromarray(img).resize((new_w, new_h), Image.BILINEAR))
    if mode == "fit":
        out = np.zeros((target_h, target_w), dtype=resized.dtype)
        y0 = (target_h - new_h) // 2
        x0 = (target_w - new_w) // 2
        out[y0:y0 + new_h, x0:x0 + new_w] = resized
        return out
    y0 = max(0, (new_h - target_h) // 2)
    x0 = max(0, (new_w - target_w) // 2)
    return resized[y0:y0 + target_h, x0:x0 + target_w]


def apply_compensation(phase, comp, weight):
    comp_phase = to_phase(comp)
    if comp_phase.shape != phase.shape:
        comp_phase = scale_image(comp_phase, phase.shape[1], phase.shape[0], mode="fit")
    return phase + weight * comp_phase


def apply_flip(img, flip_h, flip_v):
    if flip_h:
        img = np.fliplr(img)
    if flip_v:
        img = np.flipud(img)
    return img


def wrap_phase(phase):
    return np.mod(phase, 2 * np.pi)


def quantize_phase(phase, bits=8):
    max_val = (2 ** bits) - 1
    return (phase / (2 * np.pi) * max_val).astype(np.uint16 if bits > 8 else np.uint8)


def composite_regions(phase, regions, w, h, scale_mode):
    canvas = np.zeros((h, w), dtype=np.float32)
    for reg in regions:
        sub = scale_image(phase, reg["w"], reg["h"], mode=scale_mode)
        if reg.get("flip_h"):
            sub = np.fliplr(sub)
        if reg.get("flip_v"):
            sub = np.flipud(sub)
        x0 = max(0, int(reg["cx"] - reg["w"] // 2))
        y0 = max(0, int(reg["cy"] - reg["h"] // 2))
        x1 = min(w, x0 + reg["w"])
        y1 = min(h, y0 + reg["h"])
        canvas[y0:y1, x0:x1] = sub[:y1 - y0, :x1 - x0]
    return canvas
