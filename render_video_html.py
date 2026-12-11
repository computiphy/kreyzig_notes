#!/usr/bin/env python3
"""render_video_html.py — combined theory + Colab Plotly graphs + Manim video HTML publisher.

Builds ``06_video_purposed_html/<chXX>.html`` (and ``index.html``) combining:
1. Pure-theory KaTeX-rendered notes from ``theory_notes/<chXX>.md`` (zero code),
2. Interactive client-side Plotly.js graphs extracted from the verified Colab
   notebook (``03_reviewed_notebooks/<chXX>_visual.ipynb`` or
   ``02_draft_workspace/<chXX>/<chXX>_executed.ipynb``),
3. Google Colab launch links/badges targeting ``colab_sandbox/<chXX>_sandbox.ipynb``,
4. Detailed Manim lecture videos copied from ``04_web_port/<chXX>/media/videos/``
   into ``06_video_purposed_html/media/<chXX>/`` and embedded via ``<video>``.

CLI: ``python render_video_html.py [<chXX>] [--all]``.
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import os
import re
import shutil
import sys
from pathlib import Path

import nbformat

REPO = Path(__file__).resolve().parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import render_html as rh  # noqa: E402
import validators  # noqa: E402

ROOT = Path(os.environ.get("KREYSZIG_HOME", str(REPO)))
THEORY_DIR = ROOT / "theory_notes"
REVIEWED_DIR = ROOT / "03_reviewed_notebooks"
DRAFT_DIR = ROOT / "02_draft_workspace"
WEB_PORT_ROOT = ROOT / "04_web_port"
OUT_DIR = ROOT / "06_video_purposed_html"

PLOTLY_CDN = "https://cdn.plot.ly/plotly-2.35.2.min.js"

_VIDEO_CSS = rh._CSS + """
main { max-width: 64rem; }
.nav-bar {
  display: flex; flex-wrap: wrap; gap: 0.65rem; margin: 1.2rem 0 2rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}
