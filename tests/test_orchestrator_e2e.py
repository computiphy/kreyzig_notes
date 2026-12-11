"""End-to-end tests for orchestrator.py (REQUIREMENTS.md §7.2).

Scenarios (hermetic via KREYSZIG_HOME, orchestrator run as a subprocess):

1. Happy path: ``run ch01 --mock-agent`` -> READY_FOR_REVIEW; approve
   promotes the executed notebook; ``approve --copy`` exports to
   ``colab_sandbox/``.
2. Fail-critic: ``KREYSZIG_MOCK_CRITIC=fail`` -> two critique cycles, then
   NEEDS_HUMAN with exit 0 + warning; approve refuses without --force.
3. Hash-mismatch resume: tampering with PLAN.md after a completed run is
   detected and the pipeline re-runs to READY_FOR_REVIEW.
4. Lock handling: a live-PID lock rejects the run (exit 1); a stale PID is
   reclaimed and the run proceeds.
5. Stage 5: ``compile --mock-agent`` -> COMPILED with web-port files and
   dummy media; ``reset --from-stage 5`` preserves logs/ and clears the rest.
6. Desktop handoff: default dispatch writes a prompt packet and exits 2
   (AWAITING_DESKTOP); placing fixture artifacts and re-running advances
   the state machine.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ORCH = REPO / "orchestrator.py"
FIXTURES = REPO / "mock_fixtures"

CHAPTER_MD = """# Chapter 1: Ordinary Differential Equations

## Section 1.1: Basic Concepts

First-order ODEs, separable equations, and the geometry of solution curves.

$$\\frac{dy}{dx} = ky$$

## Section 1.2: Linear Equations

Integrating factors and linear first-order equations.

$$\\frac{dy}{dx} + P(x)y = Q(x)$$

## Section 1.3: Exact Equations

