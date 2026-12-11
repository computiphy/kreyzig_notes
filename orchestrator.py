"""State machine & CLI for the kreyszig-visual-lab pipeline.

Owns every gate (REQUIREMENTS.md §1): deterministic validators in
``validators.py`` certify all artifacts; LLM workers only *produce*
artifacts. Three dispatch modes:

* **Desktop Handoff (default):** render a fully-expanded prompt packet to
  ``02_draft_workspace/<chXX>/prompts/``, pause with exit code 2
  (``AWAITING_DESKTOP``); the user runs the turn in OpenCode Desktop App,
  then re-invokes ``run``/``compile`` to execute the Python gates.
* **Server API:** if ``OPENCODE_SERVER_URL`` is set, POST each prompt to the
  OpenCode server in a single unattended run.
* **CI Mock (``--mock-agent``):** deterministic fixture writers in
  ``mock_fixtures/`` replace the worker so the whole state machine is
  testable without an LLM or GUI.

CLI: run | approve | synthesize | compile | render-html | render-video-html | status | reset
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import nbformat
from nbformat.notebooknode import NotebookNode

import pipeline_state as ps
from pipeline_state import ChapterLock, PipelineState, chapter_dir
from validators import (
    validate_critique,
    validate_notebook,
    validate_plan,
    validate_theory_note,
    validate_web_port,
)

REPO = Path(__file__).resolve().parent
ROOT = ps.ROOT                      # honors KREYSZIG_HOME for hermetic tests
FIXTURES = REPO / "mock_fixtures"
SKILLS_DIR = REPO / ".opencode" / "skills"
REVIEWED_DIR = ROOT / "03_reviewed_notebooks"
WEB_PORT_ROOT = ROOT / "04_web_port"
COLAB_DIR = ROOT / "colab_sandbox"
THEORY_DIR = ROOT / "theory_notes"

# stage number -> (worker agent, skill, server timeout seconds)
STAGE_WORKERS = {
    1: ("visualizer", "kreyszig-visualizer", 300),
    2: ("builder", "colab-builder", 900),
    3: ("critic", "pedagogical-critic", 300),
    4: ("synthesizer", "theory-synthesizer", 300),
    5: ("compiler", "web-port-compiler", 900),
}
STAGE_RETRY_KEY = {
    1: "plan", 2: "build_schema", 3: "critique_schema", 4: "theory", 5: "manim",
}

# Exit codes (§4.3)
EXIT_OK = 0
EXIT_FAIL = 1
EXIT_AWAITING = 2


class PipelinePause(Exception):
    """Raised when a Desktop Handoff prompt was emitted (exit 2)."""


class HardFail(Exception):
    """Raised on an exhausted budget / unrecoverable stage failure (exit 1)."""


# ---------------------------------------------------------------------------
# Logging & small helpers
# ---------------------------------------------------------------------------

def warn(msg: str) -> None:
    print(f"[orchestrator] WARNING: {msg}", file=sys.stderr)


def info(msg: str) -> None:
    print(f"[orchestrator] {msg}")


def log_path(chapter: str, stage: int, attempt: int) -> Path:
    return chapter_dir(chapter) / "logs" / f"{chapter}_stage{stage}_attempt{attempt}.log"


def write_log(chapter: str, stage: int, attempt: int, text: str) -> Path:
    p = log_path(chapter, stage, attempt)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(f"\n===== {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} =====\n")
        f.write(text.rstrip() + "\n")
    return p


def read_manifest() -> dict:
    path = ROOT / "01_chapters" / "manifest.json"
    if path.exists():
        return json.loads(path.read_text())
    return {}


def chapter_md_path(chapter: str) -> Path:
    return ROOT / "01_chapters" / f"{chapter}.md"


def load_skill(skill_name: str) -> str:
    """§1.2: read SKILL.md from disk for prompt inlining (never auto-discovery)."""
    path = SKILLS_DIR / skill_name / "SKILL.md"
    if not path.exists():
        raise HardFail(f"Skill file missing: {path} (create it per REQUIREMENTS.md §6)")
    return path.read_text(encoding="utf-8")


def render_prompt(chapter: str, stage: int, feedback: str = "", chunk_note: str = "") -> str:
    """Fully-rendered, self-contained prompt packet (§1.3: absolute paths)."""
    agent, skill, _ = STAGE_WORKERS[stage]
    chdir = chapter_dir(chapter)
    prompts = {
        1: (
            f"Act as the '{agent}' worker. Read the ingested chapter "
            f"{chapter_md_path(chapter)} and write the visualization plan to "
            f"{chdir / 'PLAN.md'}.\n"
            f"{chunk_note}"
            "The plan MUST pass the deterministic gate: at least one "
            "'## Section' heading, one '### Visualization' subheading per "
            "section, and '**Equation:**' + '**Sliders:**' lines."
        ),
        2: (
            f"Act as the '{agent}' worker. Read {chdir / 'PLAN.md'} and write "
            f"a deterministic builder script to {chdir / 'build_notebook.py'}, "
            f"then run it so that {chdir / f'{chapter}_visual.ipynb'} exists.\n"
            "The notebook must contain >= 2 markdown and >= 2 code cells, use "
            "plotly.graph_objects with native Plotly sliders (method='restyle') "
            "and top-level fig.show() in code cells, and never use "
            "ipywidgets.interact/@interact/ipympl/%matplotlib widget/tkinter."
        ),
        3: (
            f"Act as the '{agent}' worker. Read the critique view "
            f"{chdir / f'{chapter}_critique_view.ipynb'} and {chdir / 'PLAN.md'}, "
            f"then write {chdir / 'CRITIQUE.json'} with EXACTLY the keys "
            "'approved' (bool), 'score' (int 1-10), 'improvements' "
            "(list[str]). No markdown code fences around the JSON. If "
            "approved is false or score < 9, improvements must be non-empty."
        ),
        4: (
            f"Act as the '{agent}' worker (AGENTS.md §3 master technical synthesizer). "
            f"Read {ROOT / '01_chapters' / f'{chapter}.md'} and {chdir / 'PLAN.md'}, "
            f"then write a pure-theory Markdown synthesis document to "
            f"{THEORY_DIR / f'{chapter}.md'}.\n"
            "STRICT RULES: (1) Zero Code — no Python, pseudocode, shell commands, "
            "or ``` fenced code blocks anywhere; (2) First-Principles Synthesis; "
            "(3) Rigorous LaTeX ($...$ / $$...$$) defining every variable "
            "immediately after each equation; (4) Conclude with "
            "'## Colab Integration & Practical Exercises' linking to "
            f"https://colab.research.google.com/github/computiphy/kreyszig-visual-lab/blob/main/colab_sandbox/{chapter}_sandbox.ipynb "
            "with 2-3 specific exercises tied to the chapter's interactive panels."
        ),
        5: (
            f"Act as the '{agent}' worker. Read {chdir / 'PLAN.md'} and write "
            f"the web port under {WEB_PORT_ROOT / chapter}: index.html, "
            "scene.js (Three.js ES module), and manim_scenes.py containing "
            "detailed, comprehensive Manim Community Scene classes covering each "
            "major section of the chapter. The orchestrator runs `manim -ql -a` "
            "with cwd=that directory, feeds stderr back, and embeds the "
            "rendered .mp4 videos + Colab Plotly graphs into 06_video_purposed_html/."
        ),
    }
    feedback_block = (
        f"\n## Previous attempt feedback (fix these exact issues)\n{feedback}\n"
        if feedback else ""
    )
    return (
        f"# Prompt packet: {chapter} — Stage {stage} ({agent})\n\n"
        "IMPORTANT: Execute this task directly and serially yourself. "
        "Do NOT spawn subagents or launch parallel tasks.\n\n"
        f"{prompts[stage]}\n{feedback_block}\n"
        f"## Inlined skill: {skill}\n\n{load_skill(skill)}\n"
    )


def emit_handoff_prompt(state: PipelineState, chapter: str, stage: int,
                        feedback: str = "", chunk_note: str = "",
                        retry_key: str | None = None,
                        chunk_index: int | None = None,
                        is_retry: bool = False) -> None:
    """Write prompt packet, record pending state, raise PipelinePause (exit 2).

    Retry-budget semantics (§4.2): the budget counts *failure-class retries*,
    not dispatches. The initial dispatch of a stage turn (``is_retry=False``)
    consumes no budget and is written as ``attempt<N>`` where N is the current
    counter (normally 0); a retry dispatch (``is_retry=True``) checks the
    budget, bumps the counter, and is written as ``attempt<counter>`` (so the
    first retry is ``attempt1``). Chunk prompts (``chunk_index is not None``)
    bypass the retry budget and counter entirely: a large chapter legitimately
    needs one prompt per chunk, and the ``plan`` budget only tracks *retries*
    of the planning turn, not its size. The chunk index disambiguates the
    filename instead.
    """
    key = retry_key or STAGE_RETRY_KEY[stage]
    if chunk_index is None and is_retry:
        if not state.budget_left(key):
            raise HardFail(
                f"Retry budget exhausted for stage {stage} ({key} "
                f"{state.retry(key)}/{ps.RETRY_BUDGETS[key]}): {chapter} -> "
                f"FAILED_STAGE_{stage}"
            )
        attempt = state.bump_retry(key)
    else:
        attempt = state.retry(key)  # initial dispatch: no budget consumed
    packet = render_prompt(chapter, stage, feedback=feedback, chunk_note=chunk_note)
    pdir = chapter_dir(chapter) / "prompts"
    pdir.mkdir(parents=True, exist_ok=True)
    suffix = f"_chunk{chunk_index}" if chunk_index is not None else ""
    ppath = pdir / f"{chapter}_stage{stage}_attempt{attempt}{suffix}.prompt.md"
    tmp = ppath.with_suffix(".tmp")
    tmp.write_text(packet, encoding="utf-8")
    os.replace(tmp, ppath)
    state.data["pending_prompt"] = str(ppath)
    state.set_flag("awaiting_desktop", True)
    state.save()
    agent = STAGE_WORKERS[stage][0]
    info(
        f"AWAITING_DESKTOP: run this prompt with the '{agent}' agent in "
        f"OpenCode Desktop App, then re-run: python orchestrator.py "
        f"{'compile' if stage == 5 else 'run'} {chapter}"
    )
    info(f"Prompt packet: {ppath}")
    raise PipelinePause(str(ppath))


def dispatch_server(state: PipelineState, chapter: str, stage: int,
                    feedback: str = "", chunk_note: str = "",
                    chunk_index: int | None = None,
                    retry_key: str | None = None,
                    is_retry: bool = False) -> None:
    """POST the rendered prompt to OPENCODE_SERVER_URL (§5.4 API mode)."""
    url = os.environ["OPENCODE_SERVER_URL"].rstrip("/")
    agent, _, timeout = STAGE_WORKERS[stage]
    packet = render_prompt(chapter, stage, feedback=feedback, chunk_note=chunk_note)
    key = retry_key or STAGE_RETRY_KEY[stage]
    if chunk_index is None and is_retry:
        if not state.budget_left(key):
            raise HardFail(
                f"Retry budget exhausted for stage {stage} ({key} "
                f"{state.retry(key)}/{ps.RETRY_BUDGETS[key]}): {chapter} -> "
                f"FAILED_STAGE_{stage}"
            )
        attempt = state.bump_retry(key)
    else:
        attempt = state.retry(key)  # initial dispatch: no budget consumed
    suffix = f"_chunk{chunk_index}" if chunk_index is not None else ""
    write_log(chapter, stage, attempt,
              f"--> {agent} request{suffix}\n{packet}")
    req = urllib.request.Request(
        f"{url}/agent/run",
        data=json.dumps({"agent": agent, "prompt": packet}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:  # network/HTTP failure = retryable worker turn
        write_log(chapter, stage, attempt, f"!! server error: {exc}")
        raise HardFail(f"OpenCode server dispatch failed: {exc}")
    write_log(chapter, stage, attempt, f"<-- {agent} response\n{body}")
    state.save()


# ---------------------------------------------------------------------------
# Stage 1: PLAN.md (visualizer)
# ---------------------------------------------------------------------------

def chunk_chapter(chapter: str) -> list[tuple[str, str]]:
    """§5.4 chapter-size guardrail: split on `## ` when est_tokens > 25000.

    Returns [(context_heading, chunk_text), ...]. Sub-splits chunks over
    ~12,000 est_tokens (48,000 chars) on `### ` boundaries.
    """
    text = chapter_md_path(chapter).read_text(encoding="utf-8")
    manifest = read_manifest().get("chapters", {}).get(chapter, {})
    est = int(manifest.get("est_tokens", len(text) // 4))
    if est <= 25000:
        return [("", text)]

    import re
    parts = re.split(r"(?m)^(?=## )", text)
    chunks: list[tuple[str, str]] = []
    last_heading = ""
    for part in parts:
        if not part.strip():
            continue
        if len(part) > 48000:  # sub-split on ### boundaries
            subparts = re.split(r"(?m)^(?=### )", part)
            buf = ""
            for sp in subparts:
                if len(buf) + len(sp) > 48000 and buf:
                    chunks.append((last_heading, buf))
                    buf = ""
                buf += sp
            if buf:
                chunks.append((last_heading, buf))
        else:
            chunks.append((last_heading, part))
        m = re.search(r"(?m)^## .*$", part)
        if m:
            last_heading = m.group(0)
        # budget-boundary warning (§5.4: within 10% of 12k or 25k est_tokens)
        for budget in (12000, 25000):
            if abs(len(part) // 4 - budget) <= budget * 0.1:
                warn(f"chunk of {chapter} is within 10% of the {budget} "
                     f"est_tokens budget boundary ({len(part) // 4})")
    info(f"Chunked planning: {chapter} est_tokens={est} split into "
         f"{len(chunks)} chunks")
    return chunks


def mock_write_plan(chapter: str) -> None:
    dst = chapter_dir(chapter) / "PLAN.md"
    shutil.copyfile(FIXTURES / "PLAN.md", dst)


def stage1_turn(state: PipelineState, chapter: str, mode: str) -> None:
    """Execute (or schedule) Stage 1; on success advance to PLANNED."""
    chdir = chapter_dir(chapter)
    plan = chdir / "PLAN.md"

    if mode == "mock":
        mock_write_plan(chapter)
    elif plan.exists():
        pass  # handoff/server: worker wrote it; fall through to the gate
    else:
        chunks = chunk_chapter(chapter)
        if len(chunks) > 1:
            state.set_flag("chunked_planning_used", True)
            # One prompt per chunk, emitted in order; each carries the
            # previous chunk's last heading so numbering stays monotonic
            # (§5.4). Chunk prompts bypass the `plan` retry budget (a large
            # chapter legitimately needs many prompts) and are disambiguated
            # by a `_chunk<i>` filename suffix. On resume we skip chunks
            # whose PLAN_chunk<i>.md already exists and dispatch the first
            # missing one.
            while True:
                missing = [i for i in range(len(chunks))
                           if not (chdir / f"PLAN_chunk{i}.md").exists()]
                if not missing:
                    break
                i = missing[0]
                prev_heading = chunks[i][0]
                note = (
                    f"\nThis is chunk {i + 1}/{len(chunks)}. Previous chunk's "
                    f"last section heading: {prev_heading or '(none — first '
                    f'chunk)'}. Continue section numbering monotonically and "
                    f"write ONLY this chunk's sections to "
                    f"{chdir / f'PLAN_chunk{i}.md'}."
                )
                dispatch(mode, state, chapter, 1, chunk_note=note,
                         chunk_index=i)
                if not (chdir / f"PLAN_chunk{i}.md").exists():
                    # server mode returned without the worker delivering:
                    # pause and let the next `run` retry this chunk.
                    raise PipelinePause("awaiting remaining plan chunks")
            # All chunks present -> merge in numeric order (PLAN_chunk10
            # must follow PLAN_chunk9, not PLAN_chunk1).
            chunk_files = sorted(
                chdir.glob("PLAN_chunk*.md"),
                key=lambda p: int(p.name[len("PLAN_chunk"):-len(".md")]),
            )
            merged = "\n\n".join(f.read_text(encoding="utf-8") for f in chunk_files)
            tmp = plan.with_suffix(".tmp")
            tmp.write_text(merged, encoding="utf-8")
            os.replace(tmp, plan)
        else:
            dispatch(mode, state, chapter, 1)

    passed, errors = validate_plan(plan)
    write_log(chapter, 1, max(0, state.retry("plan") - 1),
              "PLAN.md gate: " + ("PASS" if passed else "FAIL\n" + "\n".join(errors)))
    if passed:
        state.note_artifact("PLAN.md", plan)
        state.set_flag("awaiting_desktop", False)
        state.data["pending_prompt"] = None
        state.stage = "PLANNED"
        state.save()
        info(f"{chapter}: Stage 1 PASS -> PLANNED")
        return
    # Gate failed: retry prompt (handoff/server) or hard fail (mock).
    if mode == "mock":
        raise HardFail(f"Stage 1 PLAN.md gate failed for {chapter}:\n" + "\n".join(errors))
    dispatch(mode, state, chapter, 1, feedback="\n".join(errors), is_retry=True)


# ---------------------------------------------------------------------------
# Stage 2: build + execute notebook (builder)
# ---------------------------------------------------------------------------

def _run_builder_script(chapter: str, builder: Path, out_nb: Path) -> str:
    try:
        proc = subprocess.run(
            [sys.executable, str(builder), str(out_nb)],
            capture_output=True, text=True, timeout=300,
        )
    except subprocess.TimeoutExpired:
        return "builder script timed out after 300s (killed)"
    return proc.stdout + proc.stderr


_NBCONVERT_ZMQ_SHIM = """\
import sys, time
from queue import Empty
from jupyter_client.channels import AsyncZMQSocketChannel
from nbconvert.nbconvertapp import main