.nav-pill {
  display: inline-block; padding: 0.42rem 0.85rem; border-radius: 999px;
  background: var(--soft); border: 1px solid var(--border);
  text-decoration: none; font-size: 0.9rem; font-weight: 500;
}
.section-band {
  margin-top: 2.8rem; padding-top: 1.5rem; border-top: 2px solid var(--border);
}
.video-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 1.4rem; margin-top: 1rem;
}
.media-card {
  background: var(--soft); border: 1px solid var(--border); border-radius: 10px;
  padding: 1rem 1.15rem; margin-bottom: 1.5rem;
}
.media-card h3 { margin-top: 0; margin-bottom: 0.5rem; }
.media-card video {
  width: 100%; border-radius: 8px; background: #000; display: block;
  margin-top: 0.6rem;
}
.plotly-box {
  width: 100%; min-height: 440px; background: #fff; border-radius: 8px;
  border: 1px solid var(--border); margin-top: 0.75rem;
}
.colab-banner {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 1rem; padding: 1rem 1.25rem; margin: 1.5rem 0;
  background: var(--soft); border: 1px solid var(--border); border-radius: 10px;
}
"""


def _pretty_scene_title(stem: str) -> str:
    """Turn 'Ch01DirectionFieldEuler' into 'Ch01 Direction Field Euler'."""
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", stem.replace("_", " "))
    return spaced.strip()


def _resolve_notebook(chapter: str) -> Path | None:
    candidates = [
        REVIEWED_DIR / f"{chapter}_visual.ipynb",
        DRAFT_DIR / chapter / f"{chapter}_executed.ipynb",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def _extract_plotly_panels(nb_path: Path) -> list[dict]:
    """Extract markdown captions paired with application/vnd.plotly.v1+json payloads."""
    import markdown as md_lib

    nb = nbformat.read(str(nb_path), as_version=4)
    panels: list[dict] = []
    last_md = ""
    for cell in nb.cells:
        if cell.cell_type == "markdown":
            last_md = cell.source or ""
            continue
        if cell.cell_type != "code":
            continue
        for out in cell.get("outputs", []) or []:
            data = out.get("data") or {}
            if "application/vnd.plotly.v1+json" not in data:
                continue
            payload = data["application/vnd.plotly.v1+json"]
            if isinstance(payload, str):
                payload = json.loads(payload)
            protected, maths = rh.protect_math(last_md)
            caption_html = rh.restore_math(
                md_lib.markdown(protected, extensions=["tables", "sane_lists"]),
                maths,
            )
            title = rh._first_heading(last_md) or f"Interactive Visualization {len(panels) + 1}"
            panels.append({
                "index": len(panels) + 1,
                "title": title,
                "caption_html": caption_html,
                "figure": {
                    "data": payload.get("data", []),
                    "layout": payload.get("layout", {}),
                },
            })
            last_md = ""
            break
    return panels


def _collect_manim_videos(chapter: str) -> list[Path]:
    """Find final rendered Manim .mp4 files (excluding partial_movie_files) and copy to 06_video_purposed_html/media/<chXX>/."""
    media_root = WEB_PORT_ROOT / chapter / "media"
    if not media_root.exists():
        return []
    sources = sorted(
        p for p in media_root.rglob("*.mp4")
        if "partial_movie_files" not in p.parts and p.stat().st_size > 0
    )
    dst_dir = OUT_DIR / "media" / chapter
    dst_dir.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for src in sources:
        dst = dst_dir / src.name
        shutil.copyfile(src, dst)
        copied.append(dst)
    return copied


def render_video_chapter_html(
    chapter: str,
    md_text: str,
    panels: list[dict],
    videos: list[Path],
) -> str:
    """Assemble the complete standalone video+Plotly+theory HTML document."""
    import markdown as md_lib

    title = rh._first_heading(md_text) or chapter
    protected, maths = rh.protect_math(md_text)
    theory_html = rh.restore_math(
        md_lib.markdown(protected, extensions=["tables", "sane_lists"]),
        maths,
    )

    colab_url = (
        f"https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/"
        f"blob/main/colab_sandbox/{chapter}_sandbox.ipynb"
    )
    colab_badge = (
        f'<a href="{colab_url}" target="_blank" rel="noopener">'
        '<img src="https://colab.research.google.com/assets/colab-badge.svg" '
        'alt="Open In Colab"></a>'
    )

    web_index = WEB_PORT_ROOT / chapter / "index.html"
    web_pill = (
        f'<a class="nav-pill" href="../04_web_port/{chapter}/index.html">3D Web Port</a>'
        if web_index.exists()
        else ""
    )

    nav_html = (
        '<nav class="nav-bar">'
        '<a class="nav-pill" href="index.html">All Chapters</a>'
        '<a class="nav-pill" href="#manim-videos">Manim Videos (' + str(len(videos)) + ')</a>'
        '<a class="nav-pill" href="#colab-graphs">Interactive Graphs (' + str(len(panels)) + ')</a>'
        '<a class="nav-pill" href="#theory-notes">Theory Notes</a>'
        + web_pill
        + "</nav>"
    )

    banner_html = (
        '<div class="colab-banner">'
        f'<div><strong>Run &amp; Modify in Google Colab:</strong> {colab_badge}</div>'
        f'<div><code>colab_sandbox/{chapter}_sandbox.ipynb</code></div>'
        "</div>"
    )

    # Manim videos section
    video_cards = []
    for vpath in videos:
        rel = f"media/{chapter}/{vpath.name}"
        vtitle = html_mod.escape(_pretty_scene_title(vpath.stem))
        video_cards.append(
            '<article class="media-card">\n'
            f"  <h3>{vtitle}</h3>\n"
            '  <video controls preload="metadata" playsinline>\n'
            f'    <source src="{html_mod.escape(rel)}" type="video/mp4">\n'
            "  </video>\n"
            "</article>"
        )
    videos_section = (
        '<section id="manim-videos" class="section-band">\n'
        "<h2>Manim Mathematical Animations</h2>\n"
        '<div class="video-grid">\n'
        + "\n".join(video_cards)
        + "\n</div>\n</section>"
    )

    # Embedded Plotly graphs section
    graph_cards = []
    init_scripts = []
    for panel in panels:
        div_id = f"plotly-graph-{panel['index']}"
        fig_json = json.dumps(panel["figure"]).replace("</", "<\\/")
        graph_cards.append(
            '<article class="media-card">\n'
            f"  {panel['caption_html']}\n"
            f'  <div id="{div_id}" class="plotly-box"></div>\n'
            "</article>"
        )
        init_scripts.append(
            f"  (function() {{\n"
            f"    const fig = {fig_json};\n"
            f"    Plotly.newPlot('{div_id}', fig.data, fig.layout, {{responsive: true}});\n"
            f"  }})();"
        )

    graphs_section = (
        '<section id="colab-graphs" class="section-band">\n'
        "<h2>Interactive Visual Lab (Embedded from Colab Notebook)</h2>\n"
        "<p>Drag the client-side sliders directly below, or open the full notebook in Google Colab.</p>\n"
        + "\n".join(graph_cards)
        + "\n</section>"
    )

    theory_section = (
        '<section id="theory-notes" class="section-band">\n'
        f"{theory_html}\n"
        "</section>"
    )

    webport_footer = (
        f'<p class="webport"><a href="../04_web_port/{chapter}/index.html">'
        "&#9654; Open the interactive 3D Three.js web port for this chapter</a></p>"
        if web_index.exists()
        else ""
    )

    body = (
        f"<h1>{html_mod.escape(title)} — Interactive Lab &amp; Video Hub</h1>\n"
        f"{nav_html}\n{banner_html}\n{videos_section}\n{graphs_section}\n"
        f"{theory_section}\n{webport_footer}"
    )

    katex_head = f'<link rel="stylesheet" href="{rh.KATEX_CSS}" crossorigin="anonymous">\n'
    plotly_head = f'<script src="{PLOTLY_CDN}"></script>\n'
    plotly_boot = (
        "<script>\n"
        "window.addEventListener('DOMContentLoaded', function() {\n"
        + "\n".join(init_scripts)
        + "\n});\n</script>"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html_mod.escape(title)} — Video &amp; Interactive Lab</title>
<style>{_VIDEO_CSS}</style>
{katex_head}{rh._KATEX_BOOTSTRAP}
{plotly_head}
</head>
<body>
<main>
{body}
<footer>Generated by render_video_html.py — theory, embedded Plotly Colab graphs, and Manim videos.</footer>
</main>
{plotly_boot}
</body>
</html>
"""


