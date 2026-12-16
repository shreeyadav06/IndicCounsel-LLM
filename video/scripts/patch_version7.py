"""Hot-patch video/metrics.json with completed Kaggle Version #7 evaluation metrics."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def patch_version7(metrics_path: Path, summary_json_path: Path) -> dict:
    """Update metrics.json eval block from Kaggle Version #7 output JSON."""
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_json_path.read_text(encoding="utf-8"))

    ev = metrics["eval"]
    ev["version_7_status"] = "completed"
    if "lora_strict_pct" in summary:
        ev["version_7_strict"] = summary["lora_strict_pct"]
    if "lora_rag_pct" in summary:
        ev["version_7_rag"] = summary["lora_rag_pct"]
    if "base_strict_pct" in summary:
        ev["version_7_base"] = summary["base_strict_pct"]

    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Patch video/metrics.json with Kaggle Version #7 output")
    parser.add_argument("--summary-json", required=True, type=Path, help="Path to Kaggle Version #7 summary JSON")
    parser.add_argument(
        "--metrics",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "metrics.json",
        help="Path to video/metrics.json",
    )
    args = parser.parse_args()
    updated = patch_version7(args.metrics, args.summary_json)
    print(f"Patched Version #7 into {args.metrics}: {updated['eval']}")


if __name__ == "__main__":
    main()
