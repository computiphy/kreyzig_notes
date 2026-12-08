"""Tests for render_html.py (REQUIREMENTS.md §5.3, §7.1 item 6).

Hermetic via KREYSZIG_HOME; render_html.py runs as a subprocess so its
module-level ROOT picks up the throwaway workspace.

Coverage (per §7.1): good vs. bad theory notes — fenced code blocks fail;
missing artifacts fail; math expressions are preserved verbatim without
Markdown mangling; the rendered page is self-contained (inline CSS, KaTeX,
Colab badges, optional web-port link); the root index lists rendered
chapters; orchestrator `render-html` delegates correctly.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
RENDER = REPO / "render_html.py"
ORCH = REPO / "orchestrator.py"

GOOD_NOTE = """# Chapter 1: Ordinary Differential Equations

## Section 1.1: The Exponential Law

The first-order law

$$\\frac{dy}{dx} = ky$$

states that the rate of change of $y$ is proportional to $y$ itself.
Inline terms like $x_1 * y_2$ and $z^*$ must survive untouched, as must
block math with underscores: $\\alpha_1 \\times \\beta_2$.

A multi-line display equation:

$$
\\mu(x) = e^{\\int P(x)\\,dx}
$$

## Section 1.2: Practical Sandbox

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/ch01_sandbox.ipynb) **Exploration & Visual Sandbox**
"""


@pytest.fixture()
def workspace(tmp_path: Path) -> Path:
    for d in ("theory_notes", "05_standalone_html", "04_web_port"):
        (tmp_path / d).mkdir()
    (tmp_path / "theory_notes" / "ch01.md").write_text(GOOD_NOTE,
                                                       encoding="utf-8")
    return tmp_path


def run_render(workspace: Path, *args: str,
               expect: int | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["KREYSZIG_HOME"] = str(workspace)
    proc = subprocess.run(
        [sys.executable, str(RENDER), *args],
        cwd=REPO, env=env, capture_output=True, text=True, timeout=120,
    )
    if expect is not None:
        assert proc.returncode == expect, (
            f"exit {proc.returncode} != {expect}\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return proc


def read_html(workspace: Path, chapter: str = "ch01") -> str:
    return (workspace / "05_standalone_html" / f"{chapter}.html").read_text(
        encoding="utf-8")


# ---------------------------------------------------------------------------
# Good note: renders, passes the gate, math survives verbatim
# ---------------------------------------------------------------------------

def test_good_note_renders_and_passes_gate(workspace: Path) -> None:
    proc = run_render(workspace, "ch01", expect=0)
    assert "gate PASS" in proc.stdout
    html = read_html(workspace)
    assert "<!DOCTYPE html>" in html
    assert "</html>" in html
    assert "katex" in html.lower()
    assert "colab.research.google.com" in html


def test_math_preserved_verbatim(workspace: Path) -> None:
    run_render(workspace, "ch01", expect=0)
    html = read_html(workspace)
    # Block math (single and multi-line) intact, no Markdown mangling.
    assert r"\frac{dy}{dx} = ky" in html
    assert r"\mu(x) = e^{\int P(x)\,dx}" in html
    # Underscores/asterisks inside math are never converted to emphasis.
    assert r"\alpha_1 \times \beta_2" in html
    assert "$x_1 * y_2$" in html
    assert "$z^*$" in html
    assert "<em>" not in html


def test_index_lists_rendered_chapters(workspace: Path) -> None:
    run_render(workspace, "ch01", expect=0)
    index = (workspace / "05_standalone_html" / "index.html").read_text(
        encoding="utf-8")
    assert "<!DOCTYPE html>" in index
    assert 'href="ch01.html"' in index
    assert "Chapter 1: Ordinary Differential Equations" in index


def test_all_flag_renders_every_note(workspace: Path) -> None:
    (workspace / "theory_notes" / "ch02.md").write_text(
        "# Chapter 2: Second-Order ODEs\n\nBody text.\n\n"
        "[![Open In Colab](https://colab.research.google.com/assets/"
        "colab-badge.svg)](https://colab.research.google.com/github/"
        "computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/ch02_"
        "sandbox.ipynb)\n", encoding="utf-8")
    run_render(workspace, "--all", expect=0)
    for ch in ("ch01", "ch02"):
        assert (workspace / "05_standalone_html" / f"{ch}.html").exists()
    index = (workspace / "05_standalone_html" / "index.html").read_text(
        encoding="utf-8")
    assert 'href="ch01.html"' in index
    assert 'href="ch02.html"' in index


# ---------------------------------------------------------------------------
# Bad inputs: zero-code violation, missing note, missing args
# ---------------------------------------------------------------------------

def test_fenced_code_note_is_refused(workspace: Path) -> None:
    bad = workspace / "theory_notes" / "ch02.md"
    bad.write_text('# Bad Note\n\n```python\nprint("x")\n```\n',
                   encoding="utf-8")
    proc = run_render(workspace, "ch02", expect=1)
    assert "zero-code rule" in proc.stderr
    assert not (workspace / "05_standalone_html" / "ch02.html").exists()


def test_missing_note_exits_1(workspace: Path) -> None:
    proc = run_render(workspace, "ch99", expect=1)
    assert "theory note not found" in proc.stderr


def test_no_arguments_is_usage_error(workspace: Path) -> None:
    proc = run_render(workspace, expect=1)
    assert "specify a chapter or --all" in proc.stderr


# ---------------------------------------------------------------------------
# Web-port link is conditional on Stage 5 output (§5.3)
# ---------------------------------------------------------------------------

def test_webport_link_absent_before_compile(workspace: Path) -> None:
    run_render(workspace, "ch01", expect=0)
    assert "04_web_port/ch01/index.html" not in read_html(workspace)


def test_webport_link_present_after_compile(workspace: Path) -> None:
    web = workspace / "04_web_port" / "ch01"
    web.mkdir(parents=True)
    (web / "index.html").write_text("<!DOCTYPE html><html></html>",
                                    encoding="utf-8")
    run_render(workspace, "ch01", expect=0)
    assert 'href="../04_web_port/ch01/index.html"' in read_html(workspace)


# ---------------------------------------------------------------------------
# Orchestrator delegation (§5.4 render-html subcommand)
# ---------------------------------------------------------------------------

def test_orchestrator_render_html_delegates(workspace: Path) -> None:
    env = dict(os.environ)
    env["KREYSZIG_HOME"] = str(workspace)
    proc = subprocess.run(
        [sys.executable, str(ORCH), "render-html", "ch01"],
        cwd=REPO, env=env, capture_output=True, text=True, timeout=120,
    )
    assert proc.returncode == 0, proc.stderr
    assert (workspace / "05_standalone_html" / "ch01.html").exists()