def render_video_index_html() -> str:
    """Root index listing all video+graph chapter hubs in 06_video_purposed_html/."""
    pages = sorted(p.stem for p in OUT_DIR.glob("*.html") if p.stem != "index")
    items = []
    for ch in pages:
        note = THEORY_DIR / f"{ch}.md"
        label = ch
        if note.exists():
            heading = rh._first_heading(note.read_text(encoding="utf-8", errors="replace"))
            if heading:
                label = f"{ch} &mdash; {html_mod.escape(heading)}"
        media_dir = OUT_DIR / "media" / ch
        n_vids = len(list(media_dir.glob("*.mp4"))) if media_dir.exists() else 0
        items.append(
            f'<li><a href="{ch}.html">{label}</a> '
            f'<small>({n_vids} Manim video(s) + embedded Plotly lab)</small></li>'
        )
    body = (
        "<h1>Kreyszig Visual Lab — Video &amp; Interactive Web Hub</h1>\n"
        "<p>Standalone pages combining zero-code theory notes, embedded interactive "
        "Plotly graphs from Colab notebooks, Google Colab badges, and Manim animations.</p>\n"
        "<ul>\n" + "\n".join(items) + "\n</ul>"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kreyszig Visual Lab — Video &amp; Interactive Hub</title>
<style>{_VIDEO_CSS}</style>
</head>
<body>
<main>
{body}
<footer>Generated by render_video_html.py — 06_video_purposed_html.</footer>
</main>
</body>
</html>
"""


def render_one(chapter: str) -> bool:
    """Build 06_video_purposed_html/<chXX>.html and run validate_video_purposed_html."""
    src_md = THEORY_DIR / f"{chapter}.md"
    if not src_md.exists():
        print(f"[render-video-html] ERROR: theory note not found: {src_md}", file=sys.stderr)
        return False

    md_text = src_md.read_text(encoding="utf-8", errors="replace")
    if validators.has_fenced_code_blocks(md_text):
        print(
            f"[render-video-html] ERROR: {src_md} contains fenced code blocks — "
            "zero-code rule violated.",
            file=sys.stderr,
        )
        return False

    nb_path = _resolve_notebook(chapter)
    if nb_path is None:
        print(
            f"[render-video-html] ERROR: executed/reviewed notebook not found for {chapter}",
            file=sys.stderr,
        )
        return False

    panels = _extract_plotly_panels(nb_path)
    if not panels:
        print(
            f"[render-video-html] ERROR: no Plotly outputs found in {nb_path}",
            file=sys.stderr,
        )
        return False

    videos = _collect_manim_videos(chapter)
    if not videos:
        print(
            f"[render-video-html] ERROR: no rendered Manim .mp4 videos found under "
            f"{WEB_PORT_ROOT / chapter / 'media'} — run `orchestrator.py compile {chapter}` first.",
            file=sys.stderr,
        )
        return False

    out_html = OUT_DIR / f"{chapter}.html"
    rh._atomic_write(out_html, render_video_chapter_html(chapter, md_text, panels, videos))

    ok, errors = validators.validate_video_purposed_html(
        out_html, src_md, expected_graphs=len(panels), expected_videos=len(videos)
    )
    if not ok:
        for err in errors:
            print(f"[render-video-html] ERROR: {err}", file=sys.stderr)
        return False

    print(
        f"[render-video-html] {chapter}: {out_html} "
        f"({len(panels)} Plotly graphs, {len(videos)} Manim videos) — gate PASS"
    )
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="render_video_html.py",
        description="Render 06_video_purposed_html/<chXX>.html with embedded Plotly graphs, "
                    "Colab links, theory notes, and Manim videos.",
    )
    ap.add_argument("chapter", nargs="?", default=None, help="chapter id, e.g. ch01")
    ap.add_argument("--all", action="store_true", help="render all chapters with theory notes")
    args = ap.parse_args(argv)

    if args.all:
        chapters = sorted(p.stem for p in THEORY_DIR.glob("*.md")) if THEORY_DIR.exists() else []
        if not chapters:
            print(f"[render-video-html] ERROR: no theory notes in {THEORY_DIR}", file=sys.stderr)
            return 1
    elif args.chapter:
        chapters = [args.chapter]
    else:
        ap.print_usage(sys.stderr)
        print("[render-video-html] ERROR: specify a chapter or --all", file=sys.stderr)
        return 1

    failures = [ch for ch in chapters if not render_one(ch)]
    rh._atomic_write(OUT_DIR / "index.html", render_video_index_html())
    print(f"[render-video-html] index: {OUT_DIR / 'index.html'}")
    if failures:
        print(f"[render-video-html] FAILED chapters: {', '.join(failures)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

