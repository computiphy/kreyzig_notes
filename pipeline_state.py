"""Deterministic state persistence for the kreyszig-visual-lab pipeline.

Implements REQUIREMENTS.md §4.1 state.json schema, §1.5 atomic writes +
hash-mismatch resume semantics, and §4.2 per-failure-class retry budgets.
No LLM logic lives here — this module is pure Python and unit-testable.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Optional

# KREYSZIG_HOME lets the E2E test suite run the orchestrator against a
# throwaway workspace root without touching the real repository state.
ROOT = Path(os.environ.get("KREYSZIG_HOME", str(Path(__file__).resolve().parent)))
DRAFT_DIR = ROOT / "02_draft_workspace"

# §4.3 state-transition order (subset relevant to per-chapter tracking)
STAGES = ["INGESTED", "PLANNED", "VERIFIED", "CRITIQUED", "READY_FOR_REVIEW",
          "NEEDS_HUMAN", "APPROVED", "COMPILED"]

# §4.2 retry budgets: budget key -> (max_retries, per-critique-cycle reset?)
RETRY_BUDGETS = {
    "plan": 1,
    "build_schema": 2,
    "exec": 3,
    "critique_schema": 1,
    "critique_cycles": 2,
    "theory": 2,
    "manim": 3,
}
# build_schema and exec reset only when entering a new critique-driven rebuild
_CYCLE_RESET_KEYS = ("build_schema", "exec")


def chapter_dir(chapter: str) -> Path:
    return DRAFT_DIR / chapter


def state_path(chapter: str) -> Path:
    return chapter_dir(chapter) / "state.json"


def atomic_write_json(path: Path, payload: dict) -> None:
    """§1.5: write(.tmp) then os.replace() for crash-safe state writes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2))
    os.replace(tmp, path)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return f"sha256:{h.hexdigest()}"


def default_state(chapter: str) -> dict:
    """Fresh §4.1-conformant state document."""
    return {
        "chapter": chapter,
        "stage": "INGESTED",
        "retries": {k: 0 for k in RETRY_BUDGETS},
        "flags": {
            "max_critique_cycles_reached": False,
            "chunked_planning_used": False,
            "awaiting_desktop": False,
        },
        "pending_prompt": None,
        "critique_feedback": None,
        "artifact_hashes": {},
        "updated_at": "",
    }


class PipelineState:
    """Loads/saves 02_draft_workspace/<chXX>/state.json with hash-mismatch checks."""

    def __init__(self, chapter: str):
        self.chapter = chapter
        self.path = state_path(chapter)
        self.data: dict = (
            json.loads(self.path.read_text()) if self.path.exists() else default_state(chapter)
        )

    # ---- accessors ----------------------------------------------------
    @property
    def stage(self) -> str:
        return self.data["stage"]

    @stage.setter
    def stage(self, value: str) -> None:
        self.data["stage"] = value

    def retry(self, key: str) -> int:
        return self.data["retries"].get(key, 0)

    def bump_retry(self, key: str) -> int:
        if key not in RETRY_BUDGETS:
            raise KeyError(f"unknown retry budget key: {key}")
        self.data["retries"][key] = self.retry(key) + 1
        return self.data["retries"][key]

    def budget_left(self, key: str) -> bool:
        """True while key's counter is within its §4.2 budget."""
        return self.retry(key) < RETRY_BUDGETS[key]

    def set_flag(self, name: str, value: bool) -> None:
        self.data["flags"][name] = value

    def note_artifact(self, rel_name: str, path: Path) -> None:
        """Record sha256 of an artifact for crash-safe resume (§1.5)."""
        self.data["artifact_hashes"][rel_name] = sha256_of(path)

    def clear_artifact(self, rel_name: str) -> None:
        self.data["artifact_hashes"].pop(rel_name, None)

    def artifact_is_intact(self, rel_name: str, path: Path) -> bool:
        """Hash-mismatch rule: artifact present AND sha256 matches state."""
        expected = self.data["artifact_hashes"].get(rel_name)
        if expected is None:
            return False
        if not path.exists():
            return False
        return sha256_of(path) == expected

    def begin_critique_cycle(self) -> None:
        """§4.2: entering a new critique cycle resets build_schema & exec only."""
        for key in _CYCLE_RESET_KEYS:
            self.data["retries"][key] = 0

    # ---- persistence ---------------------------------------------------
    def save(self) -> None:
        self.data["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        atomic_write_json(self.path, self.data)

    @staticmethod
    def load(chapter: str) -> "PipelineState":
        return PipelineState(chapter)


# ---- concurrency lockfile (§1.6) ---------------------------------------
class ChapterLock:
    """Per-chapter advisory lockfile: 02_draft_workspace/<chXX>/.lock.

    Holds {pid, started_at, heartbeat}. Aborts (exit 1) if a live process
    holds the lock; stale locks (dead PID) are reclaimed.
    """

    def __init__(self, chapter: str):
        self.path = chapter_dir(chapter) / ".lock"

    @staticmethod
    def _pid_alive(pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True  # exists, owned by someone else
        return True

    def acquire(self) -> None:
        if self.path.exists():
            try:
                existing = json.loads(self.path.read_text())
                pid = int(existing.get("pid", -1))
            except (ValueError, json.JSONDecodeError):
                pid = -1
            if pid > 0 and self._pid_alive(pid):
                raise RuntimeError(
                    f"Chapter '{self.chapter_name()}' is locked by live PID {pid} "
                    f"(started {existing.get('started_at')}). "
                    "Another pipeline run is in progress; wait for it or kill it."
                )
            # stale lock from a dead PID — reclaim
            self.path.unlink(missing_ok=True)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_json(self.path, {
            "pid": os.getpid(),
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "heartbeat": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })

    def heartbeat(self) -> None:
        if self.path.exists():
            try:
                existing: dict[str, Any] = json.loads(self.path.read_text())
            except json.JSONDecodeError:
                return
            existing["heartbeat"] = time.strftime(
                "%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            atomic_write_json(self.path, existing)

    def release(self) -> None:
        self.path.unlink(missing_ok=True)

    def chapter_name(self) -> str:
        return self.path.parent.name

    def __enter__(self) -> "ChapterLock":
        self.acquire()
        return self

    def __exit__(self, *exc) -> None:
        self.release()