_orig_get_msg = AsyncZMQSocketChannel.get_msg

async def _sliced_get_msg(self, timeout=None):
    deadline = None if timeout is None else time.monotonic() + timeout
    while True:
        slice_t = 0.5 if deadline is None else min(0.5, max(0.0, deadline - time.monotonic()))
        try:
            return await _orig_get_msg(self, timeout=slice_t)
        except Empty:
            if deadline is not None and time.monotonic() >= deadline:
                raise

AsyncZMQSocketChannel.get_msg = _sliced_get_msg
main(sys.argv[1:])
"""


def _execute_nbconvert(chapter: str, src: Path, dst: Path) -> str:
    # TimeoutExpired is a retryable execution failure, not a crash: return a
    # message so the caller routes through _exec_retry (exec budget). The
    # per-cell timeout (300s) is the real guard; the outer 900s backstop only
    # fires if the kernel process wedges outside cell execution (zmq stall).
    # Slice-poll AsyncZMQSocketChannel.get_msg in <=0.5s chunks so a missed
    # edge-triggered ZMQ_FD wakeup on macOS kqueue never stalls for 300s/cell.
    try:
        proc = subprocess.run(
            [sys.executable, "-c", _NBCONVERT_ZMQ_SHIM,
             "--to", "notebook", "--execute", "--output", str(dst),
             "--ExecutePreprocessor.timeout=300", str(src)],
            capture_output=True, text=True, timeout=900,
            cwd=chapter_dir(chapter),
        )
    except subprocess.TimeoutExpired:
        return ("nbconvert execution timed out after 900s (killed); the kernel "
                "process likely wedged — re-run to retry")
    return proc.stdout + proc.stderr


def stage2_turn(state: PipelineState, chapter: str, mode: str) -> None:
    """Execute (or schedule) Stage 2; on success advance to VERIFIED."""
    chdir = chapter_dir(chapter)
    builder = chdir / "build_notebook.py"
    visual = chdir / f"{chapter}_visual.ipynb"
    executed = chdir / f"{chapter}_executed.ipynb"

    if mode == "mock":
        shutil.copyfile(FIXTURES / "mock_build_notebook.py", builder)
        out = _run_builder_script(chapter, builder, visual)
        write_log(chapter, 2, state.retry("build_schema"), f"mock builder:\n{out}")
        subprocess.run(
            [sys.executable, str(FIXTURES / "mock_execute_notebook.py"),
             str(visual), str(executed)],
            check=True, capture_output=True, text=True, timeout=120,
        )
    elif not visual.exists():
        # handoff/server: builder agent writes build_notebook.py + runs it.
        # If a critique cycle forced this rebuild, the critic's improvements
        # are persisted feedback the builder MUST apply.
        dispatch(mode, state, chapter, 2,
                 feedback=state.data.get("critique_feedback") or "")
    else:
        # Worker already produced the notebook; ensure provenance builder exists.
        if not builder.exists() and mode != "mock":
            dispatch(mode, state, chapter, 2,
                     feedback=state.data.get("critique_feedback") or "")

    attempt = state.retry("build_schema")
    passed, errors = validate_notebook(visual, builder, executed=False)
    write_log(chapter, 2, attempt,
              "notebook static gate: " + ("PASS" if passed else "FAIL\n" + "\n".join(errors)))
    if not passed:
        if mode == "mock":
            raise HardFail(f"Stage 2 static gate failed for {chapter}:\n" + "\n".join(errors))
        # build_schema budget (2)
        if not state.budget_left("build_schema"):
            state.stage = f"FAILED_STAGE_2"
            state.save()
            raise HardFail(f"build_schema budget exhausted ({chapter}): " + "; ".join(errors))
        state.save()
        gate_feedback = "\n".join(errors)
        prior = state.data.get("critique_feedback") or ""
        dispatch(mode, state, chapter, 2, is_retry=True,
                 feedback="\n\n".join(p for p in (prior, gate_feedback) if p))
        return  # unreachable in handoff; server returns and the loop re-gates

    # --- execute (mock or nbconvert) ---
    if not executed.exists():
        if mode == "mock":
            subprocess.run(
                [sys.executable, str(FIXTURES / "mock_execute_notebook.py"),
                 str(visual), str(executed)],
                check=True, capture_output=True, text=True, timeout=120,
            )
        else:
            out = _execute_nbconvert(chapter, visual, executed)
            write_log(chapter, 2, state.retry("exec"), f"nbconvert:\n{out}")
            if not executed.exists():
                _exec_retry(state, chapter, mode, out or "nbconvert produced no output")
                return

    passed, errors = validate_notebook(executed, builder, executed=True)
    write_log(chapter, 2, state.retry("exec"),
              "executed interactivity gate: " + ("PASS" if passed else "FAIL\n" + "\n".join(errors)))
    if not passed:
        _exec_retry(state, chapter, mode, "\n".join(errors))
        return

    state.note_artifact(f"{chapter}_visual.ipynb", visual)
    state.note_artifact(f"{chapter}_executed.ipynb", executed)
    state.note_artifact("build_notebook.py", builder)
    state.set_flag("awaiting_desktop", False)
    state.data["pending_prompt"] = None
    state.data["critique_feedback"] = None  # consumed by this rebuild
    state.stage = "VERIFIED"
    state.save()
    info(f"{chapter}: Stage 2 PASS -> VERIFIED")


def _exec_retry(state: PipelineState, chapter: str, mode: str, feedback: str) -> None:
    """exec budget (3): retry via worker dispatch or hard-fail."""
    if not state.budget_left("exec"):
        state.stage = "FAILED_STAGE_2"
        state.save()
        raise HardFail(
            f"exec budget exhausted ({state.retry('exec')}/"
            f"{ps.RETRY_BUDGETS['exec']}) for {chapter} -> FAILED_STAGE_2:\n{feedback}"
        )
    # Stale executed artifact must be removed so the worker re-executes.
    stale = chapter_dir(chapter) / f"{chapter}_executed.ipynb"
    stale.unlink(missing_ok=True)
    state.clear_artifact(f"{chapter}_executed.ipynb")
    state.save()
    if mode == "mock":
        raise HardFail(f"Stage 2 execution failed for {chapter}:\n{feedback}")
    prior = state.data.get("critique_feedback") or ""
    dispatch(mode, state, chapter, 2, is_retry=True, retry_key="exec",
             feedback="\n\n".join(p for p in (prior, feedback) if p))


# ---------------------------------------------------------------------------
# Worker dispatch router
# ---------------------------------------------------------------------------

def dispatch(mode: str, state: PipelineState, chapter: str, stage: int,
             feedback: str = "", chunk_note: str = "",
             retry_key: str | None = None,
             chunk_index: int | None = None,
             is_retry: bool = False) -> None:
    if mode == "server":
        dispatch_server(state, chapter, stage, feedback=feedback,
                        chunk_note=chunk_note, chunk_index=chunk_index,
                        retry_key=retry_key, is_retry=is_retry)
        return  # server returns synchronously; gate re-checked by caller loop
    emit_handoff_prompt(state, chapter, stage, feedback=feedback,
                        chunk_note=chunk_note, retry_key=retry_key,
                        chunk_index=chunk_index, is_retry=is_retry)


# ---------------------------------------------------------------------------
# Stage 3: pedagogical critique (critic)
# ---------------------------------------------------------------------------

def make_critique_view(src: Path, dst: Path) -> None:
    """§5.4 aggressive output stripping for the critique-view notebook."""
    nb = nbformat.read(str(src), as_version=4)
    # Strip ipywidgets state blob from notebook metadata (~2MB+ on multi-panel
    # notebooks) so the critique view fits comfortably in 64k-context models.
    if isinstance(nb.get("metadata"), dict):
        nb["metadata"].pop("widgets", None)
    for cell in nb.cells:
        new_outputs = []
        for out in cell.get("outputs", []):
            otype = out.get("output_type")
            if otype == "stream":
                text = out.get("text", "")
                new_outputs.append(NotebookNode({**out, "text": text[:200]}))
            elif otype in ("display_data", "execute_result"):
                data = dict(out.get("data", {}))
                for mime in list(data):
                    if mime.startswith("image/") or mime in (
                        "application/vnd.plotly.v1+json",
                        "application/vnd.jupyter.widget-view+json",
                        "text/html",
                    ):
                        data.pop(mime)
                if "text/plain" in data:
                    tp = data["text/plain"]
                    if isinstance(tp, list):
                        data["text/plain"] = [s[:200] for s in tp]
                    else:
                        data["text/plain"] = str(tp)[:200]
                new_outputs.append(NotebookNode({**out, "data": data}))
            else:
                new_outputs.append(out)
        if "outputs" in cell:
            cell["outputs"] = new_outputs
    nbformat.write(nb, str(dst))


def mock_write_critique(chapter: str) -> None:
    which = os.environ.get("KREYSZIG_MOCK_CRITIC", "pass")
    fixture = FIXTURES / ("critic_pass.json" if which == "pass" else "critic_fail.json")
    shutil.copyfile(fixture, chapter_dir(chapter) / "CRITIQUE.json")


def stage3_turn(state: PipelineState, chapter: str, mode: str) -> None:
    """Execute (or schedule) Stage 3; advance to READY_FOR_REVIEW or loop."""
    chdir = chapter_dir(chapter)
    executed = chdir / f"{chapter}_executed.ipynb"
    view = chdir / f"{chapter}_critique_view.ipynb"
    critique = chdir / "CRITIQUE.json"

    make_critique_view(executed, view)
    state.note_artifact(f"{chapter}_critique_view.ipynb", view)

    if mode == "mock":
        mock_write_critique(chapter)
    elif not critique.exists():
        dispatch(mode, state, chapter, 3)
        return  # handoff: pause happened; resume will re-enter via gate below

    attempt = state.retry("critique_schema")
    passed, errors = validate_critique(critique)
    write_log(chapter, 3, attempt,
              "CRITIQUE.json gate: " + ("PASS" if passed else "FAIL\n" + "\n".join(errors)))
    if not passed:
        if not state.budget_left("critique_schema"):
            state.stage = "FAILED_STAGE_3"
            state.save()
            raise HardFail(f"critique_schema budget exhausted for {chapter}: " + "; ".join(errors))
        state.save()
        if mode == "mock":
            raise HardFail(f"Stage 3 CRITIQUE.json gate failed for {chapter}:\n" + "\n".join(errors))
        critique.unlink(missing_ok=True)
        dispatch(mode, state, chapter, 3, feedback="\n".join(errors),
                 is_retry=True)
        return

    data = json.loads(critique.read_text())
    state.note_artifact("CRITIQUE.json", critique)
    state.save()

    if data["approved"] and data["score"] >= 9:
        state.stage = "CRITIQUED"
        state.data["critique_feedback"] = None  # nothing left to feed back
        state.save()
        state.stage = "READY_FOR_REVIEW"
        state.set_flag("awaiting_desktop", False)
        state.data["pending_prompt"] = None
        state.save()
        info(f"{chapter}: critique APPROVED (score {data['score']}) -> READY_FOR_REVIEW")
        return

    # Rejected: consume one critique cycle (§4.2, global per chapter).
    state.bump_retry("critique_cycles")
    cycles = state.retry("critique_cycles")
    state.save()
    improvements = "\n".join(f"- {s}" for s in data["improvements"])
    write_log(chapter, 3, attempt, f"critique REJECTED (cycle {cycles}):\n{improvements}")
    if cycles >= ps.RETRY_BUDGETS["critique_cycles"]:
        marker = chdir / "NEEDS_HUMAN"
        marker.write_text(
            f"critique_cycles budget exhausted ({cycles}/"
            f"{ps.RETRY_BUDGETS['critique_cycles']}). Last improvements:\n{improvements}\n",
            encoding="utf-8",
        )
        state.set_flag("max_critique_cycles_reached", True)
        state.stage = "NEEDS_HUMAN"
        state.save()
        warn(
            f"{chapter}: critique budget exhausted -> NEEDS_HUMAN "
            f"(marker: {marker}). Review manually, then `reset` or `approve --force`."
        )
        return  # exit 0 per §4.3
    # New critique cycle: reset build_schema/exec, rebuild at Stage 2 (§4.2).
    state.begin_critique_cycle()
    critique.unlink(missing_ok=True)
    state.clear_artifact("CRITIQUE.json")
    # Invalidate the stale Stage 2 artifacts: the builder must regenerate
    # build_notebook.py's output incorporating the improvements, and the
    # executed notebook must reflect the new code (mirrors the stale-artifact
    # removal in _exec_retry). Without this, stage2_turn sees the old visual
    # notebook, re-passes the gate as a no-op, and the feedback never reaches
    # the builder.
    for name in (f"{chapter}_visual.ipynb", f"{chapter}_executed.ipynb",
                 f"{chapter}_critique_view.ipynb"):
        (chdir / name).unlink(missing_ok=True)
        state.clear_artifact(name)
    # Persist the critic's improvements so the builder dispatch (and any
    # build_schema/exec retries during this rebuild) carry them as feedback.
    state.data["critique_feedback"] = improvements
    state.stage = "PLANNED"
    state.save()
    info(f"{chapter}: critique rejected (cycle {cycles}); rebuilding at Stage 2 "
         f"with {len(data['improvements'])} improvement(s) as builder feedback")


# ---------------------------------------------------------------------------
# Resume sweep (§1.5 hash-mismatch rule) + run loop
# ---------------------------------------------------------------------------

def resume_sweep(state: PipelineState, chapter: str) -> None:
    """Warn + demote the stage whenever an expected artifact is missing or
    its SHA-256 differs from state.json (hash-mismatch rule)."""
    chdir = chapter_dir(chapter)
    checks = [
        ("PLAN.md", chdir / "PLAN.md", {"PLANNED", "VERIFIED", "CRITIQUED",
                                        "READY_FOR_REVIEW", "NEEDS_HUMAN",
                                        "APPROVED", "COMPILED"}),
        (f"{chapter}_visual.ipynb", chdir / f"{chapter}_visual.ipynb",
         {"VERIFIED", "CRITIQUED", "READY_FOR_REVIEW", "NEEDS_HUMAN",
          "APPROVED", "COMPILED"}),
        (f"{chapter}_executed.ipynb", chdir / f"{chapter}_executed.ipynb",
         {"VERIFIED", "CRITIQUED", "READY_FOR_REVIEW", "NEEDS_HUMAN",
          "APPROVED", "COMPILED"}),
        ("CRITIQUE.json", chdir / "CRITIQUE.json",
         {"CRITIQUED", "READY_FOR_REVIEW", "NEEDS_HUMAN", "APPROVED", "COMPILED"}),
    ]
    broken_to = None
    for name, path, stages in checks:
        if state.stage not in stages:
            continue
        if not state.artifact_is_intact(name, path):
            if path.exists():
                warn(f"artifact hash mismatch or untracked: {path} — treating "
                     f"stage and all downstream stages as incomplete; re-running.")
            else:
                warn(f"expected artifact missing: {path} — re-running stage.")
            state.clear_artifact(name)
            broken_to = name
    if broken_to == "PLAN.md":
        state.stage = "INGESTED"
    elif broken_to in (f"{chapter}_visual.ipynb", f"{chapter}_executed.ipynb"):
        state.stage = "PLANNED"
    elif broken_to == "CRITIQUE.json":
        state.stage = "VERIFIED"
    state.set_flag("awaiting_desktop", False)
    state.data["pending_prompt"] = None
    state.save()


def determine_mode(mock_agent: bool) -> str:
    if mock_agent:
        return "mock"
    if os.environ.get("OPENCODE_SERVER_URL"):
        return "server"
    return "handoff"


def run_stage_loop(state: PipelineState, chapter: str, mode: str) -> None:
    """Drive stages until a terminal state, a pause, or a hard fail."""
    guard = 0
    while state.stage not in (
        "READY_FOR_REVIEW", "NEEDS_HUMAN", "APPROVED", "COMPILED",
    ):
        guard += 1
        if guard > 24:  # sanity bound; budgets should terminate far earlier
            raise HardFail(f"{chapter}: stage loop exceeded 24 iterations — aborting.")
        if state.stage.startswith("FAILED_STAGE"):
            raise HardFail(f"{chapter} is in terminal failure state {state.stage}.")
        if state.stage == "INGESTED":
            stage1_turn(state, chapter, mode)
        elif state.stage == "PLANNED":
            stage2_turn(state, chapter, mode)
        elif state.stage == "VERIFIED":
            stage3_turn(state, chapter, mode)
        elif state.stage == "CRITIQUED":
            state.stage = "READY_FOR_REVIEW"
            state.save()
        else:
            raise HardFail(f"{chapter}: unexpected stage {state.stage!r}.")


def cmd_run(args: argparse.Namespace) -> int:
    chapter = args.chapter
    mode = determine_mode(args.mock_agent)
    if not chapter_md_path(chapter).exists():
        warn(f"chapter markdown not found: {chapter_md_path(chapter)} — run ingest.py first.")
        return EXIT_FAIL
    lock = ChapterLock(chapter)
    try:
        lock.acquire()
    except RuntimeError as exc:
        warn(str(exc))
        return EXIT_FAIL
    try:
        state = PipelineState(chapter)
        resume_sweep(state, chapter)
        run_stage_loop(state, chapter, mode)
        if args.copy and state.data.get("pending_prompt"):
            subprocess.run(["pbcopy"], input=Path(state.data["pending_prompt"]).read_text(),
                           text=True, check=False)
            info("Pending prompt copied to clipboard.")
        if state.stage == "NEEDS_HUMAN":
            warn(f"{chapter} finished in NEEDS_HUMAN (see marker file); exiting 0 "
                 f"with warning per §4.3.")
            return EXIT_OK
        info(f"{chapter}: run complete — stage {state.stage}")
        return EXIT_OK
    except PipelinePause as exc:
        if getattr(args, "copy", False) and state.data.get("pending_prompt"):
            subprocess.run(["pbcopy"], input=Path(state.data["pending_prompt"]).read_text(),
                           text=True, check=False)
            info("Pending prompt copied to clipboard.")
        info(f"Paused (AWAITING_DESKTOP): {exc}")
        return EXIT_AWAITING
    except HardFail as exc:
        warn(str(exc))
        return EXIT_FAIL
    finally:
        lock.release()


# ---------------------------------------------------------------------------
# approve
# ---------------------------------------------------------------------------

def cmd_approve(args: argparse.Namespace) -> int:
    chapter = args.chapter
    state = PipelineState(chapter)
    if state.stage == "NEEDS_HUMAN" and not args.force:
        warn(f"{chapter} is NEEDS_HUMAN — approve refused (§1.4). "
             f"Use --force to override after manual review.")
        return EXIT_FAIL
    if state.stage not in ("READY_FOR_REVIEW", "APPROVED", "COMPILED") and not args.force:
        warn(f"{chapter} is not reviewable (stage {state.stage}); nothing to approve.")
        return EXIT_FAIL
    src = chapter_dir(chapter) / f"{chapter}_executed.ipynb"
    if not src.exists():
        warn(f"executed notebook not found: {src}")
        return EXIT_FAIL
    REVIEWED_DIR.mkdir(parents=True, exist_ok=True)
    dst = REVIEWED_DIR / f"{chapter}_visual.ipynb"
    shutil.copyfile(src, dst)
    info(f"Promoted {src} -> {dst}")
    if args.copy:
        COLAB_DIR.mkdir(parents=True, exist_ok=True)
        colab = COLAB_DIR / f"{chapter}_sandbox.ipynb"
        shutil.copyfile(src, colab)
        info(f"Exported Colab-ready copy: {colab}")
    if state.stage != "NEEDS_HUMAN":
        state.stage = "APPROVED"
    state.save()
    return EXIT_OK


# ---------------------------------------------------------------------------
# Stage 4: pure-theory synthesis (synthesizer, AGENTS.md §3)
# ---------------------------------------------------------------------------

def stage4_turn(state: PipelineState, chapter: str, mode: str) -> Path:
    """Ensure theory_notes/<chXX>.md exists and passes validate_theory_note."""
    theory_path = THEORY_DIR / f"{chapter}.md"
    THEORY_DIR.mkdir(parents=True, exist_ok=True)
    rel_key = f"theory_notes/{chapter}.md"

    if mode == "mock":
        shutil.copyfile(FIXTURES / "theory_note.md", theory_path)
    elif not theory_path.exists():
        dispatch(mode, state, chapter, 4)
        # In server mode dispatch returned synchronously; handoff raised PipelinePause.

    while True:
        attempt = state.retry("theory")
        passed, errors = validate_theory_note(theory_path)
        write_log(chapter, 4, attempt,
                  "theory_notes gate: " + ("PASS" if passed else "FAIL\n" + "\n".join(errors)))
        if passed:
            state.note_artifact(rel_key, theory_path)
            state.set_flag("awaiting_desktop", False)
            state.data["pending_prompt"] = None
            state.save()
            info(f"{chapter}: Stage 4 PASS -> {theory_path}")
            return theory_path
        if not state.budget_left("theory"):
            state.stage = "FAILED_STAGE_4"
            state.save()
            raise HardFail(f"theory budget exhausted ({chapter}): " + "; ".join(errors))
        state.save()
        if mode == "mock":
            raise HardFail(f"Stage 4 theory gate failed for {chapter}:\n" + "\n".join(errors))
        theory_path.unlink(missing_ok=True)
        dispatch(mode, state, chapter, 4, feedback="\n".join(errors), is_retry=True)


def cmd_synthesize(args: argparse.Namespace) -> int:
    chapter = args.chapter
    mode = determine_mode(args.mock_agent)
    src_md = ROOT / "01_chapters" / f"{chapter}.md"
    if not src_md.exists():
        warn(f"Chapter markdown missing: {src_md} — run ingest.py first.")
        return EXIT_FAIL
    lock = ChapterLock(chapter)
    try:
        lock.acquire()
    except RuntimeError as exc:
        warn(str(exc))
        return EXIT_FAIL
    try:
        state = PipelineState(chapter)
        theory_path = stage4_turn(state, chapter, mode)
        if getattr(args, "copy", False) and state.data.get("pending_prompt"):
            subprocess.run(["pbcopy"], input=Path(state.data["pending_prompt"]).read_text(),
                           text=True, check=False)
        info(f"{chapter}: theory note ready at {theory_path}")
        return EXIT_OK
    except PipelinePause as exc:
        if getattr(args, "copy", False) and state.data.get("pending_prompt"):
            subprocess.run(["pbcopy"], input=Path(state.data["pending_prompt"]).read_text(),
                           text=True, check=False)
            info("Pending prompt copied to clipboard.")
        info(f"Paused (AWAITING_DESKTOP): {exc}")
        return EXIT_AWAITING
    except HardFail as exc:
        warn(str(exc))
        return EXIT_FAIL
    finally:
        lock.release()


# ---------------------------------------------------------------------------
# compile (Stage 5)
# ---------------------------------------------------------------------------

def cmd_compile(args: argparse.Namespace) -> int:
    chapter = args.chapter
    mode = determine_mode(args.mock_agent)
    real_manim = (mode != "mock") or bool(args.real_manim) or os.environ.get("KREYSZIG_REAL_MANIM") == "1"
    state = PipelineState(chapter)
    if state.stage not in ("APPROVED", "COMPILED"):
        warn(f"{chapter} must be APPROVED before compile (stage {state.stage}).")
        return EXIT_FAIL
    web_dir = WEB_PORT_ROOT / chapter
    lock = ChapterLock(chapter)
    try:
        lock.acquire()
    except RuntimeError as exc:
        warn(str(exc))
        return EXIT_FAIL
    try:
        theory_note = THEORY_DIR / f"{chapter}.md"
        if mode != "mock":
            # Ensure Stage 4 theory note exists & passes zero-code/LaTeX/Colab gate
            # before Stage 5 web compilation so 06_video_purposed_html/ always builds.
            if not theory_note.exists() or not state.artifact_is_intact(f"theory_notes/{chapter}.md", theory_note):
                stage4_turn(state, chapter, mode)

        if state.stage == "COMPILED" and all(
            state.artifact_is_intact(n, web_dir / n)
            for n in ("index.html", "scene.js", "manim_scenes.py")
        ):
            info(f"{chapter}: web port already compiled and intact.")
            return EXIT_OK

        attempt = state.retry("manim")
        while True:
            if mode == "mock":
                for src_name, dst_name in (
                    ("web_port_index.html", "index.html"),
                    ("web_port_scene.js", "scene.js"),
                    ("web_port_manim_scenes.py", "manim_scenes.py"),
                ):
                    web_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(FIXTURES / src_name, web_dir / dst_name)
            elif mode == "handoff" and not (web_dir / "scene.js").exists():
                emit_handoff_prompt(state, chapter, 5)
                return EXIT_AWAITING
            elif mode == "server":
                dispatch_server(state, chapter, 5)
                attempt = state.retry("manim")

            passed, errors = validate_web_port(web_dir, mock_manim=not real_manim,
                                               real_manim=real_manim)
            write_log(chapter, 5, attempt,
                      "web port gate: " + ("PASS" if passed else "FAIL\n" + "\n".join(errors)))
            if passed:
                for n in ("index.html", "scene.js", "manim_scenes.py"):
                    state.note_artifact(n, web_dir / n)
                state.stage = "COMPILED"
                state.set_flag("awaiting_desktop", False)
                state.data["pending_prompt"] = None
                state.save()
                info(f"{chapter}: Stage 5 PASS -> COMPILED")
                video_script = REPO / "render_video_html.py"
                theory_note = ROOT / "theory_notes" / f"{chapter}.md"
                if mode != "mock" and video_script.exists() and theory_note.exists():
                    rc = subprocess.run([sys.executable, str(video_script), chapter],
                                        check=False).returncode
                    if rc != 0:
                        warn(f"{chapter}: render_video_html.py failed (exit {rc})")
                        return EXIT_FAIL
                return EXIT_OK
            if not state.budget_left("manim"):
                warn(f"manim budget exhausted ({state.retry('manim')}/"
                     f"{ps.RETRY_BUDGETS['manim']}) for {chapter} -> FAILED_STAGE_5")
                return EXIT_FAIL
            if mode == "mock":
                warn("Stage 5 gate failed in mock mode:\n" + "\n".join(errors))
                return EXIT_FAIL
            write_log(chapter, 5, attempt, "feeding stderr back to compiler")
            emit_handoff_prompt(state, chapter, 5, feedback="\n".join(errors),
                                is_retry=True)
            return EXIT_AWAITING
    except PipelinePause as exc:
        if getattr(args, "copy", False) and state.data.get("pending_prompt"):
            subprocess.run(["pbcopy"], input=Path(state.data["pending_prompt"]).read_text(),
                           text=True, check=False)
            info("Pending prompt copied to clipboard.")
        info(f"Paused (AWAITING_DESKTOP): {exc}")
        return EXIT_AWAITING
    except HardFail as exc:
        warn(str(exc))
        return EXIT_FAIL
    finally:
        lock.release()


# ---------------------------------------------------------------------------
# reset
# ---------------------------------------------------------------------------

_RESET_ARTIFACTS = {
    1: ["PLAN.md"],
    2: ["build_notebook.py"],
    3: ["CRITIQUE.json"],
}


def cmd_reset(args: argparse.Namespace) -> int:
    chapter = args.chapter
    stage = args.from_stage
    chdir = chapter_dir(chapter)
    logs = chdir / "logs"
    logs.mkdir(parents=True, exist_ok=True)  # §5.4: logs always preserved

    if stage in (1, 2, 3, 4):
        names = []
        if stage <= 1:
            names += [chdir / "PLAN.md"] + list(chdir.glob("PLAN_chunk*.md"))
        if stage <= 2:
            names += [chdir / "build_notebook.py",
                      chdir / f"{chapter}_visual.ipynb",
                      chdir / f"{chapter}_executed.ipynb"]
        if stage <= 3:
            names += [chdir / "CRITIQUE.json", chdir / f"{chapter}_critique_view.ipynb"]
        if stage <= 4:
            names += [THEORY_DIR / f"{chapter}.md",
                      ROOT / "05_standalone_html" / f"{chapter}.html",
                      ROOT / "06_video_purposed_html" / f"{chapter}.html"]
        for p in names:
            p.unlink(missing_ok=True)
        if stage <= 3:
            (chdir / "NEEDS_HUMAN").unlink(missing_ok=True)
        if (chdir / "prompts").exists():
            shutil.rmtree(chdir / "prompts")

    if stage in (4, 5):
        web_dir = WEB_PORT_ROOT / chapter
        if web_dir.exists():
            for entry in web_dir.iterdir():
                if entry.name == "logs":
                    continue  # preserve logs/ (§5.4)
                if entry.is_dir():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()
            if not any(web_dir.iterdir()):
                web_dir.rmdir()

    state = PipelineState(chapter)
    data = state.data
    if stage in (1, 2, 3):
        # Mirror the per-stage artifact deletion: only reset the retry
        # counters and artifact hashes belonging to stages >= N.
        reset_keys = ["critique_schema", "critique_cycles", "theory", "manim"]
        drop_hashes = ["CRITIQUE.json", f"{chapter}_critique_view.ipynb",
                       f"theory_notes/{chapter}.md",
                       "index.html", "scene.js", "manim_scenes.py"]
        if stage <= 2:
            reset_keys += ["build_schema", "exec"]
            drop_hashes += ["build_notebook.py",
                            f"{chapter}_visual.ipynb",
                            f"{chapter}_executed.ipynb"]
        if stage <= 1:
            reset_keys += ["plan"]
            drop_hashes += ["PLAN.md"]
        for k in reset_keys:
            data["retries"][k] = 0
        for n in drop_hashes:
            data["artifact_hashes"].pop(n, None)
        data["flags"]["max_critique_cycles_reached"] = False
        if stage <= 3:
            data["critique_feedback"] = None  # stale critique improvements dropped
    if stage == 4:
        data["retries"]["theory"] = 0
        data["retries"]["manim"] = 0
        for n in (f"theory_notes/{chapter}.md", "index.html", "scene.js", "manim_scenes.py"):
            data["artifact_hashes"].pop(n, None)
    if stage == 5:
        data["retries"]["manim"] = 0
        for n in ("index.html", "scene.js", "manim_scenes.py"):
            data["artifact_hashes"].pop(n, None)
    data["pending_prompt"] = None
    data["flags"]["awaiting_desktop"] = False
    data["stage"] = {1: "INGESTED", 2: "PLANNED", 3: "VERIFIED", 4: "APPROVED", 5: "APPROVED"}[stage]
    state.save()
    info(f"{chapter}: reset from stage {stage} (stage={data['stage']}); logs preserved at {logs}")
    return EXIT_OK


# ---------------------------------------------------------------------------
# status / render-html / CLI
# ---------------------------------------------------------------------------

def cmd_status(_args: argparse.Namespace) -> int:
    draft = ps.DRAFT_DIR
    chapters = sorted(p.name for p in draft.iterdir() if p.is_dir()) if draft.exists() else []
    if not chapters:
        info("No chapters in 02_draft_workspace/ yet.")
        return EXIT_OK
    header = f"{'Chapter':<8} | {'Stage':<16} | {'Retries (P/BS/Ex/CS/CC/T/M)':<26} | {'Flags':<28} | Pending Prompt"
    print(header)
    print("-" * len(header))
    for ch in chapters:
        state = PipelineState(ch)
        r = state.data["retries"]
        retries = f"{r.get('plan', 0)}/{r.get('build_schema', 0)}/{r.get('exec', 0)}/" \
                  f"{r.get('critique_schema', 0)}/{r.get('critique_cycles', 0)}/" \
                  f"{r.get('theory', 0)}/{r.get('manim', 0)}"
        flags = ",".join(k for k, v in state.data["flags"].items() if v) or "-"
        stage = state.stage
        if stage == "NEEDS_HUMAN":
            stage = "\033[1;31m[! NEEDS_HUMAN !]\033[0m"
        pending = state.data.get("pending_prompt") or "-"
        print(f"{ch:<8} | {stage:<16} | {retries:<26} | {flags:<28} | {pending}")
    return EXIT_OK


def cmd_render_html(args: argparse.Namespace) -> int:
    script = REPO / "render_html.py"
    if not script.exists():
        warn("render_html.py is not implemented yet (planned for Step 5 / Stage 5).")
        return EXIT_FAIL
    cmd = [sys.executable, str(script)]
    if getattr(args, "all", False):
        cmd.append("--all")
    elif args.chapter:
        cmd.append(args.chapter)
    return subprocess.run(cmd, check=False).returncode


def cmd_render_video_html(args: argparse.Namespace) -> int:
    script = REPO / "render_video_html.py"
    if not script.exists():
        warn("render_video_html.py not found.")
        return EXIT_FAIL
    cmd = [sys.executable, str(script)]
    if getattr(args, "all", False):
        cmd.append("--all")
    elif args.chapter:
        cmd.append(args.chapter)
    return subprocess.run(cmd, check=False).returncode


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="orchestrator.py",
                                description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)

    pr = sub.add_parser("run", help="execute Stages 1-3 with hash-resume")
    pr.add_argument("chapter")
    pr.add_argument("--mock-agent", action="store_true")
    pr.add_argument("--copy", action="store_true", help="pbcopy pending prompt")
    pr.set_defaults(func=cmd_run)

    pa = sub.add_parser("approve", help="promote executed notebook to 03_reviewed_notebooks")
    pa.add_argument("chapter")
    pa.add_argument("--force", action="store_true")
    pa.add_argument("--copy", action="store_true", help="also export to colab_sandbox/")
    pa.set_defaults(func=cmd_approve)

    psy = sub.add_parser("synthesize", help="Stage 4: synthesize zero-code theory_notes/<chXX>.md (AGENTS.md §3)")
    psy.add_argument("chapter")
    psy.add_argument("--mock-agent", action="store_true")
    psy.add_argument("--copy", action="store_true", help="pbcopy pending prompt")
    psy.set_defaults(func=cmd_synthesize)

    pc = sub.add_parser("compile", help="Stage 5: web port + manim verification")
    pc.add_argument("chapter")
    pc.add_argument("--mock-agent", action="store_true")
    pc.add_argument("--real-manim", action="store_true")
    pc.add_argument("--copy", action="store_true")
    pc.set_defaults(func=cmd_compile)

    ph = sub.add_parser("render-html", help="build standalone HTML theory pages")
    ph.add_argument("chapter", nargs="?", default=None)
    ph.add_argument("--all", action="store_true")
    ph.set_defaults(func=cmd_render_html)

    pv = sub.add_parser(
        "render-video-html",
        help="build 06_video_purposed_html pages (theory + embedded Plotly graphs + Manim videos)",
    )
    pv.add_argument("chapter", nargs="?", default=None)
    pv.add_argument("--all", action="store_true")
    pv.set_defaults(func=cmd_render_video_html)

    pst = sub.add_parser("status", help="show per-chapter state table")
    pst.set_defaults(func=cmd_status)

    pre = sub.add_parser("reset", help="clear downstream artifacts & counters")
    pre.add_argument("chapter")
    pre.add_argument("--from-stage", type=int, required=True, choices=[1, 2, 3, 4, 5])
    pre.set_defaults(func=cmd_reset)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
