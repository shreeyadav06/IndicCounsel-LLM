"""Turnkey Hugging Face & Kaggle publisher for IndicCounsel-Data, IndicCounsel-Bench-250, and Adaption weights."""

import argparse
import json
import os
import shutil
import tarfile
import tempfile
from pathlib import Path

from dotenv import load_dotenv

DATASET_FILES = [
    ("v3_indic_counsel_sft_1500.jsonl", "data/forge/v3_indic_counsel_sft_1500.jsonl"),
    ("v3_voice_9lang_3000.jsonl", "data/forge/v3_voice_9lang_3000.jsonl"),
    ("v3_reasoning_sft_2500.jsonl", "data/forge/v3_reasoning_sft_2500.jsonl"),
    ("v3_dpo_12k_seat_sathi.jsonl", "data/forge/v3_dpo_12k_seat_sathi.jsonl"),
    ("seatsathi_kcet_clean_multilingual.jsonl", "data/release/seatsathi_kcet_clean_multilingual.jsonl"),
    ("indic_counsel_bench_250.jsonl", "benchmarks/indic_counsel_bench_250.jsonl"),
]

KAGGLE_DIR = Path("data/release/kaggle_bundle")


def inventory() -> list[dict]:
    """Return file existence and size summary for all release artifacts."""
    items = []
    for remote_name, local_rel in DATASET_FILES:
        p = Path(local_rel)
        exists = p.exists()
        size_mb = round(p.stat().st_size / (1024 * 1024), 2) if exists else 0.0
        items.append({"remote": remote_name, "local": local_rel, "exists": exists, "size_mb": size_mb})
    return items


def build_kaggle_bundle(kaggle_slug: str) -> Path:
    """Create Kaggle dataset-metadata.json and copy release files into data/release/kaggle_bundle."""
    KAGGLE_DIR.mkdir(parents=True, exist_ok=True)
    meta = {
        "title": "IndicCounsel-Data & IndicCounsel-Bench-250",
        "id": kaggle_slug,
        "licenses": [{"name": "CC-BY-SA-4.0"}],
        "keywords": ["india", "admissions", "kcet", "jee", "neet", "multilingual", "dpo", "llm"],
    }
    (KAGGLE_DIR / "dataset-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    readme_src = Path("docs/MODEL_AND_DATASET_CARDS.md")
    if readme_src.exists():
        shutil.copy2(readme_src, KAGGLE_DIR / "README.md")
    for remote_name, local_rel in DATASET_FILES:
        src = Path(local_rel)
        if src.exists():
            shutil.copy2(src, KAGGLE_DIR / remote_name)
    return KAGGLE_DIR


def push_hf_datasets(hf_repo: str) -> None:
    """Upload IndicCounsel datasets, benchmark, and README card to Hugging Face Hub."""
    from huggingface_hub import HfApi

    token = os.getenv("HF_TOKEN")
    if not token:
        raise RuntimeError("Missing HF_TOKEN in environment or .env")
    api = HfApi(token=token)
    api.create_repo(repo_id=hf_repo, repo_type="dataset", exist_ok=True)
    readme_src = Path("docs/MODEL_AND_DATASET_CARDS.md")
    if readme_src.exists():
        api.upload_file(path_or_fileobj=str(readme_src), path_in_repo="README.md", repo_id=hf_repo, repo_type="dataset")
    for remote_name, local_rel in DATASET_FILES:
        src = Path(local_rel)
        if not src.exists():
            raise FileNotFoundError(f"Missing release artifact: {local_rel}")
        api.upload_file(path_or_fileobj=str(src), path_in_repo=f"data/{remote_name}", repo_id=hf_repo, repo_type="dataset")
        print(f"Uploaded {local_rel} -> hf://datasets/{hf_repo}/data/{remote_name}")


def stream_model_to_hf(run_id: str, hf_model_repo: str, force_local: bool = False) -> None:
    """Download Adaption AutoScientist .tgz weights and upload extracted folder to Hugging Face."""
    from adaption import Adaption
    from huggingface_hub import HfApi

    free_gb = shutil.disk_usage(".").free / (1024**3)
    if free_gb < 130 and not force_local:
        raise RuntimeError(
            f"Only {free_gb:.1f} GB free locally; Adaption 31B Full SFT .tgz is ~105.7 GB. "
            "Run on a cloud VM/Colab/RunPod with >=150 GB scratch disk or pass --force-local."
        )

    token = os.getenv("HF_TOKEN")
    if not token:
        raise RuntimeError("Missing HF_TOKEN in environment or .env")

    client = Adaption()
    api = HfApi(token=token)
    api.create_repo(repo_id=hf_model_repo, repo_type="model", exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tgz_path = Path(tmp) / f"{run_id}.tgz"
        out_dir = Path(tmp) / "weights"
        out_dir.mkdir(parents=True, exist_ok=True)
        with client.autoscientist.with_streaming_response.download(run_id) as resp:
            with open(tgz_path, "wb") as f:
                for chunk in resp.iter_bytes(chunk_size=8 * 1024 * 1024):
                    f.write(chunk)
        with tarfile.open(tgz_path, "r:gz") as tar:
            tar.extractall(out_dir)
        api.upload_folder(folder_path=str(out_dir), repo_id=hf_model_repo, repo_type="model")
        print(f"Published model weights {run_id} -> https://huggingface.co/{hf_model_repo}")


def main():
    load_dotenv(".env")
    p = argparse.ArgumentParser(description="Publish IndicCounsel datasets, benchmark, and models to HF & Kaggle.")
    p.add_argument("--hf-dataset-repo", default="shreeyadav06/IndicCounsel-Data")
    p.add_argument("--hf-model-repo", default="shreeyadav06/IndicCounsel-Gemma4-31B-SFT")
    p.add_argument("--kaggle-slug", default="shreeyadav06/indiccounsel-data")
    p.add_argument("--run-id", default="d7264e8f-99f2-4b6c-a3ac-d467e488cce2")
    p.add_argument("--push-hf-datasets", action="store_true")
    p.add_argument("--build-kaggle-bundle", action="store_true")
    p.add_argument("--stream-model-to-hf", action="store_true")
    p.add_argument("--force-local", action="store_true")
    args = p.parse_args()

    inv = inventory()
    print(json.dumps({"inventory": inv, "free_disk_gb": round(shutil.disk_usage(".").free / (1024**3), 1)}, indent=2))

    if args.build_kaggle_bundle:
        out = build_kaggle_bundle(args.kaggle_slug)
        print(f"Kaggle bundle ready -> {out} (run: kaggle datasets create -p {out})")
    if args.push_hf_datasets:
        push_hf_datasets(args.hf_dataset_repo)
    if args.stream_model_to_hf:
        stream_model_to_hf(args.run_id, args.hf_model_repo, force_local=args.force_local)


if __name__ == "__main__":
    main()
