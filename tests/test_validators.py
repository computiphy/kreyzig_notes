"""Unit tests for validators.py (REQUIREMENTS.md §7.1).

Covers good vs. bad fixtures for every deterministic gate:
chapter markdown, PLAN.md, notebooks (structure, Colab safety, executed
interactivity, provenance mtime), CRITIQUE.json, web port, and standalone HTML.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import nbformat
import pytest

import validators


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_notebook(
    *,
    n_md: int = 2,
    n_code: int = 2,
    code_sources: list[str] | None = None,
    executed_output_mimes: list[str] | None = None,
) -> nbformat.NotebookNode:
    nb = nbformat.v4.new_notebook()
    cells = []
    for i in range(n_md):
        cells.append(nbformat.v4.new_markdown_cell(f"# Markdown cell {i}\n\nExplains the concept."))
    sources = code_sources or [
        "import plotly.graph_objects as go\nimport numpy as np\nfrom ipywidgets import interact, FloatSlider",
        "fig = go.Figure()\nprint(fig)",
    ]
    for i, src in enumerate(sources[:n_code]):
        cell = nbformat.v4.new_code_cell(src)
        if executed_output_mimes and i == 0:
            data = {m: {"fake": "payload"} for m in executed_output_mimes}
            cell.outputs = [nbformat.v4.new_output("display_data", data=data)]
        cells.append(cell)
    nb.cells = cells
    return nb


def write_nb(path: Path, nb: nbformat.NotebookNode) -> Path:
    nbformat.write(nb, str(path))
    return path


GOOD_BUILDER = (
    "import nbformat\n"
    "from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell\n"
    "nb = new_notebook()\n"
    "nbformat.write(nb, 'out.ipynb')\n"
)


# ---------------------------------------------------------------------------
# 1. validate_chapter_md
# ---------------------------------------------------------------------------

class TestChapterMd:
    def test_good(self, tmp_path):
        p = tmp_path / "ch01.md"
        p.write_text("# Chapter 1\n\n" + ("Ordinary differential equations. " * 100))
        ok, errors = validators.validate_chapter_md(p)
        assert ok, errors
        assert errors == []

    def test_missing(self, tmp_path):
        ok, errors = validators.validate_chapter_md(tmp_path / "nope.md")
        assert not ok
        assert any("not found" in e for e in errors)

    def test_too_small(self, tmp_path):
        p = tmp_path / "ch01.md"
        p.write_text("# tiny")
        ok, errors = validators.validate_chapter_md(p)
        assert not ok
        assert any("too small" in e for e in errors)

    def test_data_image_uri(self, tmp_path):
        p = tmp_path / "ch01.md"
        p.write_text("# Chapter 1\n\n![fig](data:image/png;base64,AAAA)\n" + ("x " * 1000))
        ok, errors = validators.validate_chapter_md(p)
        assert not ok
        assert any("data:image" in e for e in errors)


# ---------------------------------------------------------------------------
# 2. validate_plan
# ---------------------------------------------------------------------------

GOOD_PLAN = """# PLAN ch01

## Section 1.1: Basic Concepts

### Theorems & Key Concepts
...