Exact differential equations and potential functions.
"""


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

@pytest.fixture()
def workspace(tmp_path: Path) -> Path:
    """A minimal hermetic KREYSZIG_HOME with one synthetic chapter."""
    chapters = tmp_path / "01_chapters"
    chapters.mkdir()
    (chapters / "ch01.md").write_text(CHAPTER_MD, encoding="utf-8")
    (chapters / "manifest.json").write_text(
        json.dumps({"chapters": {"ch01": {"est_tokens": 1000, "pages": "1-28"}}}),
        encoding="utf-8",
    )
    for d in ("02_draft_workspace", "03_reviewed_notebooks", "04_web_port",
              "05_standalone_html", "colab_sandbox"):
        (tmp_path / d).mkdir()
    return tmp_path


def run_orch(workspace: Path, *args: str, env_extra: dict[str, str] | None = None,
             expect: int | None = None) -> subprocess.CompletedProcess:
    """Invoke the orchestrator as a subprocess against the test workspace.

    ``KREYSZIG_SKIP_MTIME_CHECK=1`` keeps provenance checks hermetic; any
    inherited OPENCODE_SERVER_URL is removed so dispatch defaults to the
    Desktop Handoff mode.
    """
    env = dict(os.environ)
    env["KREYSZIG_HOME"] = str(workspace)
    env["KREYSZIG_SKIP_MTIME_CHECK"] = "1"
    env.pop("OPENCODE_SERVER_URL", None)
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run(
        [sys.executable, str(ORCH), *args],
        cwd=REPO, env=env, capture_output=True, text=True, timeout=300,
    )
    if expect is not None:
        assert proc.returncode == expect, (
            f"exit {proc.returncode} != {expect}\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return proc


def read_state(workspace: Path, chapter: str = "ch01") -> dict:
    path = workspace / "02_draft_workspace" / chapter / "state.json"
    return json.loads(path.read_text(encoding="utf-8"))


def chdir(workspace: Path, chapter: str = "ch01") -> Path:
    return workspace / "02_draft_workspace" / chapter


def run_mock_happy(workspace: Path) -> None:
    """Drive a chapter all the way to READY_FOR_REVIEW via mock agents."""
    run_orch(workspace, "run", "ch01", "--mock-agent", expect=0)
    state = read_state(workspace)
    assert state["stage"] == "READY_FOR_REVIEW"


# ---------------------------------------------------------------------------
# §7.2 scenario 1: happy path (mock agents)
# ---------------------------------------------------------------------------

def test_happy_path_reaches_ready_for_review(workspace: Path) -> None:
    run_mock_happy(workspace)
    state = read_state(workspace)
    cd = chdir(workspace)
    # All Stage 1-3 artifacts exist and are hash-recorded.
    for name in ("PLAN.md", "build_notebook.py", "ch01_visual.ipynb",
                 "ch01_executed.ipynb", "CRITIQUE.json",
                 "ch01_critique_view.ipynb"):
        assert (cd / name).exists(), f"missing artifact {name}"
    assert "PLAN.md" in state["artifact_hashes"]
    assert state["retries"]["critique_cycles"] == 0
    assert not state["flags"].get("awaiting_desktop", False)


def test_approve_promotes_executed_notebook(workspace: Path) -> None:
    run_mock_happy(workspace)
    proc = run_orch(workspace, "approve", "ch01", expect=0)
    promoted = workspace / "03_reviewed_notebooks" / "ch01_visual.ipynb"
    assert promoted.exists()
    assert "Promoted" in proc.stdout
    # The reviewed notebook IS the executed one (copy semantics).
    import shutil
    src = chdir(workspace) / "ch01_executed.ipynb"
    assert promoted.read_bytes() == src.read_bytes()
    assert read_state(workspace)["stage"] == "APPROVED"


def test_approve_copy_exports_colab_sandbox(workspace: Path) -> None:
    run_mock_happy(workspace)
    run_orch(workspace, "approve", "ch01", "--copy", expect=0)
    exported = workspace / "colab_sandbox" / "ch01_sandbox.ipynb"
    assert exported.exists()
    assert read_state(workspace)["stage"] == "APPROVED"


# ---------------------------------------------------------------------------
# §7.2 scenario 2: fail-critic -> NEEDS_HUMAN (exit 0 + warning)
# ---------------------------------------------------------------------------

def test_fail_critic_needs_human(workspace: Path) -> None:
    proc = run_orch(workspace, "run", "ch01", "--mock-agent",
                    env_extra={"KREYSZIG_MOCK_CRITIC": "fail"}, expect=0)
    state = read_state(workspace)
    assert state["stage"] == "NEEDS_HUMAN"
    assert state["retries"]["critique_cycles"] == 2
    assert state["flags"].get("max_critique_cycles_reached") is True
    marker = chdir(workspace) / "NEEDS_HUMAN"
    assert marker.exists()
    # §4.3: exit 0 with a warning, not a hard fail.
    assert "WARNING" in proc.stderr or "WARNING" in proc.stdout


def test_approve_refuses_needs_human_without_force(workspace: Path) -> None:
    run_orch(workspace, "run", "ch01", "--mock-agent",
             env_extra={"KREYSZIG_MOCK_CRITIC": "fail"}, expect=0)
    proc = run_orch(workspace, "approve", "ch01", expect=1)
    assert "NEEDS_HUMAN" in (proc.stderr + proc.stdout)
    assert not (workspace / "03_reviewed_notebooks" / "ch01_visual.ipynb").exists()
    # --force overrides after manual review.
    run_orch(workspace, "approve", "ch01", "--force", expect=0)
    assert (workspace / "03_reviewed_notebooks" / "ch01_visual.ipynb").exists()


# ---------------------------------------------------------------------------
# §7.2 scenario 3: hash-mismatch resume (§1.5)
# ---------------------------------------------------------------------------

def test_tampered_plan_triggers_rerun(workspace: Path) -> None:
    run_mock_happy(workspace)
    # Tamper with the recorded PLAN.md so its SHA-256 no longer matches.
    plan = chdir(workspace) / "PLAN.md"
    plan.write_text(plan.read_text(encoding="utf-8") + "\n<!-- tampered -->\n",
                    encoding="utf-8")
    proc = run_orch(workspace, "run", "ch01", "--mock-agent", expect=0)
    assert "hash mismatch" in proc.stderr
    # The sweep demoted to INGESTED and the mock re-ran everything.
    assert read_state(workspace)["stage"] == "READY_FOR_REVIEW"
    assert read_state(workspace)["retries"]["critique_cycles"] == 0


def test_deleted_artifact_triggers_rerun(workspace: Path) -> None:
    run_mock_happy(workspace)
    (chdir(workspace) / "ch01_executed.ipynb").unlink()
    proc = run_orch(workspace, "run", "ch01", "--mock-agent", expect=0)
    assert "expected artifact missing" in proc.stderr
    assert read_state(workspace)["stage"] == "READY_FOR_REVIEW"


# ---------------------------------------------------------------------------
# §7.2 scenario 4: chapter lockfile
# ---------------------------------------------------------------------------

def _write_lock(chapter_dir: Path, pid: int) -> Path:
    lock = chapter_dir / ".lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(json.dumps({
        "pid": pid,
        "started_at": "2026-01-01T00:00:00Z",
        "heartbeat": "2026-01-01T00:00:00Z",
    }), encoding="utf-8")
    return lock


def test_live_lock_rejects_run(workspace: Path) -> None:
    # This pytest process is alive, so the orchestrator must refuse (exit 1).
    lock = _write_lock(chdir(workspace), os.getpid())
    proc = run_orch(workspace, "run", "ch01", "--mock-agent", expect=1)
    assert "locked by live PID" in proc.stderr
    assert not (chdir(workspace) / "state.json").exists()
    # The foreign lock must survive the rejected run.
    assert lock.exists()


def test_stale_lock_is_reclaimed(workspace: Path) -> None:
    # A PID that cannot exist; ChapterLock must reclaim it and proceed.
    _write_lock(chdir(workspace), 999999)
    run_orch(workspace, "run", "ch01", "--mock-agent", expect=0)
    assert read_state(workspace)["stage"] == "READY_FOR_REVIEW"
    # Lock is released after a successful run.
    assert not (chdir(workspace) / ".lock").exists()


# ---------------------------------------------------------------------------
# §7.2 scenario 5: Stage 5 compile + reset --from-stage 5
# ---------------------------------------------------------------------------

def test_compile_mock_reaches_compiled(workspace: Path) -> None:
    run_mock_happy(workspace)
    # compile refuses before approve.
    proc = run_orch(workspace, "compile", "ch01", "--mock-agent", expect=1)
    assert "must be APPROVED" in proc.stderr
    run_orch(workspace, "approve", "ch01", expect=0)
    run_orch(workspace, "compile", "ch01", "--mock-agent", expect=0)
    state = read_state(workspace)
    assert state["stage"] == "COMPILED"
    web = workspace / "04_web_port" / "ch01"
    for name in ("index.html", "scene.js", "manim_scenes.py"):
        assert (web / name).exists(), f"missing web-port file {name}"
    # validate_web_port(mock_manim=True) drops a dummy render under media/.
    assert list((web / "media").rglob("*.mp4")), "no dummy .mp4 under media/"


def test_reset_from_stage_2_keeps_plan(workspace: Path) -> None:
    """--from-stage 2 must keep stage-1 artifacts (PLAN.md) on disk."""
    run_mock_happy(workspace)  # reaches READY_FOR_REVIEW; all artifacts exist
    cd = chdir(workspace)
    assert (cd / "PLAN.md").exists()
    assert (cd / "CRITIQUE.json").exists()

    run_orch(workspace, "reset", "ch01", "--from-stage", "2", expect=0)
    state = read_state(workspace)
    assert state["stage"] == "PLANNED"
    # stage-1 output preserved ...
    assert (cd / "PLAN.md").exists()
    assert "PLAN.md" in state["artifact_hashes"]
    assert state["retries"]["plan"] == 0  # never bumped on this chapter anyway
    # ... stage >= 2 output removed.
    assert not (cd / "build_notebook.py").exists()
    assert not (cd / "ch01_visual.ipynb").exists()
    assert not (cd / "ch01_executed.ipynb").exists()
    assert not (cd / "CRITIQUE.json").exists()
    assert not (cd / "ch01_critique_view.ipynb").exists()
    assert state["retries"]["build_schema"] == 0
    assert state["retries"]["exec"] == 0
    assert state["retries"]["critique_cycles"] == 0
    assert state["flags"]["awaiting_desktop"] is False


def test_reset_from_stage_3_keeps_plan_and_build(workspace: Path) -> None:
    """--from-stage 3 must keep stage-1/2 artifacts, drop only critique ones."""
    run_mock_happy(workspace)
    cd = chdir(workspace)

    run_orch(workspace, "reset", "ch01", "--from-stage", "3", expect=0)
    state = read_state(workspace)
    assert state["stage"] == "VERIFIED"
    assert (cd / "PLAN.md").exists()
    assert (cd / "build_notebook.py").exists()
    assert (cd / "ch01_visual.ipynb").exists()
    assert (cd / "ch01_executed.ipynb").exists()
    assert not (cd / "CRITIQUE.json").exists()
    assert not (cd / "ch01_critique_view.ipynb").exists()
    assert "build_notebook.py" in state["artifact_hashes"]
    assert state["retries"]["critique_schema"] == 0


def test_reset_from_stage_5_preserves_logs(workspace: Path) -> None:
    run_mock_happy(workspace)
    run_orch(workspace, "approve", "ch01", expect=0)
    run_orch(workspace, "compile", "ch01", "--mock-agent", expect=0)
    web = workspace / "04_web_port" / "ch01"
    logs = web / "logs"
    logs.mkdir(exist_ok=True)
    (logs / "keep.log").write_text("manim output\n", encoding="utf-8")

    run_orch(workspace, "reset", "ch01", "--from-stage", "5", expect=0)
    # logs/ survives; generated web-port content is cleared.
    assert (logs / "keep.log").exists()
    assert not (web / "index.html").exists()
    assert not (web / "scene.js").exists()
    assert not (web / "manim_scenes.py").exists()
    state = read_state(workspace)
    assert state["stage"] == "APPROVED"
    assert state["retries"]["manim"] == 0


# ---------------------------------------------------------------------------
# §7.2 scenario 6: Desktop Handoff dispatch (default mode)
# ---------------------------------------------------------------------------

def test_handoff_emits_prompt_and_pauses(workspace: Path) -> None:
    proc = run_orch(workspace, "run", "ch01", expect=2)  # no mock, no server URL
    assert "AWAITING_DESKTOP" in proc.stdout
    cd = chdir(workspace)
    prompt = cd / "prompts" / "ch01_stage1_attempt0.prompt.md"
    assert prompt.exists()
    body = prompt.read_text(encoding="utf-8")
    assert "Inlined skill: kreyszig-visualizer" in body
    state = read_state(workspace)
    assert state["stage"] == "INGESTED"
    assert state["flags"]["awaiting_desktop"] is True
    assert state["pending_prompt"] == str(prompt)


def test_handoff_resume_advances_stage(workspace: Path) -> None:
    run_orch(workspace, "run", "ch01", expect=2)
    # The desktop worker delivers PLAN.md; re-running validates and schedules
    # the builder prompt for Stage 2.
    import shutil
    shutil.copyfile(FIXTURES / "PLAN.md", chdir(workspace) / "PLAN.md")
    proc = run_orch(workspace, "run", "ch01", expect=2)
    assert "AWAITING_DESKTOP" in proc.stdout
    stage2_prompt = chdir(workspace) / "prompts" / "ch01_stage2_attempt0.prompt.md"
    assert stage2_prompt.exists()
    assert "Inlined skill: colab-builder" in stage2_prompt.read_text(encoding="utf-8")
    state = read_state(workspace)
    assert state["stage"] == "PLANNED"
    assert state["flags"]["awaiting_desktop"] is True


# ---------------------------------------------------------------------------
# §4.2 regression tests: retry-budget semantics + critique-feedback loop
# ---------------------------------------------------------------------------

def _deliver_stage2_artifacts(workspace: Path) -> tuple[Path, Path]:
    """Simulate the desktop builder delivering Stage 2 outputs.

    Uses the mock builder/executor fixtures so the pipeline reaches VERIFIED
    without running a real nbconvert kernel (hermetic, fast).
    Returns (visual_path, executed_path).
    """
    cd = chdir(workspace)
    visual = cd / "ch01_visual.ipynb"
    executed = cd / "ch01_executed.ipynb"
    builder = cd / "build_notebook.py"
    import shutil
    import subprocess as sp
    shutil.copyfile(FIXTURES / "mock_build_notebook.py", builder)
    sp.run([sys.executable, str(builder), str(visual)], check=True,
           capture_output=True, timeout=120)
    sp.run([sys.executable, str(FIXTURES / "mock_execute_notebook.py"),
            str(visual), str(executed)], check=True, capture_output=True, timeout=120)
    return visual, executed


def _drive_to_critique(workspace: Path) -> Path:
    """Handoff-mode Stage 1->2->3 dispatch sequence; returns chapter dir."""
    import shutil
    cd = chdir(workspace)
    run_orch(workspace, "run", "ch01", expect=2)          # stage 1 prompt
    shutil.copyfile(FIXTURES / "PLAN.md", cd / "PLAN.md")
    run_orch(workspace, "run", "ch01", expect=2)          # stage 2 prompt
    _deliver_stage2_artifacts(workspace)
    run_orch(workspace, "run", "ch01", expect=2)          # gates pass -> stage 3 prompt
    assert read_state(workspace)["stage"] == "VERIFIED"
    assert (cd / "prompts" / "ch01_stage3_attempt0.prompt.md").exists()
    return cd


def test_critique_rejection_invalidates_artifacts_and_feeds_builder(
        workspace: Path) -> None:
    """Bug-B regression: a rejected critique must delete the stale Stage 2
    artifacts, persist the improvements, and the next Stage 2 dispatch must
    carry them as builder feedback (not re-pass the gate as a no-op)."""
    import shutil
    cd = _drive_to_critique(workspace)
    # Critic delivers a REJECTION (mock fixture, schema-valid).
    shutil.copyfile(FIXTURES / "critic_fail.json", cd / "CRITIQUE.json")
    # Re-running: gate passes, critique rejected -> cycle 1 consumed, stale
    # artifacts deleted, feedback persisted, builder prompt dispatched.
    proc = run_orch(workspace, "run", "ch01", expect=2)
    assert "rebuilding at Stage 2" in proc.stdout

    state = read_state(workspace)
    assert state["stage"] == "PLANNED"
    assert state["retries"]["critique_cycles"] == 1
    # Stale Stage 2 artifacts must be gone (else Stage 2 would no-op).
    assert not (cd / "ch01_visual.ipynb").exists()
    assert not (cd / "ch01_executed.ipynb").exists()
    assert "ch01_visual.ipynb" not in state["artifact_hashes"]
    assert "ch01_executed.ipynb" not in state["artifact_hashes"]
    # The builder prompt carries the critic's improvements verbatim.
    builder_prompt = cd / "prompts" / "ch01_stage2_attempt0.prompt.md"
    assert builder_prompt.exists()
    body = builder_prompt.read_text(encoding="utf-8")
    fail = json.loads((FIXTURES / "critic_fail.json").read_text())
    for improvement in fail["improvements"]:
        assert improvement in body
    assert state["critique_feedback"] is not None


def test_second_cycle_stage3_dispatch_does_not_exhaust_budget(workspace: Path) -> None:
    """Bug-A regression: an *initial* dispatch consumes no retry budget.

    After a critique cycle is consumed (build_schema/exec reset per §4.2) and
    the rebuilt notebook returns, the fresh Stage 3 dispatch must succeed
    instead of hard-failing on the critique_schema counter.
    """
    import shutil
    cd = _drive_to_critique(workspace)
    visual, executed = cd / "ch01_visual.ipynb", cd / "ch01_executed.ipynb"
    backup_v, backup_e = cd / "_backup_visual.ipynb", cd / "_backup_executed.ipynb"
    shutil.copyfile(visual, backup_v)
    shutil.copyfile(executed, backup_e)
    # Cycle 1: critique rejected -> feedback loop rebuilds at Stage 2.
    shutil.copyfile(FIXTURES / "critic_fail.json", cd / "CRITIQUE.json")
    run_orch(workspace, "run", "ch01", expect=2)
    state = read_state(workspace)
    assert state["stage"] == "PLANNED"
    assert state["retries"]["build_schema"] == 0  # reset by begin_critique_cycle
    # Simulate the desktop builder delivering the rebuilt notebook.
    shutil.copyfile(backup_v, visual)
    shutil.copyfile(backup_e, executed)
    backup_v.unlink()
    backup_e.unlink()
    # Fresh critic turn: first Stage 3 dispatch of cycle 2 must NOT hard-fail
    # on budget and must not consume the critique_schema counter.
    proc = run_orch(workspace, "run", "ch01", expect=2)
    assert "Retry budget exhausted" not in proc.stderr + proc.stdout
    assert read_state(workspace)["retries"]["critique_schema"] == 0
    assert (cd / "prompts" / "ch01_stage3_attempt0.prompt.md").exists()


def test_synthesize_mock_and_reset_stage_4(workspace: Path) -> None:
    """Stage 4 synthesize --mock-agent writes & gates theory_notes/ch01.md; reset --from-stage 4 clears it."""
    run_mock_happy(workspace)
    run_orch(workspace, "approve", "ch01", expect=0)
    run_orch(workspace, "synthesize", "ch01", "--mock-agent", expect=0)

    theory = workspace / "theory_notes" / "ch01.md"
    assert theory.exists()
    state = read_state(workspace)
    assert "theory_notes/ch01.md" in state["artifact_hashes"]

    run_orch(workspace, "reset", "ch01", "--from-stage", "4", expect=0)
    assert not theory.exists()
    state = read_state(workspace)
    assert "theory_notes/ch01.md" not in state["artifact_hashes"]
    assert state["retries"]["theory"] == 0
    assert state["stage"] == "APPROVED"


def test_synthesize_handoff_emits_prompt_and_retries_on_code(workspace: Path) -> None:
    """Stage 4 handoff emits prompt, rejects fenced code blocks, and passes on clean note."""
    import shutil
    run_mock_happy(workspace)
    run_orch(workspace, "approve", "ch01", expect=0)

    run_orch(workspace, "synthesize", "ch01", expect=2)
    state = read_state(workspace)
    assert state["flags"]["awaiting_desktop"] is True
    prompt = Path(state["pending_prompt"])
    assert prompt.exists()
    assert "Zero Code" in prompt.read_text(encoding="utf-8")

    # Bad theory note with fenced code triggers retry (executes once, bumps theory retry)
    theory = workspace / "theory_notes" / "ch01.md"
    theory.parent.mkdir(parents=True, exist_ok=True)
    theory.write_text("# Bad Note\n\n$x=1$\n\n```python\nprint(1)\n```\n", encoding="utf-8")
    run_orch(workspace, "synthesize", "ch01", expect=2)
    assert read_state(workspace)["retries"]["theory"] == 1

    # Clean theory note passes
    shutil.copyfile(FIXTURES / "theory_note.md", theory)
    run_orch(workspace, "synthesize", "ch01", expect=0)
    assert read_state(workspace)["flags"]["awaiting_desktop"] is False
