"""Synchronize metrics.json and timing manifests into metrics.js and video/index.html (--mode full|brag)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _render_root_html(
    *,
    comp_id: str,
    title: str,
    mode: str,
    timing: dict[str, Any],
) -> str:
    total_dur = timing["total_duration"]
    scenes = timing["scenes"]

    s4 = next(s for s in scenes if s["id"] == "scene-4-seatsathi")
    s1 = next(s for s in scenes if s["id"] == "scene-1-hook")

    scene_divs: list[str] = []
    audio_tags: list[str] = []
    js_tweens: list[str] = []

    for idx, sc in enumerate(scenes):
        sid = sc["id"]
        st = sc["start"]
        dur = sc["duration"]
        vvals = json.dumps({"duration": dur, "mode": mode})
        init_op = "1" if idx == 0 else "0"
        scene_divs.append(
            f'      <div id="{sid}" class="clip scene-host" data-track-kind="graphics" data-track-index="1" '
            f'data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
            f'data-start="{st}" data-duration="{dur}" '
            f"data-variable-values='{vvals}' "
            f'style="opacity: {init_op};"></div>'
        )
        vo_id = f"vo-s{idx + 1}" if mode == "full" else f"vo-b{idx + 1}"
        vo_start = round(st + 0.15, 3)
        vo_dur = round(sc["vo_duration"], 3)
        audio_tags.append(
            f'      <audio id="{vo_id}" src="{sc["vo_src"]}" data-audio-group="voiceover" '
            f'data-start="{vo_start}" data-duration="{vo_dur}" preload="auto"></audio>'
        )

        if idx > 0:
            js_tweens.append(
                f'          tl.fromTo("#{sid}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, ease: "power2.out" }}, {st});'
            )
        if idx < len(scenes) - 1:
            fade_out_at = round(st + dur - 0.22, 3)
            im_flag = ", immediateRender: false" if idx > 0 else ""
            js_tweens.append(
                f'          tl.fromTo("#{sid}", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.22, ease: "power2.in"{im_flag} }}, {fade_out_at});'
            )

    cap_vars = json.dumps({"duration": total_dur, "mode": mode})
    stamp_time = 0.95 if mode == "brag" else 3.2
    stamp_at = round(s1["start"] + stamp_time, 3)

    s4_in = round(s4["start"] + 0.25, 3)
    s4_out = round(s4["start"] + s4["duration"] - 0.25, 3)
    s4_dur = round(s4["duration"], 3)

    audio_tags.append(
        f'      <audio id="sfx-stamp" src="assets/audio/sfx_stamp.wav" data-audio-group="sfx" '
        f'data-start="{stamp_at}" data-duration="0.25" preload="auto"></audio>'
    )
    for sc in scenes[1:]:
        w_at = round(max(0.0, sc["start"] - 0.15), 3)
        audio_tags.append(
            f'      <audio id="sfx-whoosh-{sc["id"]}" src="assets/audio/sfx_whoosh.wav" data-audio-group="sfx" '
            f'data-start="{w_at}" data-duration="0.35" preload="auto"></audio>'
        )
    audio_tags.append(
        f'      <audio id="bgm" src="assets/audio/bgm.mp3" data-audio-group="music" '
        'data-fx-carve=\'{"enabled":true,"sources":["voiceover"],"strength":0.82}\' '
        f'data-start="0" data-duration="{total_dur}" preload="auto"></audio>'
    )

    scene_block = "\n".join(scene_divs)
    audio_block = "\n".join(audio_tags)
    tween_block = "\n".join(js_tweens)

    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <title>{title}</title>
    <link rel="stylesheet" href="assets/theme.css" />
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/metrics.js"></script>
    <style>
      #root {{
        width: 100%;
        height: 100%;
        position: relative;
        overflow: hidden;
        background: #0b0f17;
      }}
      .scene-host {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        z-index: 10;
      }}
      #seatsathi-screencast {{
        position: absolute;
        left: 194px;
        top: 268px;
        width: 816px;
        height: 459px;
        object-fit: cover;
        z-index: 20;
        border-radius: 0 0 10px 10px;
        pointer-events: none;
      }}
      #captions {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        z-index: 30;
        pointer-events: none;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="{comp_id}"
      data-width="1920"
      data-height="1080"
      data-duration="{total_dur}"
    >
      <!-- Track 1: Modular Scene Sub-Compositions -->
{scene_block}

      <!-- Track 3: Non-Nested Live Playwright Screencast Aligned to Scene 4 Slot -->
      <video
        id="seatsathi-screencast"
        data-track-index="3"
        src="assets/captures/seatsathi_live.mp4"
        data-start="{s4['start']}"
        data-duration="{s4_dur}"
        muted
        playsinline
        preload="auto"
        style="opacity: 0;"
      ></video>

      <!-- Track 2: Unified Title-Safe Captions -->
      <div
        id="captions"
        class="clip"
        data-track-kind="captions"
        data-track-index="2"
        data-composition-id="captions"
        data-composition-src="compositions/captions.html"
        data-start="0"
        data-duration="{total_dur}"
        data-variable-values='{cap_vars}'
      ></div>

      <!-- Audio Beds, Neural Voiceover & SFX -->
{audio_block}
    </div>

    <script>
      (function () {{
        window.__timelines = window.__timelines || {{}};
        document.fonts.ready.then(() => {{
          const tl = gsap.timeline({{ paused: true }});

{tween_block}

          tl.fromTo(
            "#seatsathi-screencast",
            {{ opacity: 0, scale: 0.96 }},
            {{ opacity: 1, scale: 1, duration: 0.45, ease: "power3.out" }},
            {s4_in}
          );
          tl.fromTo(
            "#seatsathi-screencast",
            {{ opacity: 1 }},
            {{ opacity: 0, duration: 0.25, ease: "power2.in", immediateRender: false }},
            {s4_out}
          );

          tl.fromTo("#captions", {{ opacity: 1 }}, {{ opacity: 1, duration: 0.02 }}, {round(max(0.5, total_dur - 0.03), 3)});
          window.__timelines["{comp_id}"] = tl;
        }});
      }})();
    </script>
  </body>
</html>
"""


