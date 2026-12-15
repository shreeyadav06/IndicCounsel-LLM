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
    ("v5_apex_1500_sft.jsonl", "data/forge/v5_apex_1500_sft.jsonl"),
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
    """Stream Adaption AutoScientist .tgz weights shard-by-shard (~5 GB peak disk) to Hugging Face."""
    import urllib.request
    from huggingface_hub import HfApi

    free_gb = shutil.disk_usage(".").free / (1024**3)
    if free_gb < 10 and not force_local:
        raise RuntimeError(f"Only {free_gb:.1f} GB free; need >=10 GB scratch for single-shard streaming.")

    adaption_key = os.getenv("ADAPTION_API_KEY")
    token = os.getenv("HF_TOKEN")
    if not adaption_key or not token:
        raise RuntimeError("Missing ADAPTION_API_KEY or HF_TOKEN in environment / .env")

    api = HfApi(token=token)
    api.create_repo(repo_id=hf_model_repo, repo_type="model", exist_ok=True)
    url = f"https://api.prod.adaptionlabs.ai/api/v1/autoscientist/{run_id}/download"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {adaption_key}"})

    with tempfile.TemporaryDirectory() as tmp:
        with urllib.request.urlopen(req, timeout=300) as resp:
            import importlib

            zstd = importlib.import_module("zstandard")

            dctx = zstd.ZstdDecompressor()
            with dctx.stream_reader(resp) as reader:
                with tarfile.open(fileobj=reader, mode="r|*") as tar:
                    for member in tar:
                        if not member.isfile():
                            continue
                        src = tar.extractfile(member)
                        if src is None:
                            continue
                        rel_parts = Path(member.name.lstrip("./")).parts
                        rel_path = "/".join(rel_parts[1:]) if len(rel_parts) > 1 else rel_parts[0]
                        tmp_file = Path(tmp) / Path(rel_path).name
                        with open(tmp_file, "wb") as out:
                            shutil.copyfileobj(src, out, length=8 * 1024 * 1024)
                        api.upload_file(
                            path_or_fileobj=str(tmp_file),
                            path_in_repo=rel_path,
                            repo_id=hf_model_repo,
                            repo_type="model",
                        )
                        tmp_file.unlink(missing_ok=True)
                        print(f"Streamed -> hf://{hf_model_repo}/{rel_path}")
    print(f"Published model weights {run_id} -> https://huggingface.co/{hf_model_repo}")


def push_hf_model_card(hf_model_repo: str, card_path: str = "docs/MODEL_AND_DATASET_CARDS.md") -> None:
    """Upload specified markdown card as README.md to an existing HF model repo."""
    from huggingface_hub import HfApi

    token = os.getenv("HF_TOKEN")
    if not token:
        raise RuntimeError("Missing HF_TOKEN in environment or .env")
    readme_src = Path(card_path)
    if not readme_src.exists():
        raise FileNotFoundError(f"Missing card file: {card_path}")
    api = HfApi(token=token)
    api.create_repo(repo_id=hf_model_repo, repo_type="model", exist_ok=True)
    api.upload_file(path_or_fileobj=str(readme_src), path_in_repo="README.md", repo_id=hf_model_repo, repo_type="model")
    print(f"Updated model card ({card_path}) -> https://huggingface.co/{hf_model_repo}")


def sync_all_hf_cards(hf_dataset_repo: str = "shreeyadav06/IndicCounsel-Data") -> None:
    """Sync README cards across LoRA, SFT (notice), and Data HF repos."""
    from huggingface_hub import HfApi

    token = os.getenv("HF_TOKEN")
    if not token:
        raise RuntimeError("Missing HF_TOKEN in environment or .env")
    api = HfApi(token=token)
    cards = Path("docs/MODEL_AND_DATASET_CARDS.md")
    if not cards.exists():
        raise FileNotFoundError("Missing docs/MODEL_AND_DATASET_CARDS.md")
    api.upload_file(path_or_fileobj=str(cards), path_in_repo="README.md", repo_id=hf_dataset_repo, repo_type="dataset")
    print(f"Updated dataset card -> https://huggingface.co/datasets/{hf_dataset_repo}")
    push_hf_model_card("shreeyadav06/IndicCounsel-Gemma4-31B-LoRA", "docs/MODEL_AND_DATASET_CARDS.md")
    push_hf_model_card("shreeyadav06/IndicCounsel-Gemma4-31B-SFT", "docs/HF_SFT_NOTICE_CARD.md")


def main():
    load_dotenv(".env")
    p = argparse.ArgumentParser(description="Publish IndicCounsel datasets, benchmark, and models to HF & Kaggle.")
    p.add_argument("--hf-dataset-repo", default="shreeyadav06/IndicCounsel-Data")
    p.add_argument("--hf-model-repo", default="shreeyadav06/IndicCounsel-Gemma4-31B-SFT")
    p.add_argument("--card-path", default=None)
    p.add_argument("--kaggle-slug", default="shreeyadav06/indiccounsel-data")
    p.add_argument("--run-id", default="d7264e8f-99f2-4b6c-a3ac-d467e488cce2")
    p.add_argument("--push-hf-datasets", action="store_true")
    p.add_argument("--push-model-card", action="store_true")
    p.add_argument("--sync-all-cards", action="store_true")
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
    if args.push_model_card:
        resolved_card = args.card_path or (
            "docs/HF_SFT_NOTICE_CARD.md" if args.hf_model_repo.endswith("-SFT") else "docs/MODEL_AND_DATASET_CARDS.md"
        )
        push_hf_model_card(args.hf_model_repo, resolved_card)
    if args.sync_all_cards:
        sync_all_hf_cards(args.hf_dataset_repo)
    if args.stream_model_to_hf:
        stream_model_to_hf(args.run_id, args.hf_model_repo, force_local=args.force_local)


if __name__ == "__main__":
    main()
