"""Validator v1 (Hard Blocker): Exact Model Version Pinning.

Checks:
- Forbids floating model aliases (-latest, :latest, auto, default, unpinned base names).
- Telemetry YAML declares v1_model_version_pinning with allow_floating_aliases: false,
  pinned_llm_snapshot, pinned_embedding_snapshot, and vector_index_version (v3).
- Graph YAMLs declare state_and_contracts.pinned_model_snapshot with a pinned snapshot.
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import re
import sys

from common import Finding, GateResult, discover_contracts, load_yaml_file

FLOATING_PATTERNS = [
    re.compile(r"(^|[-_:@/])latest($|[-_:@/])", re.IGNORECASE),
    re.compile(r"^(auto|default|current|stable|nightly)$", re.IGNORECASE),
]

# Requires at least one version/date/revision token (e.g., -001, -2025-05-14, -v1, -004, @20250101)
PINNED_SUFFIX_RE = re.compile(r"([-_:@.]\d{3,8}|[-_:@.]\d{4}-\d{2}-\d{2}|[-_:@]v\d+(\.\d+)*)$", re.IGNORECASE)


def is_model_pinned(model_id: str) -> tuple[bool, str]:
    if not isinstance(model_id, str) or not model_id.strip():
        return False, "Snapshot de modelo vazio ou ausente."
    cleaned = model_id.strip()
    for pat in FLOATING_PATTERNS:
        if pat.search(cleaned):
            return False, f"Alias flutuante proibido em produção: '{cleaned}'."
    if not PINNED_SUFFIX_RE.search(cleaned):
        return (
            False,
            f"Modelo '{cleaned}' sem sufixo de snapshot/revisão fixo (ex.: -001, -2025-05-14, -v1).",
        )
    return True, "ok"


def validate_v1(agents_dir: Path) -> GateResult:
    findings: list[Finding] = []
    contracts = discover_contracts(agents_dir)
    checked = 0

    for path in contracts["telemetry"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("v1", "BLOCKER", str(path), "v1.yaml_parse", err or "YAML inválido"))
            continue
        hb = data.get("hard_blockers_v1") or {}
        v1 = hb.get("v1_model_version_pinning")
        if not isinstance(v1, dict):
            findings.append(
                Finding("v1", "BLOCKER", str(path), "v1.missing_block", "Bloco hard_blockers_v1.v1_model_version_pinning ausente.")
            )
            continue
        if v1.get("allow_floating_aliases") is not False:
            findings.append(
                Finding("v1", "BLOCKER", str(path), "v1.floating_allowed", "allow_floating_aliases deve ser explicitamente false.")
            )
        for field_name in ("pinned_llm_snapshot", "pinned_embedding_snapshot"):
            ok, msg = is_model_pinned(v1.get(field_name, ""))
            if not ok:
                findings.append(Finding("v1", "BLOCKER", str(path), f"v1.{field_name}", msg))
        if not v1.get("vector_index_version"):
            findings.append(
                Finding(
                    "v1",
                    "BLOCKER",
                    str(path),
                    "v1.vector_index_version",
                    "vector_index_version (v3) deve estar acoplado ao modelo de embedding.",
                )
            )

    for path in contracts["graphs"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("v1", "BLOCKER", str(path), "v1.yaml_parse", err or "YAML inválido"))
            continue
        sc = data.get("state_and_contracts") or {}
        ok, msg = is_model_pinned(sc.get("pinned_model_snapshot", ""))
        if not ok:
            findings.append(
                Finding("v1", "BLOCKER", str(path), "v1.graph_pinned_model", f"state_and_contracts.pinned_model_snapshot: {msg}")
            )
        for node in data.get("nodes") or []:
            if "model_snapshot" in node:
                ok_n, msg_n = is_model_pinned(node.get("model_snapshot", ""))
                if not ok_n:
                    nid = node.get("id", "<sem-id>")
                    findings.append(Finding("v1", "BLOCKER", str(path), "v1.node_pinned_model", f"Nó '{nid}': {msg_n}"))

    return GateResult(gate="v1", is_hard_blocker=True, passed=len(findings) == 0, checked_files=checked, findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador v1: version pinning de modelos de LLM e embedding.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    args = parser.parse_args()
    result = validate_v1(args.agents_dir)
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())

