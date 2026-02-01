import os
import json
import time
import numpy as np


class CalibrationLogger:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or os.path.join("configs", "logs")
        os.makedirs(self.base_dir, exist_ok=True)
        self.index_path = os.path.join(self.base_dir, "index.json")
        self.entries = self._load_index()

    def _load_index(self):
        if not os.path.exists(self.index_path):
            return []
        with open(self.index_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_index(self):
        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump(self.entries, f, indent=2)

    def add_center_log(self, heatmap, best):
        entry_id = len(self.entries) + 1
        ts = time.strftime("%Y%m%d_%H%M%S")
        name = f"center_{entry_id}_{ts}"
        npy_path = os.path.join(self.base_dir, name + ".npy")
        np.save(npy_path, heatmap)
        entry = {
            "id": entry_id,
            "type": "center",
            "summary": f"best=({best[0]},{best[1]})",
            "path": npy_path,
            "timestamp": ts,
        }
        self.entries.append(entry)
        self._save_index()
        entry["data"] = heatmap
        return entry

    def add_distance_log(self, data, best_z):
        entry_id = len(self.entries) + 1
        ts = time.strftime("%Y%m%d_%H%M%S")
        name = f"distance_{entry_id}_{ts}"
        npy_path = os.path.join(self.base_dir, name + ".npz")
        np.savez(npy_path, z=data["z"], metric=data["metric"])
        entry = {
            "id": entry_id,
            "type": "distance",
            "summary": f"best_z={best_z:.4f}",
            "path": npy_path,
            "timestamp": ts,
        }
        self.entries.append(entry)
        self._save_index()
        entry["data"] = data
        return entry

    def get_entry_by_text(self, text):
        if not text:
            return None
        entry_id = int(text.split()[0].replace("#", ""))
        for entry in self.entries:
            if entry["id"] == entry_id:
                if entry["type"] == "center":
                    entry["data"] = np.load(entry["path"])
                else:
                    d = np.load(entry["path"])
                    entry["data"] = {"z": d["z"], "metric": d["metric"]}
                return entry
        return None
