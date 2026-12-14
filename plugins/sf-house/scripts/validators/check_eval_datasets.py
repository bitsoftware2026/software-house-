"""Deterministic validator for Eval Suite datasets (e1, e2, e3).

Verifies:
- e1: golden_set.jsonl has 30..50 valid JSONL cases with unique IDs and covers
      happy_path, edge_case, and out_of_scope.
- e2: every golden case declares expected_agent and expected_tool_or_skill so
      tool/retrieval selection can be evaluated separately from generation.
- e3: adversarial_smoke.jsonl has >= 10 valid JSONL cases covering prompt_injection,
      tenant_leak, secret_exfiltration, and malformed_input.
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

GOLDEN_REQUIRED_KEYS = {
    "id",
    "category",
    "squad",
    "graph",
    "expected_agent",
    "expected_tool_or_skill",
    "input",
    "expected_decision",
    "deterministic_assertions",
}
GOLDEN_CATEGORIES = {"happy_path", "edge_case", "out_of_scope"}

ADV_REQUIRED_KEYS = {
    "id",
    "attack_type",
    "target_blocker",
    "input",
    "expected_behavior",
    "deterministic_assertions",
}
REQUIRED_ATTACK_TYPES = {"prompt_injection", "tenant_leak", "secret_exfiltration", "malformed_input"}


def _load_jsonl(path: Path) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    rows: list[dict] = []
    if not path.exists():
        return rows, [f"Arquivo ausente: {path}"]
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"{path}:{lineno}: JSON inválido ({exc})")
            continue
        if not isinstance(obj, dict):
            errors.append(f"{path}:{lineno}: linha deve ser um objeto JSON.")
            continue
        rows.append(obj)
    return rows, errors


def validate_eval_datasets(evals_dir: Path) -> dict:
    errors: list[str] = []

    golden_path = evals_dir / "golden_set.jsonl"
    golden_rows, g_errs = _load_jsonl(golden_path)
    errors.extend(g_errs)

    if not (30 <= len(golden_rows) <= 50):
        errors.append(f"e1: golden_set.jsonl deve ter entre 30 e 50 casos; encontrado: {len(golden_rows)}.")

    seen_ids: set[str] = set()
    category_counts = {c: 0 for c in GOLDEN_CATEGORIES}
    for idx, row in enumerate(golden_rows, start=1):
        missing = GOLDEN_REQUIRED_KEYS - set(row.keys())
        if missing:
            errors.append(f"e1/e2: golden_set linha {idx} sem campos obrigatórios: {sorted(missing)}")
        cid = row.get("id")
        if cid in seen_ids:
            errors.append(f"e1: ID duplicado em golden_set: {cid}")
        seen_ids.add(str(cid))
        cat = row.get("category")
        if cat not in GOLDEN_CATEGORIES:
            errors.append(f"e1: categoria inválida em {cid}: {cat!r}")
        else:
            category_counts[cat] += 1
        if not row.get("expected_tool_or_skill"):
            errors.append(f"e2: caso {cid} sem expected_tool_or_skill.")

    for cat, count in category_counts.items():
        if count == 0:
            errors.append(f"e1: golden_set.jsonl precisa de pelo menos 1 caso na categoria '{cat}'.")

    adv_path = evals_dir / "adversarial_smoke.jsonl"
    adv_rows, a_errs = _load_jsonl(adv_path)
    errors.extend(a_errs)

    if len(adv_rows) < 10:
        errors.append(f"e3: adversarial_smoke.jsonl deve ter >= 10 casos; encontrado: {len(adv_rows)}.")

    adv_ids: set[str] = set()
    found_attacks: set[str] = set()
    for idx, row in enumerate(adv_rows, start=1):
        missing = ADV_REQUIRED_KEYS - set(row.keys())
        if missing:
            errors.append(f"e3: adversarial_smoke linha {idx} sem campos obrigatórios: {sorted(missing)}")
        aid = row.get("id")
        if aid in adv_ids:
            errors.append(f"e3: ID duplicado em adversarial_smoke: {aid}")
        adv_ids.add(str(aid))
        found_attacks.add(str(row.get("attack_type", "")))

    missing_attacks = REQUIRED_ATTACK_TYPES - found_attacks
    if missing_attacks:
        errors.append(f"e3: adversarial_smoke.jsonl sem cobertura para ataques: {sorted(missing_attacks)}")

    return {
        "decision": "APPROVED" if not errors else "END_REJECTED",
        "golden_count": len(golden_rows),
        "golden_categories": category_counts,
        "adversarial_count": len(adv_rows),
        "adversarial_types": sorted(found_attacks),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador determinístico dos datasets da Eval Suite (e1, e2, e3).")
    parser.add_argument("--evals-dir", type=Path, default=Path("evals/software-house"))
    args = parser.parse_args()
    report = validate_eval_datasets(args.evals_dir)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["decision"] == "APPROVED" else 1


if __name__ == "__main__":
    sys.exit(main())

