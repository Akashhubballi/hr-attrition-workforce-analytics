"""Download and verify the IBM HR Analytics Employee Attrition dataset."""

from __future__ import annotations

import pathlib
import urllib.request

DATASET_URL = (
    "https://raw.githubusercontent.com/dasarpai/DAI-Datasets/main/"
    "WA_Fn-UseC_-HR-Employee-Attrition.csv"
)
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"


def download_dataset(force: bool = False) -> pathlib.Path:
    """Download the raw HR attrition CSV if not already present."""
    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if RAW_DATA_PATH.exists() and not force:
        print(f"[INFO] Dataset already exists at: {RAW_DATA_PATH}")
        return RAW_DATA_PATH

    print(f"[INFO] Downloading dataset from {DATASET_URL} ...")
    urllib.request.urlretrieve(DATASET_URL, RAW_DATA_PATH)
    size_kb = RAW_DATA_PATH.stat().st_size / 1024
    print(f"[OK] Saved to {RAW_DATA_PATH} ({size_kb:.1f} KB)")
    return RAW_DATA_PATH


if __name__ == "__main__":
    download_dataset()
