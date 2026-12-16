#!/usr/bin/env bash
set -euo pipefail

# Run inside unzipped `video/` directory on Kaggle T4 x2 (30 GB RAM, NVENC enabled)
python3 scripts/sync_timelines.py --mode full
npx --yes hyperframes@0.10.46 render . -o finale_demo_95s.mp4 --gpu --workers 2 --quality delivery

python3 scripts/sync_timelines.py --mode brag
npx --yes hyperframes@0.10.46 render . -o brag.mp4 --gpu --workers 2 --quality delivery

# Restore default full mode cleanly
python3 scripts/sync_timelines.py --mode full
echo "DONE: finale_demo_95s.mp4 + brag.mp4 rendered cleanly!"
