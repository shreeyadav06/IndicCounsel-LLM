"""Package self-contained video/ workspace into video_kaggle_bundle.zip for Kaggle T4 GPU rendering."""

from __future__ import annotations

import zipfile
from pathlib import Path

EXCLUDED_PARTS = {".reanimate", ".hyperframes", "renders", "__pycache__", ".hf-tmp", "node_modules", ".pytest_cache"}


def build_zip(video_dir: Path, out_zip: Path) -> Path:
    """Archive self-contained HyperFrames project + scripts for one-command Kaggle GPU render."""
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(video_dir.rglob("*")):
            if not file_path.is_file():
                continue
            rel = file_path.relative_to(video_dir)
            if any(part in EXCLUDED_PARTS for part in rel.parts):
                continue
            if file_path.suffix.lower() == ".zip":
                continue
            zf.write(file_path, arcname=f"video/{rel.as_posix()}")
    return out_zip


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    video_dir = repo_root / "video"
    out_zip = repo_root / "video_kaggle_bundle.zip"
    zip_path = build_zip(video_dir, out_zip)
    print(f"Created {zip_path} ({zip_path.stat().st_size / 1048576:.2f} MB)")


if __name__ == "__main__":
    main()
