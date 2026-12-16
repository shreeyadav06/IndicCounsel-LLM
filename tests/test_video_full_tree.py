"""Verification tests for Task 5: Scenes 4-7, captions, sync_timelines, index.html & brag.html."""

from __future__ import annotations

import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "video"
SCENES_P2 = (
    "scene-4-seatsathi.html",
    "scene-5-duel.html",
    "scene-6-openhub.html",
    "scene-7-cta.html",
    "captions.html",
)


class _TrackValidator(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[tuple[str, dict[str, str]]] = []
        self.audio_ids: list[str] = []
        self.videos: list[tuple[dict[str, str], list[str]]] = []
        self.audios: list[dict[str, str]] = []
        self.comp_hosts: list[dict[str, str]] = []
        self.root_attrs: dict[str, str] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if tag == "div" and attr_map.get("id") == "root":
            self.root_attrs = attr_map
        if tag == "video":
            ancestors_with_start = [t for t, a in self.stack if "data-start" in a]
            self.videos.append((attr_map, ancestors_with_start))
        if tag == "audio":
            self.audios.append(attr_map)
            if "id" in attr_map:
                self.audio_ids.append(attr_map["id"])
        if "data-composition-src" in attr_map:
            self.comp_hosts.append(attr_map)
        self.stack.append((tag, attr_map))

    def handle_endtag(self, tag: str) -> None:
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack.pop(i)
                break


def test_scenes_p2_and_captions_rules() -> None:
    banned_patterns = (
        r"https?://",
        r"(?:gsap|tl)\.from\(",
        r"(?:gsap|tl)\.to\(",
        r"autoAlpha",
        r"Math\.random\(",
        r"Date\.now\(",
        r"performance\.now\(",
    )
    for name in SCENES_P2:
        p = VIDEO / "compositions" / name
        assert p.exists(), f"Missing composition: {p}"
        html = p.read_text(encoding="utf-8")
        assert "<template>" in html and "</template>" in html
        assert 'id="root"' in html
        assert "document.fonts.ready" in html
        assert "window.__timelines" in html
        assert ".fromTo(" in html
        for pat in banned_patterns:
            assert not re.search(pat, html), f"Forbidden pattern {pat} in {name}"


def _verify_root(timing_name: str, expected_mode: str) -> None:
    root_path = VIDEO / "index.html"
    assert root_path.exists(), f"Missing root composition: {root_path}"
    html = root_path.read_text(encoding="utf-8")
    assert "http://" not in html and "https://" not in html

    timing = json.loads((VIDEO / "assets" / "audio" / timing_name).read_text(encoding="utf-8"))
    parser = _TrackValidator()
    parser.feed(html)

    assert float(parser.root_attrs["data-duration"]) == float(timing["total_duration"])

    assert len(parser.videos) == 1, "index.html must declare one top-level Track 3 <video>"
    v_attrs, ancestors = parser.videos[0]
    assert not ancestors, f"<video> nested inside data-start ancestor: {ancestors}"
    assert "data-track-kind" not in v_attrs
    assert "crossorigin" not in v_attrs
    assert v_attrs.get("id") == "seatsathi-screencast"

    assert len(parser.audio_ids) == len(set(parser.audio_ids)) and len(parser.audio_ids) >= 3
    bgm = next((a for a in parser.audios if a.get("id") == "bgm"), None)
    assert bgm is not None
    assert bgm.get("data-audio-group") == "music"
    assert "enabled" in bgm.get("data-fx-carve", "")
    for a in parser.audios:
        assert "data-track-kind" not in a
        assert "crossorigin" not in a
        if a.get("id", "").startswith("vo-"):
            assert a.get("data-audio-group") == "voiceover"

    # Check scene sub-composition hosts + captions host
    scene_hosts = [h for h in parser.comp_hosts if "captions.html" not in h.get("data-composition-src", "")]
    assert len(scene_hosts) == len(timing["scenes"])
    for host, sc in zip(scene_hosts, timing["scenes"]):
        assert host.get("data-composition-id") == sc["id"]
        assert float(host.get("data-start", -1)) == float(sc["start"])
        assert float(host.get("data-duration", -1)) == float(sc["duration"])
        vvals = json.loads(host.get("data-variable-values", "{}"))
        assert float(vvals["duration"]) == float(sc["duration"])
        assert vvals["mode"] == expected_mode

    cap_hosts = [h for h in parser.comp_hosts if "captions.html" in h.get("data-composition-src", "")]
    assert len(cap_hosts) == 1
    assert float(cap_hosts[0].get("data-duration", -1)) == float(timing["total_duration"])

    proc = subprocess.run(
        "npx --yes hyperframes@0.10.46 lint . --include-unmounted",
        cwd=str(VIDEO),
        shell=True,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"hyperframes lint failed ({expected_mode}):\n{proc.stdout}\n{proc.stderr}"


def test_index_and_brag_roots_lint_and_sync() -> None:
    import sys

    sys.path.insert(0, str(VIDEO / "scripts"))
    from sync_timelines import sync_cut

    try:
        sync_cut(VIDEO, mode="brag")
        _verify_root("timing_22s.json", "brag")
    finally:
        sync_cut(VIDEO, mode="full")
    _verify_root("timing_95s.json", "full")
