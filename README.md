# kreyszig-visual-lab

Deterministic, state-machine pipeline that transforms the Kreyszig *Advanced
Engineering Mathematics* PDF into validated, locally generated **theory notes**
(zero code, strict LaTeX) and **Colab-executed interactive notebooks**, with a
Manim/Three.js web port and standalone HTML builds.

> **Local-only LLM policy:** all generation uses the local model
> (`llama-local/Qwen4-35B-A3B`, served at `http://127.0.0.1:9931/v1`).
> No cloud APIs. Deterministic Python handles all parsing, validation, and
> state transitions.

> **Copyright hygiene:** the source PDF and all extracted chapter text
> (`00_raw_pdf/`, `raw_sources/`, `01_chapters/`) are gitignored and must never
> be committed. Derived artifacts are for personal study only.

## Quickstart

```bash
# 1. Environment
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# NOTE: manim needs system ffmpeg + LaTeX; see "Deferred dependencies" below.

# 2. Drop the source PDF in place
cp ~/Downloads/advanced-engineering-mathematics*.pdf 00_raw_pdf/

# 3. Ingest one chapter (Stage 0 — deterministic, no LLM)
.venv/bin/python ingest.py --list
.venv/bin/python ingest.py --chapter ch01 --pages 28-71
# verify the gate:
.venv/bin/python -c "import validators as V; print(V.validate_chapter_md('01_chapters/ch01.md'))"

# 4. Run the full pipeline (Stages 1–3, then compile/publish)
.venv/bin/python orchestrator.py run ch01
```

## Pipeline (state machine)

```
00_raw_pdf ──ingest.py──> 01_chapters/*.md                 [Stage 0, deterministic]
   Stage 1  PLAN          visualizer agent  → 02_draft_workspace/<chXX>/PLAN.md
   Stage 2  BUILD         builder agents    → 02_draft_workspace/<chXX>/*.ipynb
   Stage 3  CRITIQUE      critic agents     → 02_draft_workspace/<chXX>/CRITIQUE.json
   Stage 4  THEORY        synthesizer agent → theory_notes/<chXX>.md (AGENTS.md §3)
   Stage 5  COMPILE       compiler agents   → 04_web_port/<chXX>/ + manim -ql -a render
   Stage 6  PUBLISH       render_html.py & render_video_html.py → 05_standalone_html/ & 06_video_purposed_html/
```

Each stage: agents produce artifacts → Python validators gate them → on
failure the stage retries within its §4.2 budget (per-failure-class counters
in `state.json`) → exhausting a budget yields `FAILED_STAGE_<N>` (exit 1) or
`NEEDS_HUMAN` (critique). State lives in
`02_draft_workspace/<chXX>/state.json`; reruns resume via SHA-256 artifact
hashes and re-run any stage whose artifacts are missing or mismatched.

Run the validator unit tests:

```bash
.venv/bin/python -m pytest tests/ -v
```

## Key rules

- **Theory notes** (`theory_notes/`) contain **zero executable code** — prose,
  LaTeX, and Colab launch badges only (REQUIREMENTS.md §2).
- **All code executes in Colab** — notebooks are validated (nbformat,
  execution-count ordering, no `!pip`, mtime provenance) before publish.
- **Determinism:** the LLM is never trusted with parsing, validation, or state
  transitions; those are pure Python functions with unit tests.
- **Chapter 1 chunking:** chapter text > 25,000 est. tokens is chunked at
  `## N.N` section boundaries with ~12,000-token caps (§3 Stage 1 guardrail).

## Manim, FFmpeg & LaTeX environment

User-space tools are installed without Homebrew/admin via `micromamba` (`kreyszig-manim` env: `manim` 0.22.1, `ffmpeg` 9.1) and `TinyTeX` (`~/Library/TinyTeX`: `latex`, `pdflatex`, `dvisvgm`), symlinked into `.venv/bin/`. Run `.venv/bin/python orchestrator.py compile <chXX>` to render all Manim scenes (`manim -ql -a`) and automatically build `06_video_purposed_html/<chXX>.html`.

## Directory map

| Path | Role | Git |
|---|---|---|
| `00_raw_pdf/` | source PDF | ignored |
| `01_chapters/` | ingested chapter markdown + manifest | ignored |
| `raw_sources/` | legacy OCR dumps (unused) | ignored |
| `02_draft_workspace/` | PLAN.md, notebooks, CRITIQUE.json, state.json | tracked |
| `03_reviewed_notebooks/` | approved notebooks | tracked |
| `04_web_port/` | Three.js + Manim sources | tracked |
| `05_standalone_html/` | standalone theory HTML | tracked |
| `06_video_purposed_html/` | theory + embedded Colab Plotly graphs + Manim `.mp4` hub | tracked |
| `theory_notes/` | zero-code theory markdown (Quarto-free, standalone) | tracked |
| `colab_sandbox/` | notebooks pushed for Colab badges | tracked |
| `orchestrator.py`, `ingest.py`, `validators.py`, `render_html.py` | pipeline code | tracked |
| `tests/` | validator unit tests | tracked |
| `.opencode/skills/` | agent role skills | tracked |
