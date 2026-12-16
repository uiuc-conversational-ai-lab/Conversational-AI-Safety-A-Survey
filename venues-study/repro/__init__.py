"""Offline checks and utilities for the literature analysis. See docs/PIPELINE.md."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE_TOML = ROOT / "config" / "scope.toml"
