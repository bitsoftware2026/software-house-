#!/usr/bin/env python3
"""Antigravity PreToolUse hook: Software House safety & isolation guard.

Contract (strict protojson on stdout):
- Reads a single JSON payload from stdin.
- Writes EXACTLY ONE JSON object to stdout:
    {"decision": "allow"}
  or
    {"decision": "deny", "reason": "..."}
- Always exits 0; all diagnostics/errors go exclusively to stderr.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys
from typing import Any

BUNDLE_SCRIPTS_DIR = Path(__file__).resolve().parents[1]
FALLBACK_REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATORS_DIR = BUNDLE_SCRIPTS_DIR / "validators"
if str(VALIDATORS_DIR) not in sys.path:
    sys.path.insert(0, str(VALIDATORS_DIR))

PROTECTED_EXACT = {".agents/hooks.json"}
PROTECTED_PREFIXES = ("evals/software-house",)

CREATE_TABLE_RE = re.compile(
    r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z0-9_.\"]+)",
    re.IGNORECASE,
)
RLS_ENABLE_RE = re.compile(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", re.IGNORECASE)
VECTOR_OP_RE = re.compile(r"(<->|<=>|<#>|cosine_distance|l2_distance)", re.IGNORECASE)

# Shell command patterns that mutate/delete files
MUTATING_CMD_RE = re.compile(
    r"(?:^|[;&|]\s*|\s)(?:rm|mv|cp|tee|touch|truncate|chmod|chown|sed\s+-i|perl\s+-i|python3?\s+-c|git\s+(?:rm|mv|checkout|restore|reset))(?:\s|$)"
    r"|(?:>>?|\|\s*tee\b)",
    re.IGNORECASE,
)


def _emit(decision: str, reason: str | None = None) -> int:
    out: dict[str, Any] = {"decision": decision}
    if reason:
        out["reason"] = reason
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


def _log_err(msg: str) -> None:
    sys.stderr.write(f"[sh-pre-tool-guard] {msg}\n")
    sys.stderr.flush()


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


def _normalize_rel_path(
    raw_path: str, cwd: str | None, workspace_root: Path
) -> tuple[str | None, Path | None]:
    if not raw_path or not isinstance(raw_path, str):
        return None, None
    p = Path(raw_path)
    if not p.is_absolute():
        base = Path(cwd) if cwd else workspace_root
        p = (base / p).resolve()
    else:
        p = p.resolve()
    try:
        rel = p.relative_to(workspace_root.resolve()).as_posix()
        return rel, p
    except ValueError:
        return None, p


def _is_protected_rel_path(rel_path: str | None) -> bool:
    if not rel_path:
        return False
    norm = rel_path
    while norm.startswith("./"):
        norm = norm[2:]
    if norm in PROTECTED_EXACT:
        return True
    for prefix in PROTECTED_PREFIXES:
        if norm == prefix or norm.startswith(prefix + "/"):
            return True
    return False


def _command_touches_protected(command_line: str) -> str | None:
    if not command_line:
        return None
    normalized = command_line.replace("\\", "/")
    targets = [
        ".agents/hooks.json",
        "evals/software-house",
    ]
    matched = [t for t in targets if t in normalized]
    if not matched:
        return None
    if MUTATING_CMD_RE.search(normalized):
        return matched[0]
    return None


def _extract_args(payload: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        name = str(tool_call.get("name") or "")
        args = tool_call.get("args")
        if isinstance(args, dict):
            return name, args
        return name, {}
    name = str(payload.get("toolName") or "")
    tool_input = payload.get("toolInput")
    return name, tool_input if isinstance(tool_input, dict) else {}


def _extract_path_arg(args: dict[str, Any]) -> str | None:
    for key in ("Path", "path", "TargetFile", "targetFile", "file_path"):
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return None


def _reconstruct_sql_content(tool_name: str, args: dict[str, Any], abs_path: Path | None) -> str | None:
    if tool_name == "write_file":
        content = args.get("Content") if "Content" in args else args.get("content")
        if not isinstance(content, str):
            return None
        if args.get("Append") and abs_path and abs_path.exists():
            try:
                existing = abs_path.read_text(encoding="utf-8", errors="ignore")
                return existing + content
            except OSError:
                return content
        return content

    if tool_name == "edit_file":
        existing = ""
        if abs_path and abs_path.exists():
            try:
                existing = abs_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                existing = ""

        edits = args.get("Edits")
        if isinstance(edits, list) and edits:
            result = existing
            for item in edits:
                if not isinstance(item, dict):
                    continue
                target = item.get("Target")
                replacement = item.get("Replacement")
                if isinstance(target, str) and isinstance(replacement, str):
                    if target in result:
                        result = result.replace(target, replacement)
                    else:
                        result = result + "\n" + replacement
            return result

        target = args.get("Target")
        replacement = args.get("Replacement")
        if isinstance(target, str) and isinstance(replacement, str):
            if existing and target in existing:
                return existing.replace(target, replacement)
            return existing + ("\n" if existing else "") + replacement
        return None

    return None


def _check_sql_isolation_text(sql_text: str, rel_label: str) -> str | None:
    lower = sql_text.lower()
    if CREATE_TABLE_RE.search(sql_text):
        if "tenant_id" not in lower:
            return (
                f"Bloqueado por f2 (ADR-003): migration SQL '{rel_label}' cria tabela "
                "sem coluna obrigatória 'tenant_id'."
            )
        if not RLS_ENABLE_RE.search(sql_text):
            return (
                f"Bloqueado por f2 (ADR-003): migration SQL '{rel_label}' cria tabela "
                "sem 'ENABLE ROW LEVEL SECURITY'."
            )
    if VECTOR_OP_RE.search(sql_text) and "tenant_id" not in lower:
        return (
            f"Bloqueado por f2 (ADR-003): consulta vetorial em '{rel_label}' "
            "sem filtro explícito por 'tenant_id'."
        )
    return None


def _run_agents_f1_f2_check(workspace_root: Path) -> str | None:
    from check_f1_limits import validate_f1
    from check_f2_isolation import validate_f2

    override = os.environ.get("SH_PRE_TOOL_AGENTS_DIR")
    agents_dir = Path(override) if override else (workspace_root / ".agents")
    if not agents_dir.exists():
        return None

    f1_res = validate_f1(agents_dir)
    if not f1_res.passed:
        first = f1_res.findings[0] if f1_res.findings else None
        detail = f"{first.rule}: {first.message}" if first else "falha no validador f1"
        return f"Bloqueado por f1 (limites/orçamento): {detail}"

    f2_res = validate_f2(agents_dir)
    if not f2_res.passed:
        first = f2_res.findings[0] if f2_res.findings else None
        detail = f"{first.rule}: {first.message}" if first else "falha no validador f2"
        return f"Bloqueado por f2 (isolamento): {detail}"

    return None


def handle(payload: dict[str, Any]) -> tuple[str, str | None]:
    tool_name, args = _extract_args(payload)
    workspace_root = _resolve_workspace_root(payload)
    cwd = payload.get("cwd") if isinstance(payload.get("cwd"), str) else None

    if tool_name == "run_command":
        cmd = args.get("CommandLine") or args.get("command") or ""
        if isinstance(cmd, str):
            hit = _command_touches_protected(cmd)
            if hit:
                return (
                    "deny",
                    f"Acesso negado: comando tenta modificar recurso protegido '{hit}'.",
                )
        return "allow", None

    if tool_name in ("write_file", "edit_file"):
        raw_path = _extract_path_arg(args)
        rel_path, abs_path = _normalize_rel_path(raw_path or "", cwd, workspace_root)

        if _is_protected_rel_path(rel_path):
            return (
                "deny",
                f"Edição não autorizada em recurso protegido da Software House: '{rel_path}'.",
            )

        # Check SQL isolation (f2) on reconstructed resulting content
        if abs_path is not None and abs_path.suffix.lower() == ".sql":
            resulting_sql = _reconstruct_sql_content(tool_name, args, abs_path)
            if resulting_sql is not None:
                sql_err = _check_sql_isolation_text(resulting_sql, rel_path or str(abs_path))
                if sql_err:
                    return "deny", sql_err

        # Run lightweight f1/f2 contract validation only when target touches .agents/
        if rel_path and (rel_path == ".agents" or rel_path.startswith(".agents/")):
            contract_err = _run_agents_f1_f2_check(workspace_root)
            if contract_err:
                return "deny", contract_err

    return "allow", None


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return _emit("allow")
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            _log_err("Payload stdin não é objeto JSON; liberando (fail-open).")
            return _emit("allow")
        decision, reason = handle(payload)
        return _emit(decision, reason)
    except Exception as exc:
        _log_err(f"Exceção interna: {exc}")
        return _emit("allow")


if __name__ == "__main__":
    sys.exit(main())
