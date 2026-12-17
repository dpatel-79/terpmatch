"""Shared settings for the pipeline."""
from pathlib import Path

BASE_URL = "https://planetterp.com/api/v1"

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"