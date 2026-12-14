#!/usr/bin/env python3
"""Antigravity Stop hook: pre-production gates check with bounded retry counter.

Contract (strict protojson on stdout):
- Reads a single JSON payload from stdin.
- Writes EXACTLY ONE JSON object to stdout:
    {"decision": "stop"}
  or
    {"decision": "continue", "reason": "..."}
- Always exits 0; all diagnostics/errors go exclusively to stderr.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any

BUNDLE_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
FALLBACK_REPO_ROOT = Path(__file__).resolve().parents[2]
GATES_RUNNER = BUNDLE_SCRIPTS_DIR / "validators" / "run_preprod_gates.py"

MAX_ATTEMPTS = 3
NORMAL_TERMINATION_REASONS = {"", "NO_TOOL_CALL", "model_stop"}
SAFE_ID_RE = re.compile(r"[^a-zA-Z0-9_.-]+")


def _emit(decision: str, reason: str | None = None) -> int:
    out: dict[str, Any] = {"decision": decision}
    if reason:
        out["reason"] = reason
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


def _log_err(msg: str) -> None:
    sys.stderr.write(f"[sh-stop-gate] {msg}\n")
    sys.stderr.flush()


def _state_dir() -> Path:
    override = os.environ.get("SH_STOP_GATE_STATE_DIR")
    if override:
        return Path(override)
    return Path(tempfile.gettempdir()) / "sh_stop_gate"


def _counter_file(conversation_id: str) -> Path:
    safe_id = SAFE_ID_RE.sub("_", conversation_id.strip()) or "default"
    return _state_dir() / f"{safe_id}.json"


def _read_attempts(path: Path) -> int:
    if not path.exists():
        return 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        val = data.get("attempts", 0)
        return val if isinstance(val, int) and val >= 0 else 0
    except Exception:
        return 0


def _write_attempts(path: Path, attempts: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"attempts": attempts}), encoding="utf-8")


def _clear_attempts(path: Path) -> None:
    try:
        if path.exists():
            path.unlink()
    except OSError:
        pass


def _summarize_failure(stdout_text: str, stderr_text: str) -> str:
    try:
        report = json.loads(stdout_text)
        if isinstance(report, dict):
            failed_gates: list[str] = []
            for gate in report.get("gates") or []:
                if isinstance(gate, dict) and not gate.get("passed", True):
                    gname = str(gate.get("gate", "?"))
                    findings = gate.get("findings") or []
                    if findings and isinstance(findings[0], dict):
                        rule = findings[0].get("rule", "")
                        msg = findings[0].get("message", "")
                        failed_gates.append(f"{gname} ({rule}: {msg})")
                    else:
                        failed_gates.append(gname)
            if failed_gates:
                return "; ".join(failed_gates[:4])
    except Exception:
        pass
    fallback = (stderr_text or stdout_text or "run_preprod_gates.py retornou falha").strip()
    return fallback[:300]


def _resolve_workspace_root(payload: dict[str, Any]) -> Path:
    ws_paths = payload.get("workspacePaths")
    if isinstance(ws_paths, list):
        for item in ws_paths:
            if isinstance(item, str) and item.strip():
                return Path(item).resolve()
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        return Path(cwd).resolve()
    return FALLBACK_REPO_ROOT.resolve()


def handle(payload: dict[str, Any]) -> tuple[str, str | None]:
    if payload.get("fullyIdle") is False:
        return "stop", None

    term_reason = payload.get("terminationReason")
    if term_reason is not None:
        reason_str = str(term_reason).strip()
        if reason_str not in NORMAL_TERMINATION_REASONS:
            return "stop", None

    workspace_root = _resolve_workspace_root(payload)
    agents_override = os.environ.get("SH_STOP_GATE_AGENTS_DIR")
    agents_dir = Path(agents_override) if agents_override else (workspace_root / ".agents")

    if not agents_dir.exists() or not GATES_RUNNER.exists():
        return "stop", None

    conv_id = str(payload.get("conversationId") or "default")
    state_path = _counter_file(conv_id)
    attempts = _read_attempts(state_path)

    if attempts >= MAX_ATTEMPTS:
        return (
            "stop",
            f"Limite máximo de {MAX_ATTEMPTS} tentativas do Stop Gate atingido; liberando encerramento.",
        )

    cmd = [sys.executable, str(GATES_RUNNER), "--agents-dir", str(agents_dir)]
    if os.environ.get("SH_STOP_GATE_NO_GIT") == "1":
        cmd.append("--no-git")

    proc = subprocess.run(
        cmd,
        cwd=str(workspace_root),
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )

    if proc.returncode == 0:
        _clear_attempts(state_path)
        return "stop", None

    next_attempt = attempts + 1
    _write_attempts(state_path, next_attempt)
    summary = _summarize_failure(proc.stdout, proc.stderr)
    return (
        "continue",
        f"Pre-production gates reprovados (tentativa {next_attempt}/{MAX_ATTEMPTS}): {summary}. "
        "Corrija os bloqueadores antes de encerrar.",
    )


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            payload: dict[str, Any] = {}
        else:
            parsed = json.loads(raw)
            if not isinstance(parsed, dict):
                _log_err("Payload stdin não é objeto JSON; liberando stop.")
                return _emit("stop")
            payload = parsed
        decision, reason = handle(payload)
        return _emit(decision, reason)
    except Exception as exc:
        _log_err(f"Exceção interna: {exc}")
        return _emit("stop")


if __name__ == "__main__":
    sys.exit(main())
