# IMPLEMENT.md — OpenCode Worker Guide (`kreyszig-visual-lab`)

This repository runs a **deterministic Python state machine** (`orchestrator.py` + `validators.py`) paired with **stateless OpenCode Desktop workers** (`Qwen4-35B-A3B`).

## Core Rules for OpenCode Workers

1. **Strict Serial Execution (No Subagents):** Never spawn subagents (`task` tool is disabled in `opencode.json`). Do all work directly in the selected primary agent (`visualizer`, `builder`, `critic`, `synthesizer`, or `compiler`), one step at a time, so the local `llama.cpp` server (`127.0.0.1:9931`) is never hit by parallel LLM requests.
2. **Python Owns State & Gates:** Never edit `02_draft_workspace/<chXX>/state.json`, `01_chapters/*`, `03_reviewed_notebooks/*`, `05_standalone_html/*`, or `06_video_purposed_html/*`. Only write the exact artifact(s) assigned to your current stage.
3. **Follow the Prompt Packet:** When given a prompt from `02_draft_workspace/<chXX>/prompts/*.prompt.md`, use the **exact absolute paths** and fix every listed error if it is a retry.
4. **Zero Copyright Leakage:** Never copy raw textbook pages from `01_chapters/` verbatim into tracked outputs; synthesize concepts and equations cleanly.

---

## Pipeline Stages & Exact Artifacts

| Stage | Worker Agent | Inputs | Required Output(s) | Automated Gate (Python) |
| :--- | :--- | :--- | :--- | :--- |
| **0** | *(Python)* `ingest.py` | `00_raw_pdf/*.pdf` | `01_chapters/<chXX>.md` | `validate_chapter_md` (no `data:image`, `>= 1 KB`) |
| **1** | `visualizer` | `01_chapters/<chXX>.md` | `02_draft_workspace/<chXX>/PLAN.md` | `validate_plan` (`## Section`, `### Visualization`, `**Equation:**`, `**Sliders:**`) |
| **2** | `builder` | `PLAN.md` | `02_draft_workspace/<chXX>/build_notebook.py` + run it -> `<chXX>_visual.ipynb` | `validate_notebook` + `nbconvert --execute` -> `<chXX>_executed.ipynb` |
| **3** | `critic` | `<chXX>_critique_view.ipynb` + `PLAN.md` | `02_draft_workspace/<chXX>/CRITIQUE.json` | `validate_critique` (`approved`, `score` 1–10, `improvements`) |
| **Approve** | *(Python)* `approve --copy` | `<chXX>_executed.ipynb` | `03_reviewed_notebooks/<chXX>_visual.ipynb` + `colab_sandbox/<chXX>_sandbox.ipynb` | Stage must be `READY_FOR_REVIEW` |
| **4** | `synthesizer` | `01_chapters/<chXX>.md` + `PLAN.md` | `theory_notes/<chXX>.md` | `validate_theory_note` (zero code, LaTeX, Colab badge) |
| **5** | `compiler` | `PLAN.md` | `04_web_port/<chXX>/{index.html, scene.js, manim_scenes.py}` | `validate_web_port` + `manim -ql -a manim_scenes.py` |
| **6** | *(Python)* `render_video_html.py` | `theory_notes/` + reviewed `.ipynb` + Manim `.mp4` | `06_video_purposed_html/<chXX>.html` + `media/<chXX>/*.mp4` | `validate_video_purposed_html` |

*(Optional standalone theory-only HTML is built in `05_standalone_html/` via `render_html.py`.)*

---

## Stage-Specific Hard Constraints (Avoid Common Failures)

* **Stage 1 (`visualizer` → `PLAN.md`):**
  * Use `## Section N.M: ...`, `### Visualization K: ...`, `**Equation:** ...`, and `**Sliders:** ...`.
  * If chunked planning is active (`> 25k` tokens), continue section numbering monotonically from the previous chunk's last heading.
  * If a textbook example is OCR-garbled in `01_chapters/<chXX>.md`, mark that section comment-only rather than inventing formulas.

* **Stage 2 (`builder` → `build_notebook.py` + `<chXX>_visual.ipynb`):**
  * `build_notebook.py` must `import nbformat`, accept `sys.argv[1]` as output path, and be **executed** (`python build_notebook.py <out.ipynb>`) so `<chXX>_visual.ipynb` has `mtime >= build_notebook.py`. Never hand-edit `.ipynb` files.
  * **Pure Native Plotly Sliders Only:** Use `plotly.graph_objects` with client-side `layout.sliders` (`method="restyle"` targeting only active trace indices, static sibling/reference traces added once) and top-level `fig.show()`.
  * **FORBIDDEN in code cells:** `@interact`, `ipywidgets.interact`, `ipywidgets.Output`, `ipympl`, `%matplotlib widget`, `tkinter`, `%pip install`.
  * Pin `pio.renderers.default = 'plotly_mimetype'` when `google.colab` is not importable so headless `nbconvert` stays fast.

* **Stage 3 (`critic` → `CRITIQUE.json`):**
  * Write raw JSON only (no ` ```json ` fences, no extra keys): `{"approved": bool, "score": int, "improvements": [str, ...]}`.
  * If `approved` is `false` or `score < 9`, `improvements` must be non-empty and cite specific visualization/cell fixes.

* **Stage 4 (`synthesizer` → `theory_notes/<chXX>.md`):**
  * **Zero Code:** Never include Python, pseudocode, shell commands, or ` ``` ` fenced blocks.
  * **Rigorous LaTeX:** Use `$...$` and `$$...$$`, defining every variable immediately after each equation.
  * Conclude with `## Colab Integration & Practical Exercises` linking to `https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/<chXX>_sandbox.ipynb` and 2–3 exercises.

* **Stage 5 (`compiler` → `04_web_port/<chXX>/`):**
  * `index.html`: Three.js ES-module import map + interactive HUD sliders.
  * `scene.js`: Self-contained Three.js ES module (`OrbitControls`, lighting, live slider updates).
  * `manim_scenes.py`: **Multiple comprehensive Manim Community `Scene` classes** covering the chapter's major sections (`Axes`, plotted curves, `MathTex`, step-by-step animations). Python runs `manim -ql -a manim_scenes.py` and embeds all final `.mp4`s into `06_video_purposed_html/<chXX>.html`.

---

## Operator Commands (Run by User in `.venv`)

```bash
.venv/bin/python ingest.py 00_raw_pdf/advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf --chapter ch02 --pages 72-130
.venv/bin/python orchestrator.py run ch02 --copy
.venv/bin/python orchestrator.py approve ch02 --copy
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python orchestrator.py compile ch02 --copy
.venv/bin/python orchestrator.py status
```