### Visualization
**Type:** 3D surface plot
**Equation:** $y'' + p(t)y' + q(t)y = g(t)$
**Sliders:**
- p: 0.0 to 5.0
**Aha! Edge Case:** resonance when forcing matches natural frequency
"""


class TestPlan:
    def test_good(self, tmp_path):
        p = tmp_path / "PLAN.md"
        p.write_text(GOOD_PLAN)
        ok, errors = validators.validate_plan(p)
        assert ok, errors

    def test_missing(self, tmp_path):
        ok, errors = validators.validate_plan(tmp_path / "PLAN.md")
        assert not ok
        assert any("not found" in e for e in errors)

    @pytest.mark.parametrize(
        "drop,expected",
        [
            ("## Section 1.1: Basic Concepts", "## Section"),
            ("### Visualization", "Visualization"),
            ("**Equation:** $y'' + p(t)y' + q(t)y = g(t)$", "Equation"),
            ("**Sliders:**\n- p: 0.0 to 5.0", "Sliders"),
        ],
    )
    def test_missing_element(self, tmp_path, drop, expected):
        p = tmp_path / "PLAN.md"
        p.write_text(GOOD_PLAN.replace(drop, ""))
        ok, errors = validators.validate_plan(p)
        assert not ok
        assert any(expected in e for e in errors), errors


# ---------------------------------------------------------------------------
# 3. validate_notebook
# ---------------------------------------------------------------------------

class TestNotebook:
    def test_good_static(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook())
        time.sleep(0.01)
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert ok, errors

    def test_missing_builder(self, tmp_path):
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook())
        ok, errors = validators.validate_notebook(nb_path, tmp_path / "build_notebook.py")
        assert not ok
        assert any("provenance" in e for e in errors)

    def test_builder_without_nbformat_import(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text("print('hello')\n")
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook())
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert not ok
        assert any("nbformat" in e for e in errors)

    def test_stale_mtime_fails_by_default(self, tmp_path):
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook())
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        os.utime(nb_path, (1000000000, 1000000000))  # notebook older than builder
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert not ok
        assert any("stale" in e for e in errors)

    def test_stale_mtime_passes_with_env_escape_hatch(self, tmp_path, monkeypatch):
        monkeypatch.setenv("KREYSZIG_SKIP_MTIME_CHECK", "1")
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook())
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        os.utime(nb_path, (1000000000, 1000000000))
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert ok, errors

    def test_too_few_cells(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook(n_md=1, n_code=1))
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert not ok
        assert any("markdown cells" in e for e in errors)
        assert any("code cells" in e for e in errors)

    def test_forbidden_ipympl_in_code_cell_fails(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        sources = [
            "%matplotlib widget\nimport plotly.graph_objects as go\nimport ipywidgets",
            "import plotly.graph_objects as go\nfrom ipywidgets import interact",
        ]
        nb_path = write_nb(
            tmp_path / "ch01_visual.ipynb",
            make_notebook(code_sources=sources),
        )
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert not ok
        assert any("ipympl" in e or "forbidden" in e for e in errors)

    def test_ipympl_mentioned_in_markdown_passes(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        nb = make_notebook()
        nb.cells[0].source = (
            "# Why not ipympl?\n\nWe avoid `%matplotlib widget` and the ipympl backend "
            "because they do not render in Google Colab. plotly + ipywidgets are used instead."
        )
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", nb)
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert ok, errors

    def test_missing_plotly_import(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        sources = [
            "import numpy as np\nfrom ipywidgets import interact",
            "import numpy as np\nprint('no plotly here')",
        ]
        nb_path = write_nb(
            tmp_path / "ch01_visual.ipynb",
            make_notebook(code_sources=sources),
        )
        ok, errors = validators.validate_notebook(nb_path, builder)
        assert not ok
        assert any("plotly.graph_objects" in e for e in errors)

    def test_executed_missing_widget_output_fails(self, tmp_path):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", make_notebook())
        ok, errors = validators.validate_notebook(nb_path, builder, executed=True)
        assert not ok
        assert any("widget/Plotly output" in e for e in errors)

    @pytest.mark.parametrize(
        "mime",
        [
            "application/vnd.jupyter.widget-view+json",
            "application/vnd.plotly.v1+json",
        ],
    )
    def test_executed_with_interactivity_output(self, tmp_path, mime):
        builder = tmp_path / "build_notebook.py"
        builder.write_text(GOOD_BUILDER)
        nb = make_notebook(executed_output_mimes=[mime])
        nb_path = write_nb(tmp_path / "ch01_visual.ipynb", nb)
        ok, errors = validators.validate_notebook(nb_path, builder, executed=True)
        assert ok, errors


# ---------------------------------------------------------------------------
# 4. validate_critique
# ---------------------------------------------------------------------------

class TestCritique:
    def _write(self, tmp_path, payload) -> Path:
        p = tmp_path / "CRITIQUE.json"
        if isinstance(payload, str):
            p.write_text(payload)
        else:
            p.write_text(json.dumps(payload))
        return p

    def test_good_pass(self, tmp_path):
        p = self._write(tmp_path, {"approved": True, "score": 9, "improvements": []})
        ok, errors = validators.validate_critique(p)
        assert ok, errors

    def test_good_fail_with_improvements(self, tmp_path):
        p = self._write(
            tmp_path,
            {"approved": False, "score": 7, "improvements": ["Add resonance slider"]},
        )
        ok, errors = validators.validate_critique(p)
        assert ok, errors

    def test_malformed_json(self, tmp_path):
        p = self._write(tmp_path, "{not json,,,")
        ok, errors = validators.validate_critique(p)
        assert not ok
        assert any("malformed" in e for e in errors)

    def test_code_fenced_json(self, tmp_path):
        p = self._write(
            tmp_path,
            '```json\n{"approved": true, "score": 9, "improvements": []}\n```',
        )
        ok, errors = validators.validate_critique(p)
        assert not ok
        assert any("code fences" in e for e in errors)

    def test_extra_keys(self, tmp_path):
        p = self._write(
            tmp_path,
            {"approved": True, "score": 9, "improvements": [], "verdict": "LGTM"},
        )
        ok, errors = validators.validate_critique(p)
        assert not ok
        assert any("additionalProperties" in e or "schema violation" in e or "verdict" in e for e in errors)

    def test_score_out_of_range(self, tmp_path):
        p = self._write(tmp_path, {"approved": True, "score": 11, "improvements": []})
        ok, errors = validators.validate_critique(p)
        assert not ok

    def test_approved_false_empty_improvements(self, tmp_path):
        p = self._write(tmp_path, {"approved": False, "score": 7, "improvements": []})
        ok, errors = validators.validate_critique(p)
        assert not ok
        assert any("improvements" in e for e in errors)

    def test_score_below_9_empty_improvements(self, tmp_path):
        p = self._write(tmp_path, {"approved": True, "score": 8, "improvements": []})
        ok, errors = validators.validate_critique(p)
        assert not ok
        assert any("improvements" in e for e in errors)

    def test_missing_file(self, tmp_path):
        ok, errors = validators.validate_critique(tmp_path / "CRITIQUE.json")
        assert not ok


# ---------------------------------------------------------------------------
# 5. validate_web_port
# ---------------------------------------------------------------------------

class TestWebPort:
    def _make_web_dir(self, tmp_path, *, with_mp4: bool = False) -> Path:
        web = tmp_path / "ch01"
        web.mkdir()
        (web / "index.html").write_text("<!DOCTYPE html><html><body>web port</body></html>")
        (web / "scene.js").write_text("import * as THREE from 'three';\n")
        (web / "manim_scenes.py").write_text(
            "from manim import Scene, Square\n\nclass Ch01Scene(Scene):\n    def construct(self):\n        self.add(Square())\n"
        )
        if with_mp4:
            media = web / "media" / "videos" / "manim_scenes" / "480p15"
            media.mkdir(parents=True)
            (media / "Ch01Scene.mp4").write_bytes(b"\x00\x00\x00\x20ftypisom" + b"x" * 64)
        return web

    def test_missing_dir(self, tmp_path):
        ok, errors = validators.validate_web_port(tmp_path / "nope")
        assert not ok
        assert any("not found" in e for e in errors)

    def test_missing_files(self, tmp_path):
        web = tmp_path / "ch01"
        web.mkdir()
        (web / "index.html").write_text("<html></html>")
        ok, errors = validators.validate_web_port(web, mock_manim=True)
        assert not ok
        assert any("scene.js" in e for e in errors)
        assert any("manim_scenes.py" in e for e in errors)

    def test_empty_file(self, tmp_path):
        web = self._make_web_dir(tmp_path)
        (web / "scene.js").write_text("")
        ok, errors = validators.validate_web_port(web, mock_manim=True)
        assert not ok
        assert any("empty" in e for e in errors)

    def test_mock_manim_creates_dummy_mp4(self, tmp_path):
        web = self._make_web_dir(tmp_path)
        ok, errors = validators.validate_web_port(web, mock_manim=True)
        assert ok, errors
        assert (web / "media" / "mock_manim_render.mp4").exists()

    def test_production_manim_missing_binary(self, tmp_path, monkeypatch):
        monkeypatch.setattr(validators.shutil, "which", lambda name: None)
        web = self._make_web_dir(tmp_path)
        ok, errors = validators.validate_web_port(web, mock_manim=False)
        assert not ok
        assert any("manim binary not found" in e for e in errors)

    def test_production_manim_timeout(self, tmp_path, monkeypatch):
        import subprocess

        monkeypatch.setattr(validators.shutil, "which", lambda name: "/usr/bin/manim")

        def fake_run(*args, **kwargs):
            raise subprocess.TimeoutExpired(cmd="manim", timeout=kwargs.get("timeout", 600))

        monkeypatch.setattr(validators.subprocess, "run", fake_run)
        web = self._make_web_dir(tmp_path)
        ok, errors = validators.validate_web_port(web, mock_manim=False)
        assert not ok
        assert any("timed out" in e for e in errors)

    def test_production_manim_nonzero_exit(self, tmp_path, monkeypatch):
        import subprocess

        monkeypatch.setattr(validators.shutil, "which", lambda name: "/usr/bin/manim")
        monkeypatch.setattr(
            validators.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 1, stdout="", stderr="LaTeXError: foo"),
        )
        web = self._make_web_dir(tmp_path)
        ok, errors = validators.validate_web_port(web, mock_manim=False)
        assert not ok
        assert any("LaTeXError" in e for e in errors)

    def test_production_manim_success_without_mp4(self, tmp_path, monkeypatch):
        import subprocess

        monkeypatch.setattr(validators.shutil, "which", lambda name: "/usr/bin/manim")
        monkeypatch.setattr(
            validators.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="", stderr=""),
        )
        web = self._make_web_dir(tmp_path)  # no mp4 produced
        ok, errors = validators.validate_web_port(web, mock_manim=False)
        assert not ok
        assert any("no .mp4" in e for e in errors)

    def test_production_manim_success(self, tmp_path, monkeypatch):
        import subprocess

        monkeypatch.setattr(validators.shutil, "which", lambda name: "/usr/bin/manim")
        monkeypatch.setattr(
            validators.subprocess,
            "run",
            lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="", stderr=""),
        )
        web = self._make_web_dir(tmp_path, with_mp4=True)
        ok, errors = validators.validate_web_port(web, mock_manim=False)
        assert ok, errors


# ---------------------------------------------------------------------------
# 6. validate_standalone_html
# ---------------------------------------------------------------------------

GOOD_THEORY_MD = """# Chapter 1: Ordinary Differential Equations

