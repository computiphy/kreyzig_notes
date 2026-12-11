"""Unit & integration tests for render_video_html.py (06_video_purposed_html)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook
import pytest

import render_video_html as rvh
import validators

REPO = Path(__file__).resolve().parent.parent


def _good_note() -> str:
    return (
        "# Chapter 1 — First-Order ODEs\n\n"
        "The model is $y' = ky$ with general solution:\n\n"
        "$$y(t) = c\\,e^{kt}$$\n\n"
        "where $t$ is time, $k$ is the rate, and $c = y(0)$.\n\n"
        "* [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
        "(https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/ch01_sandbox.ipynb)\n"
    )


def _make_executed_plotly_nb() -> nbformat.NotebookNode:
    nb = new_notebook()
    c_md = new_markdown_cell("## Vis 1 — Integral curves of $y' = \\cos x$")
    c_code = new_code_cell(
        "import plotly.graph_objects as go\n"
        "fig = go.Figure(go.Scatter(x=[0, 1], y=[0, 1]))\n"
        "fig.show()"
    )
    c_code.execution_count = 1
    c_code.outputs = [
        nbformat.from_dict({
            "output_type": "display_data",
            "data": {
                "application/vnd.plotly.v1+json": {
                    "data": [{"type": "scatter", "x": [0, 1], "y": [0, 1]}],
                    "layout": {"title": {"text": "Vis 1"}},
                }
            },
            "metadata": {},
        })
    ]
    nb.cells = [c_md, c_code]
    return nb


@pytest.fixture()
def workspace(tmp_path: Path, monkeypatch) -> Path:
    (tmp_path / "theory_notes").mkdir()
    (tmp_path / "03_reviewed_notebooks").mkdir()
    (tmp_path / "02_draft_workspace" / "ch01").mkdir(parents=True)
    (tmp_path / "04_web_port" / "ch01" / "media" / "videos" / "manim_scenes" / "480p15").mkdir(parents=True)
    (tmp_path / "06_video_purposed_html").mkdir()

    # Point module-level directories at tmp_path for hermetic testing.
    monkeypatch.setattr(rvh, "ROOT", tmp_path)
    monkeypatch.setattr(rvh, "THEORY_DIR", tmp_path / "theory_notes")
    monkeypatch.setattr(rvh, "REVIEWED_DIR", tmp_path / "03_reviewed_notebooks")
    monkeypatch.setattr(rvh, "DRAFT_DIR", tmp_path / "02_draft_workspace")
    monkeypatch.setattr(rvh, "WEB_PORT_ROOT", tmp_path / "04_web_port")
    monkeypatch.setattr(rvh, "OUT_DIR", tmp_path / "06_video_purposed_html")

    (tmp_path / "theory_notes" / "ch01.md").write_text(_good_note(), encoding="utf-8")
    nbformat.write(_make_executed_plotly_nb(), str(tmp_path / "03_reviewed_notebooks" / "ch01_visual.ipynb"))
    (tmp_path / "04_web_port" / "ch01" / "index.html").write_text("<!DOCTYPE html><html></html>")

    vid_dir = tmp_path / "04_web_port" / "ch01" / "media" / "videos" / "manim_scenes" / "480p15"
    (vid_dir / "Ch01DemoScene.mp4").write_bytes(b"\x00\x00\x00\x20ftypisom" + b"demo" * 16)
    partial = vid_dir / "partial_movie_files" / "Ch01DemoScene"
    partial.mkdir(parents=True)
    (partial / "part0.mp4").write_bytes(b"ignore-partial")
    return tmp_path


def test_render_video_html_embeds_plotly_colab_and_manim(workspace: Path) -> None:
    rc = rvh.main(["ch01"])
    assert rc == 0

    out = workspace / "06_video_purposed_html" / "ch01.html"
    assert out.exists()
    html = out.read_text(encoding="utf-8")
    assert "Plotly.newPlot(" in html
    assert "colab.research.google.com" in html
    assert 'source src="media/ch01/Ch01DemoScene.mp4"' in html
    assert "part0.mp4" not in html  # partial movie segments excluded
    assert (workspace / "06_video_purposed_html" / "media" / "ch01" / "Ch01DemoScene.mp4").exists()
    assert (workspace / "06_video_purposed_html" / "index.html").exists()

    ok, errors = validators.validate_video_purposed_html(
        out, workspace / "theory_notes" / "ch01.md", expected_graphs=1, expected_videos=1
    )
    assert ok, errors


def test_validator_rejects_missing_video_or_graph(workspace: Path) -> None:
    rvh.main(["ch01"])
    out = workspace / "06_video_purposed_html" / "ch01.html"
    (workspace / "06_video_purposed_html" / "media" / "ch01" / "Ch01DemoScene.mp4").unlink()

    ok, errors = validators.validate_video_purposed_html(
        out, workspace / "theory_notes" / "ch01.md", expected_graphs=1, expected_videos=1
    )
    assert not ok
    assert any("missing or empty video" in e for e in errors)


def test_orchestrator_render_video_html_cli(workspace: Path) -> None:
    env = {**os.environ, "KREYSZIG_HOME": str(workspace)}
    proc = subprocess.run(
        [sys.executable, str(REPO / "orchestrator.py"), "render-video-html", "ch01"],
        env=env, capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert (workspace / "06_video_purposed_html" / "ch01.html").exists()

