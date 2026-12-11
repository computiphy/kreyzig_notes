"""Deterministic validation gates for the kreyszig-visual-lab pipeline.

Every validator returns ``(passed: bool, errors: list[str])`` with exact,
actionable error strings (REQUIREMENTS.md §5.2). The LLM never certifies its
own output — only these functions and ``orchestrator.py`` own gates.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat
from jsonschema import Draft202012Validator

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

MIN_CHAPTER_BYTES = 1024  # > 1 KB


def _fail(errors: list[str], msg: str) -> tuple[bool, list[str]]:
    errors.append(msg)
    return False, errors


# ---------------------------------------------------------------------------
# 1. validate_chapter_md
# ---------------------------------------------------------------------------

def validate_chapter_md(md_path: Path) -> tuple[bool, list[str]]:
    """Stage 0 post-ingestion gate for extracted chapter markdown."""
    md_path = Path(md_path)
    errors: list[str] = []

    if not md_path.exists():
        return _fail(errors, f"Chapter markdown not found: {md_path}")
    if md_path.stat().st_size < MIN_CHAPTER_BYTES:
        return _fail(
            errors,
            f"Chapter markdown too small ({md_path.stat().st_size} bytes < {MIN_CHAPTER_BYTES}): {md_path}",
        )

    text = md_path.read_text(encoding="utf-8", errors="replace")
    if "data:image" in text:
        n = text.count("data:image")
        return _fail(
            errors,
            f"Chapter markdown contains {n} embedded data:image URI(s) — re-extract with "
            f"pymupdf4llm.to_markdown(..., write_images=False): {md_path}",
        )

    return True, errors


# ---------------------------------------------------------------------------
# 2. validate_plan
# ---------------------------------------------------------------------------

_PLAN_CHECKS = [
    (re.compile(r"^##\s+Section", re.MULTILINE | re.IGNORECASE),
     "Missing at least one '## Section ...' heading"),
    (re.compile(r"^###\s+Visualization", re.MULTILINE | re.IGNORECASE),
     "Missing at least one '### Visualization' subheading"),
    (re.compile(r"\*\*Equation:\*\*", re.IGNORECASE),
     "Missing at least one '**Equation:**' line"),
    (re.compile(r"\*\*Sliders:\*\*", re.IGNORECASE),
     "Missing at least one '**Sliders:**' block"),
]


def validate_plan(plan_path: Path) -> tuple[bool, list[str]]:
    """Stage 1 gate: PLAN.md must contain the required structural elements."""
    plan_path = Path(plan_path)
    errors: list[str] = []

    if not plan_path.exists():
        return _fail(errors, f"PLAN.md not found: {plan_path}")

    text = plan_path.read_text(encoding="utf-8", errors="replace")
    for pattern, msg in _PLAN_CHECKS:
        if not pattern.search(text):
            errors.append(f"{msg} in {plan_path}")

    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 3. validate_notebook
# ---------------------------------------------------------------------------

_FORBIDDEN_CODE_PATTERNS = ["%matplotlib widget", "ipympl", "tkinter"]
_REQUIRED_IMPORTS = ["plotly.graph_objects"]


def validate_notebook(
    ipynb_path: Path,
    builder_py: Path,
    executed: bool = False,
) -> tuple[bool, list[str]]:
    """Stage 2 gate for generated notebooks.

    Checks provenance (builder script + mtime), structure (>= 2 markdown and
    >= 2 code cells), Colab safety (forbidden backend libraries in *code*
    cells only; required plotly/ipywidgets imports), and — when
    ``executed=True`` — interactivity MIME outputs.
    """
    ipynb_path = Path(ipynb_path)
    builder_py = Path(builder_py)
    errors: list[str] = []

    # --- Provenance ---
    if not builder_py.exists():
        errors.append(f"Builder script not found (provenance): {builder_py}")
    else:
        builder_src = builder_py.read_text(encoding="utf-8", errors="replace")
        if "import nbformat" not in builder_src and "from nbformat" not in builder_src:
            errors.append(
                f"Builder script does not 'import nbformat' (provenance): {builder_py}"
            )
        skip_mtime = os.environ.get("KREYSZIG_SKIP_MTIME_CHECK") == "1"
        if (
            not skip_mtime
            and ipynb_path.exists()
            and ipynb_path.stat().st_mtime < builder_py.stat().st_mtime
        ):
            errors.append(
                f"Notebook is older than builder script (stale artifact): {ipynb_path} "
                f"< {builder_py}. Re-run the builder or set KREYSZIG_SKIP_MTIME_CHECK=1 "
                f"for container/copy workflows."
            )

    if not ipynb_path.exists():
        return False, errors

    # --- Structure ---
    try:
        nb = nbformat.read(str(ipynb_path), as_version=4)
    except Exception as exc:  # noqa: BLE001
        return _fail(errors, f"Notebook failed to parse via nbformat: {ipynb_path}: {exc}")

    md_cells = [c for c in nb.cells if c.cell_type == "markdown"]
    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    if len(md_cells) < 2:
        errors.append(f"Notebook has {len(md_cells)} markdown cells (< 2 required): {ipynb_path}")
    if len(code_cells) < 2:
        errors.append(f"Notebook has {len(code_cells)} code cells (< 2 required): {ipynb_path}")

    # --- Colab safety (code cells only) ---
    for cell in code_cells:
        src = cell.get("source", "")
        for token in _FORBIDDEN_CODE_PATTERNS:
            if token in src:
                errors.append(
                    f"Code cell contains forbidden '{token}' (Colab-unsafe backend): {ipynb_path}"
                )

    joined_code = "\n".join(c.get("source", "") for c in code_cells)
    for token in _REQUIRED_IMPORTS:
        if token not in joined_code:
            errors.append(
                f"No code cell imports '{token}' (required for Colab interactivity): {ipynb_path}"
            )

    # --- Executed interactivity check ---
    if executed:
        found_widget_output = False
        for cell in code_cells:
            for out in cell.get("outputs", []) or []:
                mime = ""
                if out.get("output_type") == "display_data" or out.get("output_type") == "execute_result":
                    mime = " ".join((out.get("data") or {}).keys())
                elif out.get("output_type") == "display_data":
                    mime = " ".join((out.get("data") or {}).keys())
                if (
                    "application/vnd.jupyter.widget-view+json" in mime
                    or "application/vnd.plotly.v1+json" in mime
                ):
                    found_widget_output = True
                    break
            if found_widget_output:
                break
        if not found_widget_output:
            errors.append(
                "Executed notebook has no widget/Plotly output "
                "(missing 'application/vnd.jupyter.widget-view+json' or "
                "'application/vnd.plotly.v1+json'): " + str(ipynb_path)
            )

    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 4. validate_critique
# ---------------------------------------------------------------------------

_CRITIQUE_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "score": {"type": "integer", "minimum": 1, "maximum": 10},
        "improvements": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["approved", "score", "improvements"],
    "additionalProperties": False,
}


def validate_critique(critique_path: Path) -> tuple[bool, list[str]]:
    """Stage 3 gate: CRITIQUE.json must match the strict schema."""
    critique_path = Path(critique_path)
    errors: list[str] = []

    if not critique_path.exists():
        return _fail(errors, f"CRITIQUE.json not found: {critique_path}")

    raw = critique_path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return _fail(errors, f"CRITIQUE.json is not valid UTF-8: {critique_path}: {exc}")

    # Reject Markdown code fences wrapped around JSON (pedagogical-critic rule).
    stripped = text.strip()
    if stripped.startswith("```"):
        return _fail(
            errors,
            f"CRITIQUE.json is wrapped in Markdown code fences — write raw JSON only: {critique_path}",
        )

    try:
        data = json.loads(stripped)
    except json.JSONDecodeError as exc:
        return _fail(errors, f"CRITIQUE.json is malformed JSON: {critique_path}: {exc}")

    validator = Draft202012Validator(_CRITIQUE_SCHEMA)
    schema_errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
    for err in schema_errors:
        loc = "/".join(str(p) for p in err.path) or "(root)"
        errors.append(f"CRITIQUE.json schema violation at '{loc}': {err.message} ({critique_path})")
    if schema_errors:
        return False, errors

    if (not data["approved"]) or data["score"] < 9:
        if not data["improvements"]:
            errors.append(
                f"CRITIQUE.json has approved={data['approved']} and/or score={data['score']} "
                f"but 'improvements' is empty — must be non-empty: {critique_path}"
            )

    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 5. validate_web_port
# ---------------------------------------------------------------------------

_WEB_PORT_FILES = ["index.html", "scene.js", "manim_scenes.py"]
_MANIM_TIMEOUT = 600  # seconds; allows texlive cold-start on first render


def validate_web_port(
    web_dir: Path,
    mock_manim: bool = False,
    real_manim: bool | None = None,
) -> tuple[bool, list[str]]:
    """Stage 5 gate for the Three.js web port + Manim scenes.

    Verifies required source files exist and are non-empty. In production
    (``mock_manim=False``) runs ``manim -ql manim_scenes.py`` with
    ``cwd=web_dir`` and ``timeout=600``; in mock mode creates and verifies a
    deterministic dummy ``.mp4`` so CI runs without texlive.
    """
    web_dir = Path(web_dir)
    errors: list[str] = []

    if not web_dir.exists():
        return _fail(errors, f"Web port directory not found: {web_dir}")

    for name in _WEB_PORT_FILES:
        p = web_dir / name
        if not p.exists():
            errors.append(f"Missing required web port file: {p}")
        elif p.stat().st_size == 0:
            errors.append(f"Required web port file is empty: {p}")
    if errors:
        return False, errors

    if mock_manim and not real_manim:
        media_dir = web_dir / "media"
        media_dir.mkdir(parents=True, exist_ok=True)
        dummy = media_dir / "mock_manim_render.mp4"
        if not dummy.exists():
            # Minimal deterministic placeholder (ftyp box header + payload).
            dummy.write_bytes(b"\x00\x00\x00\x20ftypisom" + b"kreyszig-visual-lab-mock" * 4)
        if not dummy.exists() or dummy.stat().st_size == 0:
            errors.append(f"Mock Manim render failed to produce dummy .mp4: {dummy}")
        return (len(errors) == 0), errors

    # Production Manim run.
    manim_bin = shutil.which("manim")
    if manim_bin is None:
        return _fail(
            errors,
            "manim binary not found on PATH — install Manim plus system deps "
            "(ffmpeg, LaTeX) before running production compile (REQUIREMENTS.md §3.1)",
        )

    env = os.environ.copy()
    extra_bins = [str(Path(manim_bin).parent), str(Path(sys.executable).parent)]
    env["PATH"] = os.pathsep.join(extra_bins + [env.get("PATH", "")])

    try:
        proc = subprocess.run(
            [manim_bin, "-ql", "-a", "manim_scenes.py"],
            cwd=str(web_dir),
            env=env,
            capture_output=True,
            text=True,
            timeout=_MANIM_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return _fail(
            errors,
            f"manim -ql -a timed out after {_MANIM_TIMEOUT}s in {web_dir} "
            f"(retryable; check texlive cold-start)",
        )

    if proc.returncode != 0:
        stderr_tail = (proc.stderr or "").strip()[-2000:]
        return _fail(
            errors,
            f"manim -ql -a exited with code {proc.returncode} in {web_dir}:\n{stderr_tail}",
        )

    media_dir = web_dir / "media"
    mp4s = [
        p for p in (media_dir.rglob("*.mp4") if media_dir.exists() else [])
        if "partial_movie_files" not in p.parts
    ]
    if not mp4s:
        return _fail(
            errors,
            f"manim -ql -a succeeded but produced no .mp4 (excluding partial_movie_files) under {media_dir / '*'}",
        )

    return True, errors


# ---------------------------------------------------------------------------
# 6. validate_standalone_html
# ---------------------------------------------------------------------------

_FENCED_CODE_RE = re.compile(r"^```", re.MULTILINE)


def has_fenced_code_blocks(md_text: str) -> bool:
    """True if the markdown contains any fenced code block (AGENTS.md zero-code rule)."""
    return bool(_FENCED_CODE_RE.search(md_text))


def validate_standalone_html(html_path: Path, source_md: Path) -> tuple[bool, list[str]]:
    """Gate for render_html.py output: self-contained theory HTML page."""
    html_path = Path(html_path)
    source_md = Path(source_md)
    errors: list[str] = []

    # --- Source theory note zero-code check (AGENTS.md) ---
    if not source_md.exists():
        errors.append(f"Theory source markdown not found: {source_md}")
    else:
        src_text = source_md.read_text(encoding="utf-8", errors="replace")
        if has_fenced_code_blocks(src_text):
            errors.append(
                f"Theory note contains fenced code blocks (``` ) — zero-code rule violated: {source_md}"
            )

    # --- HTML checks ---
    if not html_path.exists():
        errors.append(f"Standalone HTML not found: {html_path}")
        return False, errors

    try:
        html = html_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return _fail(errors, f"Standalone HTML is not valid UTF-8: {html_path}: {exc}")

    if not html.strip():
        errors.append(f"Standalone HTML is empty: {html_path}")
        return False, errors

    if "<!DOCTYPE html>" not in html:
        errors.append(f"Standalone HTML missing '<!DOCTYPE html>': {html_path}")
    if "</html>" not in html:
        errors.append(f"Standalone HTML missing closing '</html>': {html_path}")

    if "katex" not in html.lower():
        errors.append(
            f"Standalone HTML has no KaTeX math rendering assets/delimiters: {html_path}"
        )
    if "colab.research.google.com" not in html:
        errors.append(
            f"Standalone HTML has no Colab launch badge links: {html_path}"
        )

    # --- No broken local relative stylesheet/script dependencies ---
    for match in re.finditer(
        r"<(?:link[^>]+href|script[^>]+src)=[\"']([^\"']+)[\"']", html, re.IGNORECASE
    ):
        ref = match.group(1)
        if ref.startswith(("http://", "https://", "//", "data:")):
            continue  # remote or inline asset — allowed (CDN KaTeX)
        ref_path = (html_path.parent / ref.split("?")[0].split("#")[0]).resolve()
        if not ref_path.exists():
            errors.append(
                f"Standalone HTML references missing local asset '{ref}' "
                f"(resolved: {ref_path}) — inline CSS for standalone file:// viewing: {html_path}"
            )

    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 7. validate_video_purposed_html (06_video_purposed_html)
# ---------------------------------------------------------------------------

def validate_video_purposed_html(
    html_path: Path,
    source_md: Path,
    expected_graphs: int = 1,
    expected_videos: int = 1,
) -> tuple[bool, list[str]]:
    """Gate for 06_video_purposed_html/<chXX>.html: theory + embedded Colab graphs + Manim videos."""
    html_path = Path(html_path)
    source_md = Path(source_md)
    errors: list[str] = []

    if not source_md.exists():
        errors.append(f"Theory source markdown not found: {source_md}")
    else:
        src_text = source_md.read_text(encoding="utf-8", errors="replace")
        if has_fenced_code_blocks(src_text):
            errors.append(
                f"Theory note contains fenced code blocks (``` ) — zero-code rule violated: {source_md}"
            )

    if not html_path.exists():
        errors.append(f"Video-purposed HTML not found: {html_path}")
        return False, errors

    try:
        html = html_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return _fail(errors, f"Video-purposed HTML is not valid UTF-8: {html_path}: {exc}")

    if not html.strip():
        errors.append(f"Video-purposed HTML is empty: {html_path}")
        return False, errors

    for marker in ("<!DOCTYPE html>", "</html>"):
        if marker not in html:
            errors.append(f"Video-purposed HTML missing '{marker}': {html_path}")
    if "katex" not in html.lower():
        errors.append(f"Video-purposed HTML missing KaTeX math rendering: {html_path}")
    if "colab.research.google.com" not in html:
        errors.append(f"Video-purposed HTML missing Google Colab launch links: {html_path}")

    # Embedded Plotly graphs check
    n_plots = html.count("Plotly.newPlot(")
    if "plotly" not in html.lower() or n_plots < expected_graphs:
        errors.append(
            f"Video-purposed HTML has {n_plots} embedded Plotly.newPlot() graph(s) "
            f"(< {expected_graphs} expected): {html_path}"
        )

    # Embedded <video> elements & local .mp4 targets check
    video_srcs = re.findall(r'<source[^>]+src=["\']([^"\']+\.mp4)["\']', html, re.IGNORECASE)
    if len(video_srcs) < expected_videos:
        errors.append(
            f"Video-purposed HTML has {len(video_srcs)} embedded Manim <video> source(s) "
            f"(< {expected_videos} expected): {html_path}"
        )
    for src in video_srcs:
        resolved = (html_path.parent / src.split("?")[0].split("#")[0]).resolve()
        if not resolved.exists() or resolved.stat().st_size == 0:
            errors.append(
                f"Video-purposed HTML references missing or empty video '{src}' "
                f"(resolved: {resolved}): {html_path}"
            )

    # Broken local stylesheet/script check (allow CDN https://)
    for match in re.finditer(
        r"<(?:link[^>]+href|script[^>]+src)=[\"']([^\"']+)[\"']", html, re.IGNORECASE
    ):
        ref = match.group(1)
        if ref.startswith(("http://", "https://", "//", "data:")):
            continue
        ref_path = (html_path.parent / ref.split("?")[0].split("#")[0]).resolve()
        if not ref_path.exists():
            errors.append(
                f"Video-purposed HTML references missing local asset '{ref}': {html_path}"
            )

    return (len(errors) == 0), errors


# ---------------------------------------------------------------------------
# 8. validate_theory_note (Stage 4: AGENTS.md §3 pure-theory gate)
# ---------------------------------------------------------------------------

def validate_theory_note(md_path: Path) -> tuple[bool, list[str]]:
    """Stage 4 gate for theory_notes/<chXX>.md (zero code, LaTeX math, Colab badge)."""
    md_path = Path(md_path)
    errors: list[str] = []

    if not md_path.exists():
        return _fail(errors, f"Theory note not found: {md_path}")
    if md_path.stat().st_size < 300:
        errors.append(
            f"Theory note too small ({md_path.stat().st_size} bytes < 300): {md_path}"
        )

    text = md_path.read_text(encoding="utf-8", errors="replace")
    if has_fenced_code_blocks(text):
        errors.append(
            f"Theory note contains fenced code blocks (``` ) — zero-code rule "
            f"(AGENTS.md §3) violated: {md_path}"
        )
    if "$" not in text:
        errors.append(f"Theory note contains no LaTeX math ($...$ / $$...$$): {md_path}")
    if "colab.research.google.com" not in text:
        errors.append(
            f"Theory note missing Google Colab launch badge link "
            f"(AGENTS.md §3/§4): {md_path}"
        )

    return (len(errors) == 0), errors