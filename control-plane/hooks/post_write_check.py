#!/usr/bin/env python3
"""Antigravity PostToolUse hook: automatic ACID handoff validation.

Contract (strict protojson on stdout):
- Reads a single JSON payload from stdin.
- Writes EXACTLY ONE JSON object to stdout:
    {}
  or
    {"overwriteResult": "..."}
- Always exits 0; all diagnostics/errors go exclusively to stderr.
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
from typing import Any

BUNDLE_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
FALLBACK_REPO_ROOT = Path(__file__).resolve().parents[2]
_BUNDLED_VALIDATOR = BUNDLE_SCRIPTS_DIR / "validators" / "validate-handoff.mjs"
VALIDATOR_SCRIPT = (
    _BUNDLED_VALIDATOR
    if _BUNDLED_VALIDATOR.exists()
    else FALLBACK_REPO_ROOT / "knowledge" / "documents" / "validate-handoff.mjs"
)

HANDOFF_DOC_FILENAMES = {
    "PITCH.md",
    "DOMINIO.md",
    "PRD.md",
    "GROWTH.md",
    "EPICO.md",
    "BACKLOG.md",
    "ACCEPTANCE-CRITERIA.md",
    "ADR.md",
    "SDD.md",
    "TASK-PR.md",
    "RUNBOOK.md",
    "QUALITY-REPORT.md",
    "QUALITY_REPORT.md",
}


def _emit(obj: dict[str, Any]) -> int:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


def _log_err(msg: str) -> None:
    sys.stderr.write(f"[sh-post-write-check] {msg}\n")
    sys.stderr.flush()


def _extract_path(payload: dict[str, Any]) -> str | None:
    sources: list[dict[str, Any]] = []
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict) and isinstance(tool_call.get("args"), dict):
        sources.append(tool_call["args"])
    tool_input = payload.get("toolInput")
    if isinstance(tool_input, dict):
        sources.append(tool_input)

    for src in sources:
        for key in ("Path", "path", "TargetFile", "targetFile", "file_path"):
            val = src.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return None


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


def _resolve_target(raw_path: str, cwd: str | None, workspace_root: Path) -> tuple[str | None, Path]:
    p = Path(raw_path)
    if not p.is_absolute():
        base = Path(cwd) if cwd else workspace_root
        p = (base / p).resolve()
    else:
        p = p.resolve()
    try:
        rel = p.relative_to(workspace_root.resolve()).as_posix()
    except ValueError:
        rel = None
    return rel, p


def _is_handoff_artifact(rel_path: str | None, abs_path: Path) -> bool:
    if abs_path.suffix.lower() != ".md":
        return False

    name = abs_path.name
    if name == "TASK-PR.md":
        return True

    if rel_path:
        norm = rel_path
        while norm.startswith("./"):
            norm = norm[2:]
        if norm.startswith("knowledge/documents/"):
            return True

    # ACID handoff artifacts inside any docs/ folder (e.g. projects/<slug>/docs/ADR.md)
    parts_lower = [part.lower() for part in abs_path.parts]
    if "docs" in parts_lower and name in HANDOFF_DOC_FILENAMES:
        return True

    return False


def handle(payload: dict[str, Any]) -> dict[str, Any]:
    if payload.get("error"):
        return {}

    raw_path = _extract_path(payload)
    if not raw_path:
        return {}

    workspace_root = _resolve_workspace_root(payload)
    cwd = payload.get("cwd") if isinstance(payload.get("cwd"), str) else None
    rel_path, abs_path = _resolve_target(raw_path, cwd, workspace_root)

    if not _is_handoff_artifact(rel_path, abs_path):
        return {}

    if not abs_path.exists():
        _log_err(f"Arquivo alvo não encontrado em disco: {abs_path}")
        return {}

    if not VALIDATOR_SCRIPT.exists():
        _log_err(f"Validador ausente: {VALIDATOR_SCRIPT}")
        return {}

    proc = subprocess.run(
        ["node", str(VALIDATOR_SCRIPT), str(abs_path)],
        cwd=str(workspace_root),
        capture_output=True,
        text=True,
        timeout=8,
        check=False,
    )

    if proc.returncode == 0:
        return {}

    details = (proc.stderr or proc.stdout or "").strip()
    display_path = rel_path or str(abs_path)
    msg = (
        f"[sh-post-write-check] O arquivo '{display_path}' foi escrito em disco, "
        f"porém REPROVOU na validação ACID ({VALIDATOR_SCRIPT.name}) "
        f"e deve ser corrigido antes do handoff.\n{details}"
    ).strip()
    return {"overwriteResult": msg}


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return _emit({})
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            _log_err("Payload stdin não é objeto JSON.")
            return _emit({})
        return _emit(handle(payload))
    except Exception as exc:
        _log_err(f"Exceção interna: {exc}")
        return _emit({})


if __name__ == "__main__":
    sys.exit(main())
