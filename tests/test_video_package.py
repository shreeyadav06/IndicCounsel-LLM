"""Verification tests for Task 6: self-contained Kaggle GPU render ZIP packager."""

from __future__ import annotations

import zipfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "video" / "scripts"))
from package_kaggle_bundle import build_zip


def test_kaggle_bundle_contents_and_exclusions(tmp_path: Path) -> None:
    out_zip = tmp_path / "video_kaggle_bundle.zip"
    build_zip(ROOT / "video", out_zip)
    assert out_zip.exists() and out_zip.stat().st_size > 1_000_000

    with zipfile.ZipFile(out_zip, "r") as zf:
        names = set(zf.namelist())

    assert "video/index.html" in names
    assert "video/metrics.json" in names
    assert "video/render_kaggle.sh" in names
    assert "video/assets/captures/seatsathi_live.mp4" in names
    assert "video/assets/theme.css" in names
    assert "video/compositions/scene-1-hook.html" in names
    assert "video/compositions/captions.html" in names
    for name in names:
        assert "/.reanimate/" not in name
        assert "/.hyperframes/" not in name
        assert "/renders/" not in name
        assert "f93972e4" not in name
