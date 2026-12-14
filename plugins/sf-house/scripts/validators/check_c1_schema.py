"""Validator c1 (Hard Blocker): Strict Input/Output Schema Validation.

Checks:
- Telemetry YAML declares c1_strict_schema_validation (enabled, strict validator, parse_retry_max 1..2, fallback).
- Plugin YAMLs declare strict_io_schema_required: true and input/output schema refs on all actions.
- Graph YAMLs declare input_contract and output_contract on every cognitive node.
- Optional code-dir scan for JSON Schemas missing additionalProperties: false,
  Pydantic BaseModel missing extra="forbid", or Zod z.object missing .strict().
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import re
import sys

from common import Finding, GateResult, discover_contracts, load_json_file, load_yaml_file

ALLOWED_VALIDATORS = {"pydantic_forbid", "zod_strict", "json_schema"}
PYDANTIC_MODEL_RE = re.compile(r"class\s+(\w+)\s*\([^)]*BaseModel[^)]*\)\s*:")
ZOD_OBJECT_RE = re.compile(r"z\.object\s*\(")


def _scan_code_schemas(code_dir: Path, findings: list[Finding]) -> int:
    checked = 0
    for path in sorted(code_dir.rglob("*.json")):
        if "node_modules" in path.parts or ".git" in path.parts:
            continue
        if "schema" not in path.name.lower() and "schemas" not in [p.lower() for p in path.parts]:
            continue
        checked += 1
        data, err = load_json_file(path)
        if err or data is None:
            findings.append(Finding("c1", "BLOCKER", str(path), "c1.json_schema_parse", err or "JSON inválido"))
            continue
        if data.get("type") == "object" and data.get("additionalProperties") is not False:
            findings.append(
                Finding(
                    "c1",
                    "BLOCKER",
                    str(path),
                    "c1.json_schema_strict",
                    "JSON Schema de objeto deve definir 'additionalProperties': false.",
                )
            )

    for path in sorted(code_dir.rglob("*.py")):
        if any(p in path.parts for p in (".venv", "venv", "__pycache__", ".git")):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "BaseModel" not in text:
            continue
        checked += 1
        if PYDANTIC_MODEL_RE.search(text) and 'extra="forbid"' not in text and "extra='forbid'" not in text:
            findings.append(
                Finding(
                    "c1",
                    "BLOCKER",
                    str(path),
                    "c1.pydantic_forbid",
                    "Modelo Pydantic detectado sem ConfigDict(extra='forbid').",
                )
            )

    for ext in ("*.ts", "*.tsx"):
        for path in sorted(code_dir.rglob(ext)):
            if "node_modules" in path.parts or ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if not ZOD_OBJECT_RE.search(text):
                continue
            checked += 1
            if ".strict()" not in text:
                findings.append(
                    Finding(
                        "c1",
                        "BLOCKER",
                        str(path),
                        "c1.zod_strict",
                        "Schema z.object(...) detectado sem .strict().",
                    )
                )
    return checked


def validate_c1(agents_dir: Path, code_dir: Path | None = None) -> GateResult:
    findings: list[Finding] = []
    contracts = discover_contracts(agents_dir)
    checked = 0

    for path in contracts["telemetry"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("c1", "BLOCKER", str(path), "c1.yaml_parse", err or "YAML inválido"))
            continue
        hb = data.get("hard_blockers_v1") or {}
        c1 = hb.get("c1_strict_schema_validation")
        if not isinstance(c1, dict):
            findings.append(
                Finding("c1", "BLOCKER", str(path), "c1.missing_block", "Bloco hard_blockers_v1.c1_strict_schema_validation ausente.")
            )
            continue
        if c1.get("enabled") is not True:
            findings.append(Finding("c1", "BLOCKER", str(path), "c1.disabled", "c1_strict_schema_validation.enabled deve ser true."))
        if c1.get("validator") not in ALLOWED_VALIDATORS:
            findings.append(
                Finding(
                    "c1",
                    "BLOCKER",
                    str(path),
                    "c1.invalid_validator",
                    f"validator deve ser um de {sorted(ALLOWED_VALIDATORS)}, recebido: {c1.get('validator')!r}.",
                )
            )
        retry_max = c1.get("parse_retry_max")
        if not isinstance(retry_max, int) or not (1 <= retry_max <= 2):
            findings.append(
                Finding("c1", "BLOCKER", str(path), "c1.parse_retry_max", "parse_retry_max (c2) deve ser inteiro entre 1 e 2.")
            )
        if not c1.get("deterministic_fallback"):
            findings.append(
                Finding("c1", "BLOCKER", str(path), "c1.fallback_missing", "deterministic_fallback (c2) é obrigatório.")
            )

    for path in contracts["plugins"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("c1", "BLOCKER", str(path), "c1.yaml_parse", err or "YAML inválido"))
            continue
        sec = data.get("security_and_rbac") or {}
        if sec.get("strict_io_schema_required") is not True:
            findings.append(
                Finding("c1", "BLOCKER", str(path), "c1.plugin_strict_flag", "security_and_rbac.strict_io_schema_required deve ser true.")
            )
        actions = (data.get("capabilities_and_io") or {}).get("actions") or []
        for idx, action in enumerate(actions):
            name = action.get("name", f"index_{idx}")
            if not action.get("input_schema_ref") or not action.get("output_schema_ref"):
                findings.append(
                    Finding(
                        "c1",
                        "BLOCKER",
                        str(path),
                        "c1.plugin_action_schemas",
                        f"Ação '{name}' deve declarar input_schema_ref e output_schema_ref.",
                    )
                )

    for path in contracts["graphs"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("c1", "BLOCKER", str(path), "c1.yaml_parse", err or "YAML inválido"))
            continue
        for node in data.get("nodes") or []:
            if node.get("type") == "cognitive":
                nid = node.get("id", "<sem-id>")
                if not node.get("input_contract") or not node.get("output_contract"):
                    findings.append(
                        Finding(
                            "c1",
                            "BLOCKER",
                            str(path),
                            "c1.graph_node_contracts",
                            f"Nó cognitivo '{nid}' deve declarar input_contract e output_contract.",
                        )
                    )

    if code_dir and code_dir.exists():
        checked += _scan_code_schemas(code_dir, findings)

    return GateResult(gate="c1", is_hard_blocker=True, passed=len(findings) == 0, checked_files=checked, findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador c1: validação rígida de esquema na entrada/saída.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    parser.add_argument("--code-dir", type=Path, default=None)
    args = parser.parse_args()
    result = validate_c1(args.agents_dir, args.code_dir)
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())

