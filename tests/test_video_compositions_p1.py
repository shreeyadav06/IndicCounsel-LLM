"""Verification tests for Task 4: theme.css and Scenes 1-3 HyperFrames sub-compositions."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "video"
SCENES = ("scene-1-hook.html", "scene-2-corpus.html", "scene-3-adaption.html")


def test_theme_css_local_fonts_only() -> None:
    css_path = VIDEO / "assets" / "theme.css"
    assert css_path.exists(), "video/assets/theme.css must exist"
    css = css_path.read_text(encoding="utf-8")
    assert "http://" not in css and "https://" not in css, "theme.css must not reference external URLs"
    for family in ("EB Garamond", "Inter", "JetBrains Mono", "Noto Sans Kannada", "Noto Sans Devanagari"):
        assert family in css, f"Missing @font-face family in theme.css: {family}"
    assert ".title-safe" in css


def test_scenes_p1_contract_and_hyperframes_lint() -> None:
    banned_patterns = (
        r"https?://",
        r"(?:gsap|tl)\.from\(",
        r"(?:gsap|tl)\.to\(",
        r"autoAlpha",
        r"Math\.random\(",
        r"Date\.now\(",
        r"performance\.now\(",
    )
    for name in SCENES:
        p = VIDEO / "compositions" / name
        assert p.exists(), f"Missing composition: {p}"
        html = p.read_text(encoding="utf-8")
        assert "<template>" in html and "</template>" in html
        assert 'id="root"' in html
        assert "data-composition-variables=" in html
        assert "document.fonts.ready" in html
        assert "window.__timelines" in html
        assert ".fromTo(" in html

        for pat in banned_patterns:
            assert not re.search(pat, html), f"Forbidden pattern {pat} found in {name}"
        # Verify internal <img src> never traverses above project root (video/)
        assert "../../" not in html, f"Path traverses above project root in {name}"
