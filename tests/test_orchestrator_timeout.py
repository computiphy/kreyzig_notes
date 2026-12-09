"""Unit tests for subprocess timeout handling in orchestrator worker calls.

Regression: a hung nbconvert run used to raise an uncaught
``subprocess.TimeoutExpired`` that crashed the whole orchestrator with a
traceback (exit 1). Timeouts must instead be returned as failure *messages*
so ``stage2_turn`` routes them through ``_exec_retry`` (exec budget) like any
other execution failure.
"""

from __future__ import annotations

import subprocess

import orchestrator


def _boom(*args, **kwargs):
    raise subprocess.TimeoutExpired(cmd="nbconvert", timeout=600)


def test_execute_nbconvert_timeout_returns_message(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(orchestrator.subprocess, "run", _boom)
    out = orchestrator._execute_nbconvert(
        "ch01", tmp_path / "ch01_visual.ipynb", tmp_path / "ch01_executed.ipynb")
    assert "timed out" in out
    assert "900s" in out


def test_run_builder_script_timeout_returns_message(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(orchestrator.subprocess, "run", _boom)
    out = orchestrator._run_builder_script(
        "ch01", tmp_path / "build_notebook.py", tmp_path / "ch01_visual.ipynb")
    assert "timed out" in out
    assert "300s" in out