def sync_cut(video_dir: Path | None = None, mode: str = "full") -> Path:
    repo_root = Path(__file__).resolve().parents[2]
    video_dir = video_dir or (repo_root / "video")
    metrics = json.loads((video_dir / "metrics.json").read_text(encoding="utf-8"))
    t95 = json.loads((video_dir / "assets" / "audio" / "timing_95s.json").read_text(encoding="utf-8"))
    t22 = json.loads((video_dir / "assets" / "audio" / "timing_22s.json").read_text(encoding="utf-8"))

    metrics_js = (
        "// Auto-generated by video/scripts/sync_timelines.py — do not hand-edit\n"
        f"window.__INDIC_METRICS = {json.dumps(metrics, indent=2)};\n"
        f"window.__INDIC_CAPTIONS_95S = {json.dumps(t95['captions'], indent=2)};\n"
        f"window.__INDIC_CAPTIONS_22S = {json.dumps(t22['captions'], indent=2)};\n"
    )
    (video_dir / "assets" / "metrics.js").write_text(metrics_js, encoding="utf-8")

    timing = t95 if mode == "full" else t22
    comp_id = "indiccounsel-finale-95s" if mode == "full" else "indiccounsel-brag-22s"
    title = (
        "IndicCounsel-LLM x SeatSathi — Grand Finale Walkthrough"
        if mode == "full"
        else "IndicCounsel-LLM x SeatSathi — Launch Brag Cut"
    )
    out = video_dir / "index.html"
    out.write_text(
        _render_root_html(comp_id=comp_id, title=title, mode=mode, timing=timing),
        encoding="utf-8",
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync HyperFrames root composition mode")
    parser.add_argument("--mode", choices=("full", "brag"), default="full")
    args = parser.parse_args()
    out = sync_cut(mode=args.mode)
    print(f"Synced {out} for mode={args.mode}")


if __name__ == "__main__":
    main()
