# SLM + Camera Control UI

This project provides an offline desktop UI to control UPO SLM (SLM1), HOLOEYE SLM (SLM2), and Daheng camera.

## Setup

- Python 3.10+
- Install dependencies:
  ```
  pip install -r requirements.txt
  ```

## SDK / DLL Layout (Windows)

- `HDSLMFunc.dll` must be in the project root (same level as `main.py`).
- HOLOEYE SDK should remain at:
  `Holoeye SLM Display SDK (Python) v4.1.0` (default path is used in code).
- Daheng SDK Python binding is under `gxipy/` and used by `DaHeng` folder.

If DLLs are missing, the app shows a readable error and stays recoverable.

## Run

- Normal mode:
  ```
  python main.py
  ```
- Mock mode (no hardware required):
  ```
  python main.py --mock
  ```

## Notes

- Screen mapping is saved at `configs/screen_mapping.json`.
- Calibration logs are saved under `configs/logs/` as JSON + NPY/NPZ.
- Holoeye device selection uses SDK default detection. Map screens carefully and use blink test.
- All device I/O runs in worker threads; UI stays responsive.