## Section 1.1: Basic Concepts

The general first-order ODE is $\\frac{dy}{dt} = f(t, y)$ where $y$ is the
dependent variable and $t$ the independent variable.

$$\\frac{d^2y}{dx^2} + p\\frac{dy}{dx} + qy = g(x)$$

## 🚀 Practical Sandboxes (Google Colab)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/ch01_sandbox.ipynb) **Exploration Sandbox**
"""

GOOD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Chapter 1</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<style>body { font-family: system-ui; max-width: 46rem; margin: 2rem auto; }</style>
</head>
<body>
<h1>Chapter 1: Ordinary Differential Equations</h1>
<p>The general first-order ODE is <span class="math">\\frac{dy}{dt} = f(t, y)</span></p>
<a href="https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/ch01_sandbox.ipynb">Open In Colab</a>
</body>
</html>
"""


class TestStandaloneHtml:
    def test_good(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML)
        ok, errors = validators.validate_standalone_html(html, md)
        assert ok, errors

    def test_theory_note_with_code_block_fails(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD + "\n```python\nimport numpy as np\n```\n")
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML)
        ok, errors = validators.validate_standalone_html(html, md)
        assert not ok
        assert any("fenced code blocks" in e or "zero-code" in e for e in errors)

    def test_missing_html(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        ok, errors = validators.validate_standalone_html(tmp_path / "ch01.html", md)
        assert not ok

    def test_missing_doctype(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML.replace("<!DOCTYPE html>", ""))
        ok, errors = validators.validate_standalone_html(html, md)
        assert not ok
        assert any("DOCTYPE" in e for e in errors)

    def test_missing_colab_badge(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML.replace("colab.research.google.com", "example.invalid"))
        ok, errors = validators.validate_standalone_html(html, md)
        assert not ok
        assert any("Colab" in e for e in errors)

    def test_missing_katex(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML.replace("katex", "mathjax").replace("KATEX", "mathjax"))
        ok, errors = validators.validate_standalone_html(html, md)
        assert not ok
        assert any("KaTeX" in e for e in errors)

    def test_broken_local_stylesheet(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML.replace(
            'https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css',
            'assets/katex.css',
        ))
        ok, errors = validators.validate_standalone_html(html, md)
        assert not ok
        assert any("missing local asset" in e for e in errors)

    def test_math_expressions_not_mangled(self, tmp_path):
        """Markdown emphasis inside $...$ must survive verbatim in the HTML."""
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        html = tmp_path / "ch01.html"
        html.write_text(GOOD_HTML + "\n<!-- $x_{1} * y^{2}$ preserved -->\n</html>")
        ok, errors = validators.validate_standalone_html(html, md)
        assert ok, errors
        assert "$x_{1} * y^{2}$" in html.read_text()


class TestTheoryNote:
    def test_good_theory_note_passes(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD)
        ok, errors = validators.validate_theory_note(md)
        assert ok, errors

    def test_fenced_code_block_fails(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD + "\n```python\nprint(1)\n```\n")
        ok, errors = validators.validate_theory_note(md)
        assert not ok
        assert any("zero-code" in e for e in errors)

    def test_missing_colab_badge_fails(self, tmp_path):
        md = tmp_path / "ch01.md"
        md.write_text(GOOD_THEORY_MD.replace("colab.research.google.com", "example.invalid"))
        ok, errors = validators.validate_theory_note(md)
        assert not ok
        assert any("Colab" in e for e in errors)