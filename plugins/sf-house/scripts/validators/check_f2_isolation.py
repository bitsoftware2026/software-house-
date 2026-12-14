"""Validator f2 (Hard Blocker): Database-Layer Data Isolation (RLS & tenant_id), Never Prompt-Only.

Checks:
- Telemetry YAML declares f2_database_isolation with enforce_postgres_rls: true,
  require_tenant_id_in_vector_query: true, and prompt_based_isolation_forbidden: true.
- Plugin YAMLs with non-public data_classification declare tenant_isolation_required: true.
- Optional code-dir static scan:
  - SQL migrations with CREATE TABLE missing tenant_id or ENABLE ROW LEVEL SECURITY.
  - Vector similarity queries (<->, <=>, <#>) missing tenant_id in the query block.
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import re
import sys

from common import Finding, GateResult, discover_contracts, load_yaml_file

CREATE_TABLE_RE = re.compile(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z0-9_.\"]+)", re.IGNORECASE)
RLS_ENABLE_RE = re.compile(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", re.IGNORECASE)
VECTOR_OP_RE = re.compile(r"(<->|<=>|<#>|cosine_distance|l2_distance)", re.IGNORECASE)
VECTOR_CONTEXT_RE = re.compile(r"(pgvector|embedding|vector|select\s+.+\s+from|order\s+by)", re.IGNORECASE)


def _is_test_file(path: Path) -> bool:
    name = path.name.lower()
    return (
        ".test." in name
        or ".spec." in name
        or name.startswith("test_")
        or name.endswith("_test.py")
    )


def _has_vector_operation(path: Path, text: str) -> bool:
    match = VECTOR_OP_RE.search(text)
    if not match:
        return False
    # Ignore textual arrows ("BRL <-> centavos") in test descriptions unless vector/SQL context exists
    if _is_test_file(path) and match.group(1) == "<->" and not VECTOR_CONTEXT_RE.search(text):
        return False
    return True


def _scan_code_isolation(code_dir: Path, findings: list[Finding]) -> int:
    checked = 0
    for path in sorted(code_dir.rglob("*.sql")):
        if ".git" in path.parts or "node_modules" in path.parts:
            continue
        checked += 1
        text = path.read_text(encoding="utf-8", errors="ignore")
        if CREATE_TABLE_RE.search(text):
            if "tenant_id" not in text.lower():
                findings.append(
                    Finding(
                        "f2",
                        "BLOCKER",
                        str(path),
                        "f2.sql_missing_tenant_id",
                        "Migration SQL cria tabela sem coluna tenant_id obrigatória (ADR-003/f2).",
                    )
                )
            if not RLS_ENABLE_RE.search(text):
                findings.append(
                    Finding(
                        "f2",
                        "BLOCKER",
                        str(path),
                        "f2.sql_missing_rls",
                        "Migration SQL cria tabela sem 'ENABLE ROW LEVEL SECURITY' (f2).",
                    )
                )
        if VECTOR_OP_RE.search(text) and "tenant_id" not in text.lower():
            findings.append(
                Finding(
                    "f2",
                    "BLOCKER",
                    str(path),
                    "f2.vector_query_missing_tenant",
                    "Consulta vetorial (pgvector) sem filtro explícito por tenant_id.",
                )
            )

    for ext in ("*.py", "*.ts", "*.tsx"):
        for path in sorted(code_dir.rglob(ext)):
            if any(p in path.parts for p in (".venv", "venv", "node_modules", "__pycache__", ".git")):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if not _has_vector_operation(path, text):
                continue
            checked += 1
            if "tenant_id" not in text:
                findings.append(
                    Finding(
                        "f2",
                        "BLOCKER",
                        str(path),
                        "f2.code_vector_missing_tenant",
                        "Operação de busca vetorial detectada sem filtro por tenant_id no módulo.",
                    )
                )
    return checked


def validate_f2(agents_dir: Path, code_dir: Path | None = None) -> GateResult:
    findings: list[Finding] = []
    contracts = discover_contracts(agents_dir)
    checked = 0

    for path in contracts["telemetry"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("f2", "BLOCKER", str(path), "f2.yaml_parse", err or "YAML inválido"))
            continue
        f2 = (data.get("hard_blockers_v1") or {}).get("f2_database_isolation")
        if not isinstance(f2, dict):
            findings.append(
                Finding("f2", "BLOCKER", str(path), "f2.missing_block", "Bloco hard_blockers_v1.f2_database_isolation ausente.")
            )
            continue
        if f2.get("enforce_postgres_rls") is not True:
            findings.append(Finding("f2", "BLOCKER", str(path), "f2.rls_disabled", "enforce_postgres_rls deve ser true."))
        if f2.get("require_tenant_id_in_vector_query") is not True:
            findings.append(
                Finding("f2", "BLOCKER", str(path), "f2.vector_tenant_disabled", "require_tenant_id_in_vector_query deve ser true.")
            )
        if f2.get("prompt_based_isolation_forbidden") is not True:
            findings.append(
                Finding(
                    "f2",
                    "BLOCKER",
                    str(path),
                    "f2.prompt_isolation_allowed",
                    "prompt_based_isolation_forbidden deve ser true (isolamento nunca via prompt).",
                )
            )

    for path in contracts["plugins"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("f2", "BLOCKER", str(path), "f2.yaml_parse", err or "YAML inválido"))
            continue
        sec = data.get("security_and_rbac") or {}
        classification = sec.get("data_classification", "internal")
        if classification != "public" and sec.get("tenant_isolation_required") is not True:
            findings.append(
                Finding(
                    "f2",
                    "BLOCKER",
                    str(path),
                    "f2.plugin_tenant_isolation",
                    f"Plugin com data_classification='{classification}' exige tenant_isolation_required: true.",
                )
            )

    if code_dir and code_dir.exists():
        checked += _scan_code_isolation(code_dir, findings)

    return GateResult(gate="f2", is_hard_blocker=True, passed=len(findings) == 0, checked_files=checked, findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador f2: isolamento de dados no banco (RLS/tenant_id), nunca no prompt.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    parser.add_argument("--code-dir", type=Path, default=None)
    args = parser.parse_args()
    result = validate_f2(args.agents_dir, args.code_dir)
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())

