# Software Requirements & Implementation Specification v2.1: `kreyszig-visual-lab`

**Target Runtime:** OpenCode Desktop App (`/Applications/OpenCode.app`) + Local `Qwen4-35B-A3B` (35B Total / 3B Active MoE)  
**Architecture:** Deterministic Python State Machine + Stateless, Prompt-Inlined OpenCode Desktop Workers (Zero `opencode` CLI dependency)  
**Workspace Contract:** Hardened pipeline compatible with [AGENTS.md](file:///Users/computiphy/Documents/notes/kreyzig/AGENTS.md) (Decoupled Theory & Practice Pipeline)

---

## 1. Architectural Invariants & Trust Boundaries

1. **Python Owns All Gates:** The LLM never certifies its own output. `orchestrator.py` and `validators.py` own all execution (`nbconvert`, `manim`), schema validation, state transitions, and retry budgets.
2. **No Skill Auto-Discovery:** `orchestrator.py` reads `.opencode/skills/<name>/SKILL.md` from disk and **inlines the full skill text + few-shot example** directly into the prompt. Never rely on a 3B-active model to fetch or interpret external skill files.
3. **Absolute Paths & Concrete Prompts:** All rendered prompts MUST substitute **absolute filesystem paths** and the **concrete chapter ID** (e.g., `/abs/path/01_chapters/ch01.md` rather than `../../01_chapters/chXX.md`). `orchestrator.py` writes each fully rendered, self-contained prompt to `02_draft_workspace/<chXX>/prompts/<chXX>_stage<N>_attempt<M>.prompt.md` (and either pauses in `AWAITING_DESKTOP` for execution in OpenCode Desktop App, or submits the full prompt string via HTTP if `OPENCODE_SERVER_URL` is configured) so a 3B model never has to infer working directory or template variables.
4. **Zero Silent Promotion:** Exhausting a critique budget transitions the chapter to `NEEDS_HUMAN`, never `READY_FOR_REVIEW`. `approve` refuses `NEEDS_HUMAN` chapters unless `--force` is explicitly passed.
5. **Atomic State, Crash-Safe Resume & Hash-Mismatch Semantics:**
   - Every `state.json` and artifact write uses `write(.tmp)` → `os.replace()`.
   - Resume checks SHA-256 `artifact_hashes` in `state.json` against on-disk files before skipping any stage.
   - **Hash-Mismatch Rule:** If an expected stage artifact is missing on disk or its SHA-256 differs from `artifact_hashes` (e.g., a partial crash write or manual edit to `PLAN.md`), the orchestrator MUST treat that stage and all downstream stages as incomplete, **log a clear warning**, and **re-run from that stage**. (Future support for preserving manual edits may be exposed via an explicit `--keep-artifacts` flag, never silently.)
6. **Per-Chapter Concurrency Lockfile:** Before entering `run` or `compile`, `orchestrator.py` acquires `02_draft_workspace/<chXX>/.lock` containing `{ "pid": <int>, "started_at": "<iso8601>", "heartbeat": "<iso8601>" }`. If a live process already holds the lock, abort immediately with exit code `1` and an actionable error so parallel invocations cannot interleave `state.json` writes. Release the lock in a `finally` block (and detect stale locks when the recorded PID is no longer alive).
7. **Sandboxed Execution:** Because `builder` and `compiler` have bash/file-write access in OpenCode Desktop and `orchestrator.py` executes `nbconvert` and `manim`, open only the project repository folder inside OpenCode Desktop (with restricted `opencode.json` permissions) and run Python validation/execution (`nbconvert`, `manim`) inside a dedicated `venv` or Docker container with no access to host credentials or parent directories.
8. **Copyright Hygiene:** Add `00_raw_pdf/`, `raw_sources/`, and `01_chapters/` to `.gitignore` and document in `README.md` that extracted textbook Markdown is strictly for local personal study and never redistributed.

---

## 2. Alignment with `AGENTS.md` (Decoupled Theory & Practice Pipeline)

This specification operationalizes and hardens the decoupled architecture defined in [AGENTS.md](file:///Users/computiphy/Documents/notes/kreyzig/AGENTS.md), **explicitly replacing Quarto (`_quarto.yml`, `quarto preview` / `quarto render`) with standalone HTML generation**:

| Concern | `AGENTS.md` Layer | `kreyszig-visual-lab` Mapping & Reconciliation |
| :--- | :--- | :--- |
| **Source Material** | `/raw_sources` | `00_raw_pdf/` (contains `advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf`) and `01_chapters/` (gitignored raw extraction). |
| **Theory Layer** | `/theory_notes/*.md` (Quarto overridden → Standalone HTML) | Pure Markdown conceptual notes (**zero code blocks**, first-principles synthesis, rigorous LaTeX with every variable defined immediately after each equation, and Colab launch badges), compiled directly into **standalone, self-contained HTML pages** (`05_standalone_html/<chXX>.html` + `index.html`) without Quarto. |
| **Execution Layer** | `/colab_sandbox/*.ipynb` | Verified interactive notebooks promoted from `02_draft_workspace/<chXX>/` → `03_reviewed_notebooks/` and synced/exported into `/colab_sandbox/` (modular tracks per chapter/topic: e.g., `<chXX>_sandbox.ipynb`, `<chXX>_sim.ipynb`, `<chXX>_exercises.ipynb`). |
| **Orchestration** | `build.py` (Ollama) | `ingest.py` + `orchestrator.py` + `validators.py` + `render_html.py` coordinating OpenCode Desktop App workers against the local Ollama/vLLM model (`Qwen4-35B-A3B`) with deterministic Python validation gates. |
| **Local Overhead Boundary** | Zero local execution for learner | **Authoring/CI Verification Sandbox vs. Learner Experience:** Local `nbconvert --execute` and `manim -ql` run strictly inside the isolated authoring/CI sandbox to verify notebooks and animations before promotion; the end-user reading experience is standalone HTML (`file://` viewable in any browser, zero Quarto/Jupyter runtime) + cloud execution via Google Colab badges. |

### Standalone HTML Theory Gate (`theory_notes/<chXX>.md` → `05_standalone_html/<chXX>.html`)
When generating pure theory notes into `theory_notes/` per `AGENTS.md` §3 and compiling them to standalone HTML:
- Enforce **Zero Code**: zero fenced code blocks (` ``` `), zero Python/pseudocode/shell snippets in `theory_notes/<chXX>.md`.
- Enforce **Colab Integration & Practical Exercises**: conclude with 1–3 Colab track descriptions and launch badges linking to `colab_sandbox/` notebooks on GitHub (`https://colab.research.google.com/github/computiphy/<repo_name>/blob/main/colab_sandbox/<notebook>.ipynb`).
- Render **Standalone HTML** (no `_quarto.yml` or Quarto CLI): `render_html.py` converts each validated `theory_notes/<chXX>.md` into a self-contained HTML document under `05_standalone_html/` with embedded CSS, LaTeX math rendering (KaTeX), Colab launch badges, optional links to compiled `04_web_port/<chXX>/index.html` scenes, and a root `05_standalone_html/index.html` chapter index.

---

## 3. Environment, System Dependencies & Preflight

### 3.1 System-Level Dependencies (Required for Stage 5 Manim)

`requirements.txt` cannot install these. Install via OS package manager before running Stage 5:

* **FFmpeg** (`ffmpeg`)
* **LaTeX** (`texlive-full` or `miktex` with `dvisvgm` and `pdflatex`)
* **Pango / Cairo** (`libcairo2-dev`, `libpango1.0-dev` on Linux; bundled on Windows/macOS via Manim wheels)

### 3.2 Python Dependencies (`requirements.txt`)

```text
pymupdf>=1.24.0
pymupdf4llm>=0.0.17
nbformat>=5.10.0
nbconvert>=7.16.0
jupyter>=1.0.0
ipykernel>=6.29.0
numpy>=1.26.0
scipy>=1.13.0
plotly>=5.22.0
ipywidgets>=8.1.0
jsonschema>=4.22.0
manim>=0.18.1
markdown>=3.6
pytest>=8.2.0
```

### 3.3 `opencode.json` Configuration Contract

Provide a project-root `opencode.json` read directly by OpenCode Desktop App when opening the workspace:
- **`provider`:** Point the local OpenAI-compatible provider (`ollama` at `http://127.0.0.1:11434/v1` or `vllm` at `http://127.0.0.1:8000/v1`) to the exact model `id` discovered in Milestone 0 Step 1.
- **`instructions` / `permission`:** Reference `AGENTS.md`, keep `permission.skill` scoped, and define explicit agent roles & tool permissions (`visualizer`, `builder`, `critic`, `compiler` — e.g., `visualizer` and `critic` read/write-only on their target artifacts without shell execution; `builder` and `compiler` scoped to workspace files).

### 3.4 Milestone 0: Preflight Verification (Run Before Scaffolding)

Verify these three contracts against the live local installation before writing `orchestrator.py`:

1. **Model ID:** Query `curl http://127.0.0.1:11434/v1/models` (or `:8000/v1/models` for vLLM) and copy the exact `id` string into `opencode.json`.
2. **OpenCode Desktop App Workspace Check:** Open the repository folder in `/Applications/OpenCode.app`, confirm `opencode.json` loads cleanly and the local `Qwen4-35B-A3B` model responds to a trivial prompt. *(Optional Automated API Mode: if you run or expose OpenCode's background HTTP server, verify `GET /global/health` and `/doc` OpenAPI endpoints and export `OPENCODE_SERVER_URL=http://127.0.0.1:<port>` + `OPENCODE_SERVER_PASSWORD` if required; otherwise leave unset to use **Desktop Handoff Mode**.)*
3. **Manim & LaTeX:** Confirm `manim --version`, `ffmpeg -version`, and `pdflatex --version` all exit `0`.

---

## 4. State Machine, `state.json` Schema & Retry Budgets

### 4.1 `state.json` Schema (`02_draft_workspace/<chXX>/state.json`)

```json
{
  "chapter": "ch01",
  "stage": "PLANNED",
  "retries": {
    "plan": 0,
    "build_schema": 0,
    "exec": 0,
    "critique_schema": 0,
    "critique_cycles": 0,
    "manim": 0
  },
  "flags": {
    "max_critique_cycles_reached": false,
    "chunked_planning_used": false,
    "awaiting_desktop": false
  },
  "pending_prompt": null,
  "artifact_hashes": {
    "PLAN.md": "sha256:...",
    "ch01_visual.ipynb": "sha256:...",
    "ch01_executed.ipynb": "sha256:...",
    "CRITIQUE.json": "sha256:..."
  },
  "updated_at": "2026-12-09T00:35:00Z"
}
```

### 4.2 Per-Failure-Class Retry Budgets

Persisted in `state.json` so crashes/resumes never silently reset counters:

| Failure Class | Budget Key | Max Retries | Scope & Reset Rule |
| :--- | :--- | :--- | :--- |
| `PLAN.md` schema failure | `plan` | `1` | Per chapter |
| `build_notebook.py` / `.ipynb` static validator failure | `build_schema` | `2` | Per Stage 2 pass (resets only when entering a new Stage 3 critique cycle) |
| `nbconvert --execute` runtime traceback | `exec` | `3` | Per Stage 2 pass (resets only when entering a new Stage 3 critique cycle) |
| `CRITIQUE.json` malformed JSON / schema failure | `critique_schema` | `1` | Per Stage 3 pass |
| Pedagogical score < 9 or `approved: false` | `critique_cycles` | `2` | Global per chapter; exhausting sets terminal state `NEEDS_HUMAN` |
| `theory_notes/<chXX>.md` zero-code / math / Colab gate | `theory` | `2` | Per chapter (Stage 4) |
| Stage 5 `validate_web_port()` / `manim -ql` failure | `manim` | `3` | Global per chapter |

**Worked Worst-Case Retry Trace (Required Behavior):**

```text
cycle 0: build_schema 1/2, exec 2/3 → VERIFIED
critique: score 7 → cycle 1: build_schema & exec counters reset → build_schema 0/2, exec 1/3 → VERIFIED
critique: score 8 → cycle 2: build_schema & exec counters reset → exec fails 3/3 → FAILED_STAGE_2 (exit 1)
```

Notice that `build_schema` and `exec` reset *only* when entering a new critique-driven Stage 2 rebuild, while `critique_cycles` increments monotonically across the chapter's lifetime.

### 4.3 State Transitions

`INGESTED` → `PLANNED` → `VERIFIED` → `CRITIQUED` → (`READY_FOR_REVIEW` | `NEEDS_HUMAN`) → `APPROVED` → `COMPILED`

* Any exhausted budget in Stages 1, 2, or 5 transitions to `FAILED_STAGE_<N>` and exits `1`.
* Exhausting `critique_cycles` transitions to `NEEDS_HUMAN`, writes a `NEEDS_HUMAN` marker file in `02_draft_workspace/<chXX>/NEEDS_HUMAN` (never `READY_FOR_REVIEW`), sets `flags.max_critique_cycles_reached = true`, and exits `0` with a clear warning.
* **Desktop Handoff Pause (`AWAITING_DESKTOP`):** When running in Desktop Handoff Mode (no `--mock-agent` and no `OPENCODE_SERVER_URL`), whenever a worker turn is required (new stage or validation/execution retry), `orchestrator.py` writes the rendered prompt packet to `prompts/<chXX>_stage<N>_attempt<M>.prompt.md`, sets `flags.awaiting_desktop = true` and `pending_prompt` in `state.json`, releases `.lock`, prints clear instructions (target agent + prompt path), and exits `2`. Re-running `orchestrator.py run <chXX>` (or `compile <chXX>`) clears the pause, executes Python gates on the newly written artifacts, and either advances or emits the next retry prompt packet.

---

## 5. Deterministic Python Modules

### 5.1 `ingest.py` (Stage 0)

* **CLI:** `python ingest.py <pdf_path> [--prefix "Chapter"]` or fallback `python ingest.py <pdf_path> --chapter ch01 --pages 1-45`.
* **Base64 Prevention:** MUST call `pymupdf4llm.to_markdown(str(out_pdf), write_images=False)`.
* **Heading Normalization:** Because `pymupdf4llm` heading levels vary across chapters (e.g., `#` vs `##` for sections), `ingest.py` MUST inspect detected top-level section headings and normalize section boundaries to `## ` (or record the detected section heading regex in `manifest.json`) so Stage 1 chunked planning splits consistently.
* **Chapter-Size Telemetry:** Compute exact `char_count` (ground truth) and `est_tokens = char_count // 4` for each `chXX.md` and record them in `01_chapters/manifest.json`.
* **Post-Ingestion Gate:** Run `validators.validate_chapter_md(out_md)` immediately; fail if any `data:image` URI is present or file size < 1 KB.

### 5.2 `validators.py` (All Deterministic Gates)

Every validator returns `(passed: bool, errors: list[str])` with exact, actionable error strings.

1. **`validate_chapter_md(md_path: Path)`:**
   * File exists, size > 1 KB.
   * Zero occurrences of `data:image`.

2. **`validate_plan(plan_path: Path)`:**
   * Case-insensitive regex checks emitting exact missing elements:
     * At least one `^##\s+Section` heading.
     * At least one `^###\s+Visualization` subheading.
     * At least one `\*\*Equation:\*\*` line.
     * At least one `\*\*Sliders:\*\*` block.

3. **`validate_notebook(ipynb_path: Path, builder_py: Path, executed: bool = False)`:**
   * **Provenance:** `builder_py` exists, contains `import nbformat` (or `from nbformat`), and `ipynb_path.stat().st_mtime >= builder_py.stat().st_mtime`.
     * *Container Escape Hatch:* Skip only the `mtime` comparison when `KREYSZIG_SKIP_MTIME_CHECK=1` is set in the environment (for Docker volume sync / `git checkout` / copy workflows).
   * **Structure:** Parses via `nbformat.read(..., as_version=4)`; ≥ 2 markdown cells, ≥ 2 code cells.
   * **Colab Safety (Code-Cells-Only):** Scan **only cells where `cell.cell_type == "code"`** for zero occurrences of `%matplotlib widget`, `ipympl`, or `tkinter` (markdown cells discussing why `ipympl` is avoided MUST NOT trigger a false failure). At least one code cell imports `plotly.graph_objects` (using native Plotly `sliders` with `method="restyle"` and top-level `fig.show()`, never `@interact` / `ipywidgets.Output`).
   * **Executed Interactivity Check (`executed=True`):** At least one cell output contains MIME type `application/vnd.jupyter.widget-view+json` or `application/vnd.plotly.v1+json`.

4. **`validate_critique(critique_path: Path)`:**
   * Valid UTF-8 JSON matching strict schema (`approved: bool`, `score: int [1..10]`, `improvements: list[str]`, `additionalProperties: false`).
   * If `approved == False` or `score < 9`, `improvements` MUST be non-empty.

5. **`validate_web_port(web_dir: Path, mock_manim: bool = False)`:**
   * `index.html`, `scene.js`, and `manim_scenes.py` exist under `web_dir` and are non-empty.
   * When `mock_manim=False` (default for production `compile`): orchestrator runs `manim -ql -a manim_scenes.py` deterministically with **`cwd=web_dir`** and **`timeout=600`** (allowing for `texlive` cold-start on first render and rendering every top-level `Scene`).
     * Distinguish subprocess `TimeoutExpired` (retryable; log clear timeout diagnostic) from non-zero exit code (retryable; feed `stderr` back to `compiler`).
     * Must exit `0` and produce ≥ 1 final `.mp4` under `web_dir / "media"` (excluding `partial_movie_files/`).
   * When `mock_manim=True` (`--mock-agent` without `--real-manim`): create a deterministic dummy `.mp4` under `web_dir / "media"` and verify its presence so CI runs without `texlive`.

6. **`validate_standalone_html(html_path: Path, source_md: Path)`:**
   * `source_md` passes the `AGENTS.md` zero-code check (zero fenced code blocks ` ``` `).
   * `html_path` exists, is valid UTF-8 HTML (`<!DOCTYPE html>` and `</html>` present), is non-empty, contains KaTeX math delimiters/assets and rendered Colab badge links, and has no broken local relative stylesheet/script dependencies (CSS is inlined for standalone `file://` viewing).

7. **`validate_video_purposed_html(html_path: Path, source_md: Path, expected_graphs: int = 1, expected_videos: int = 1)`:**
   * `source_md` passes the `AGENTS.md` zero-code check.
   * `html_path` under `06_video_purposed_html/` is valid UTF-8 HTML with KaTeX math, Google Colab launch links (`colab.research.google.com`), `>= expected_graphs` embedded `Plotly.newPlot(...)` graphs from the verified Colab notebook, and `>= expected_videos` `<source src="...mp4">` elements pointing to existing non-empty `.mp4` videos under `06_video_purposed_html/media/<chXX>/`.

### 5.3 `render_html.py` & `render_video_html.py` (Standalone & Video-Purposed HTML Renderers)

* **`render_html.py` (`05_standalone_html/`):**
  * **CLI:** `python render_html.py [<chXX>] [--all]`
  * **Input / Output:** Reads `theory_notes/<chXX>.md` and writes `05_standalone_html/<chXX>.html` (plus `05_standalone_html/index.html`) using atomic `write(.tmp)` → `os.replace()`, with inlined CSS, KaTeX math protection, Colab badges, and optional `04_web_port/<chXX>/index.html` link.
  * **Post-Render Gate:** Runs `validators.validate_standalone_html(html_path, source_md)`.
* **`render_video_html.py` (`06_video_purposed_html/`):**
  * **CLI:** `python render_video_html.py [<chXX>] [--all]`
  * **Input / Output:** Combines `theory_notes/<chXX>.md` (zero-code theory + Colab links/exercises), interactive Plotly.js graphs extracted from `03_reviewed_notebooks/<chXX>_visual.ipynb` (or `02_draft_workspace/<chXX>/<chXX>_executed.ipynb`), and rendered Manim `.mp4` videos copied from `04_web_port/<chXX>/media/` into `06_video_purposed_html/media/<chXX>/`, writing `06_video_purposed_html/<chXX>.html` and `06_video_purposed_html/index.html` atomically.
  * **Post-Render Gate:** Runs `validators.validate_video_purposed_html(...)`.

### 5.4 `orchestrator.py` (State Machine & CLI)

* **CLI Subcommands:**
  * `run <chXX> [--mock-agent] [--copy]` — Acquires `.lock`, executes Stages 1–3 with crash-safe hash resume (re-run + warning on hash mismatch).
    * **Desktop Handoff Mode (default):** Renders prompt packets into `02_draft_workspace/<chXX>/prompts/` (optionally copying to macOS clipboard via `pbcopy` when `--copy` is passed), pauses with exit code `2` (`AWAITING_DESKTOP`) for the user to run the turn in OpenCode Desktop App, and validates/advances on the next `run <chXX>` invocation.
    * **Desktop Server API Mode (optional, `OPENCODE_SERVER_URL` set):** Dispatches prompt packets directly to OpenCode Desktop's local HTTP server (`urllib.request`) across Stages 1–3 in a single unattended run.
    * **CI Mock Mode (`--mock-agent`):** Swaps the OpenCode Desktop worker for deterministic fixture writers so the entire state machine can be CI-tested without an LLM or GUI.
  * `approve <chXX> [--force]` — Promotes `chXX_executed.ipynb` to `03_reviewed_notebooks/chXX_visual.ipynb` (and optionally exports Colab-ready notebooks to `colab_sandbox/` per `AGENTS.md`). Refuses `NEEDS_HUMAN` unless `--force` is passed.
  * `synthesize <chXX> [--mock-agent] [--copy]` — Acquires `.lock`, runs Stage 4 (`synthesizer` worker with `theory-synthesizer/SKILL.md` implementing `AGENTS.md` §3) to produce and validate `theory_notes/<chXX>.md` under `retries.theory <= 2`.
  * `compile <chXX> [--mock-agent] [--real-manim] [--copy]` — Acquires `.lock`; in non-mock mode ensures Stage 4 `theory_notes/<chXX>.md` is synthesized & valid first, then runs Stage 5 under orchestrator-owned retry loop (`retries.manim <= 3`), running `manim -ql -a` whenever `mode != "mock"` (or `--real-manim` / `KREYSZIG_REAL_MANIM=1`). In non-mock mode, automatically invokes `render_video_html.py <chXX>` to update `06_video_purposed_html/<chXX>.html`.
  * `render-html [<chXX> | --all]` — Invokes `render_html.py` + `validate_standalone_html()` to build standalone HTML theory pages under `05_standalone_html/` without Quarto.
  * `render-video-html [<chXX> | --all]` — Invokes `render_video_html.py` + `validate_video_purposed_html()` to build `06_video_purposed_html/<chXX>.html` (theory + embedded Colab Plotly graphs + Colab launch links + embedded Manim `.mp4` videos).
  * `status` — Prints table: `Chapter | Stage | Retries (P/BS/Ex/CS/CC/T/M) | Flags | Pending Prompt`. Renders `NEEDS_HUMAN` in a visually distinct highlighted state (e.g., `[! NEEDS_HUMAN !]` / ANSI highlight) and clearly shows `AWAITING_DESKTOP` prompt paths when paused.
  * `reset <chXX> --from-stage 1|2|3|4|5` — Clears downstream artifacts, hashes, `pending_prompt`, and stage counters (`--from-stage 4` clears `theory_notes/<chXX>.md`, rendered HTML, and Stage 5 outputs).
    * **Stage 5 Reset Scope:** `reset <chXX> --from-stage 5` MUST delete `04_web_port/<chXX>/` (except any `logs/` subdirectory) in addition to resetting `retries.manim` and Stage 5 state.
    * **Log Preservation:** **All resets preserve `02_draft_workspace/<chXX>/logs/` unconditionally.**

* **Worker Dispatch, Local Subprocesses & Logging:**
  * **Desktop Handoff Mode:** Archives every rendered prompt packet to `02_draft_workspace/<chXX>/prompts/<chXX>_stage<N>_attempt<M>.prompt.md` and records validation/execution transcripts to `02_draft_workspace/<chXX>/logs/<chXX>_stage<N>_attempt<M>.log`.
  * **Desktop Server API Mode (`OPENCODE_SERVER_URL`):** HTTP requests enforce stage timeouts (`T=300s` for `visualizer`/`critic`, `T=900s` for `builder`/`compiler`) and tee request/response payloads to `02_draft_workspace/<chXX>/logs/<chXX>_stage<N>_attempt<M>.log`.
  * **Local Verification Subprocesses:** Python executes `jupyter nbconvert --execute` (Stage 2) and `manim -ql` (Stage 5, `cwd=web_dir`, `timeout=600s`) via `subprocess.run(..., capture_output=True, text=True)` and tees `stdout`/`stderr` to `logs/`.

* **Chapter-Size Guardrail (Stage 1):**
  * If `manifest.json` reports `est_tokens > 25000`, split `chXX.md` on the normalized `## ` section boundaries (or detected top-level heading regex from `manifest.json`).
  * **Per-Chunk Bound:** If any single chunk exceeds `~12,000` `est_tokens` (`48,000` chars), sub-split that chunk on the next heading level (`### `). Log a warning whenever any chunk lands within 10% of a budget boundary (`12,000` or `25,000` `est_tokens`).
  * **Monotonic Numbering Context:** Each `visualizer` chunk prompt MUST include the **previous chunk's last section heading** as explicit context so section numbering stays monotonic with zero duplicates or omissions across concatenated outputs.
  * Concatenate chunk outputs into `PLAN.md` and set `flags.chunked_planning_used = true`.

* **Aggressive Output Stripping (Stage 3):**
  * When generating `chXX_critique_view.ipynb`, strip all `image/*`, `application/vnd.plotly.v1+json`, and `text/html` MIME payloads, and truncate `text/plain` and `stream` outputs to `200` characters.

---

## 6. Prompt-Inlined Skills & Few-Shot Templates

Each `.opencode/skills/<name>/SKILL.md` is read by `orchestrator.py` and inlined directly into the rendered prompt (alongside absolute input/output paths and `<chXX>`). Keep each skill concise and include one worked example:

* **`kreyszig-visualizer/SKILL.md`:** Complete worked `## Section 1.1: Basic Concepts. Modeling` example showing exact `### Theorems & Key Concepts`, `### Visualization`, `**Type:**`, `**Equation:**`, `**Sliders:**`, and `**Aha! Edge Case:**` formatting.
* **`colab-builder/SKILL.md`:** Worked `build_notebook.py` snippet demonstrating `nbformat.v4.new_notebook()`, `plotly.graph_objects` with native client-side `sliders` (`method="restyle"` targeting only active trace indices), and `nbformat.write()`.
* **`pedagogical-critic/SKILL.md`:** Worked `CRITIQUE.json` examples (both failing and passing) and explicit prohibition against Markdown code fences around the JSON file content.
* **`web-port-compiler/SKILL.md`:** Minimal Three.js ES-module import map snippet and minimal Manim Community `Scene` class template. Document that the orchestrator runs `manim -ql` (`cwd=web_dir`, `timeout=600s`) and feeds back any `stderr`, so the agent only writes clean source files.

---

## 7. Test Suite (`tests/test_validators.py` & `tests/test_orchestrator_e2e.py`)

Before running on Chapter 1 with live LLMs, implement `pytest` unit and end-to-end tests using static fixtures and `mock_fixtures/`:

### 7.1 Unit Tests (`tests/test_validators.py`)
* Good vs. bad `chXX.md` (with `data:image` URI, or < 1 KB).
* Good vs. bad `PLAN.md` (missing `**Sliders:**`, missing `**Equation:**`, missing headings).
* Good vs. bad `.ipynb`:
  * Missing widget/Plotly output when `executed=True`.
  * Forbidden `ipympl` in a **code cell** (fails) vs. `ipympl` mentioned in a **markdown cell** (passes).
  * Stale `build_notebook.py` `mtime` (fails by default; passes when `KREYSZIG_SKIP_MTIME_CHECK=1`).
* Good vs. bad `CRITIQUE.json` (extra keys, `approved: false` with empty `improvements`).
* Good vs. bad `04_web_port/<chXX>/` (missing files, missing `.mp4` under `web_dir/media/`).
* Good vs. bad `theory_notes/<chXX>.md` & `05_standalone_html/<chXX>.html` (fenced code block in theory note fails; missing `<!DOCTYPE html>` or missing Colab badge link fails; math expressions preserved verbatim without Markdown mangling).

### 7.2 Mock Fixtures & End-to-End Tests (`tests/test_orchestrator_e2e.py`)
* Ship **two** critic fixtures under `mock_fixtures/`:
  * `mock_fixtures/critic_pass.json` (`approved: true`, `score: 9`, `improvements: []`).
  * `mock_fixtures/critic_fail.json` (`approved: false`, `score: 7`, non-empty `improvements`).
* Select mock critic behavior via env var (e.g., `KREYSZIG_MOCK_CRITIC=pass|fail` or fixture directory override).
* Verify end-to-end `orchestrator.py run ch01 --mock-agent`:
  1. Happy path transitions cleanly to `READY_FOR_REVIEW` and `approve ch01` promotes to `03_reviewed_notebooks/ch01_visual.ipynb`.
  2. Failure path (`critic_fail.json`) exhausts `critique_cycles == 2`, transitions to `NEEDS_HUMAN`, exits `0`, and blocks `approve ch01` unless `--force` is passed.
  3. Hash-mismatch resume logs a warning and re-runs the modified stage.
  4. Concurrent `run ch01` is rejected by `.lock`.
  5. `compile ch01 --mock-agent` validates `04_web_port/ch01/` with dummy `.mp4`, and `reset ch01 --from-stage 5` deletes `04_web_port/ch01/` while preserving `02_draft_workspace/ch01/logs/`.
  6. Desktop Handoff Mode (`run ch01` without `--mock-agent` or `OPENCODE_SERVER_URL`) writes `prompts/ch01_stage1_attempt0.prompt.md`, sets `flags.awaiting_desktop = true`, exits `2`, and resumes cleanly to `PLANNED` once `PLAN.md` is placed on disk.

---

## 8. Implementation Order

1. **Milestone 0 Preflight:** Verify local model ID, OpenCode Desktop App workspace loading with `opencode.json` (plus optional `OPENCODE_SERVER_URL` if using API mode), `manim`, `ffmpeg`, and `pdflatex`.
2. **Scaffold + `validators.py` + `tests/test_validators.py`:** Pure Python, 100% CI-testable first.
3. **`ingest.py` + Chapter 1 Ingestion:** Ingest Chapter 1 from [advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf](file:///Users/computiphy/Documents/notes/kreyzig/advanced-engineering-mathematics_by-erwin-kreyszig-__10th_edition-1.pdf) and verify `manifest.json` telemetry and `validate_chapter_md`.
4. **`orchestrator.py` + `mock_fixtures/` + E2E Tests:** Validate full state machine, lockfile, hash resume, `NEEDS_HUMAN`, `AWAITING_DESKTOP` prompt-packet handoff, and `reset --from-stage 5` under `--mock-agent` (plus mocked handoff test).
5. **Live OpenCode Desktop Runs on `ch01` + `AGENTS.md` Standalone HTML & Colab Bridge:** Execute Stage 1–5 worker turns on `ch01` inside OpenCode Desktop App (verified by `orchestrator.py` at every gate), promote verified notebooks to `03_reviewed_notebooks/` and `/colab_sandbox/`, and compile `theory_notes/ch01.md` to standalone HTML in `05_standalone_html/ch01.html` via `render_html.py`.

