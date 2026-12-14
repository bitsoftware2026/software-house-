"""Unified Pre-Production Gate Runner (c1, v1, f1, f2, v2).

Executes the deterministic pre-production gates defined in `.agents/telemetry/SCHEMA.md`
and returns exit code 0 (APPROVED) or 1 (END_REJECTED).
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import argparse
import json
import sys

# Ensure sibling imports work regardless of current working directory
sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_c1_schema import validate_c1
from check_f1_limits import validate_f1
from check_f2_isolation import validate_f2
from check_v1_pinning import validate_v1
from check_v2_versioning import validate_v2

ALL_GATES = ("c1", "v1", "f1", "f2", "v2")


def run_gates(
    agents_dir: Path,
    code_dir: Path | None = None,
    selected_gates: tuple[str, ...] = ALL_GATES,
    check_git: bool = True,
) -> dict:
    results = []
    for gate in selected_gates:
        if gate == "c1":
            results.append(validate_c1(agents_dir, code_dir))
        elif gate == "v1":
            results.append(validate_v1(agents_dir))
        elif gate == "f1":
            results.append(validate_f1(agents_dir))
        elif gate == "f2":
            results.append(validate_f2(agents_dir, code_dir))
        elif gate == "v2":
            results.append(validate_v2(agents_dir, check_git=check_git))
        else:
            raise ValueError(f"Gate desconhecido: {gate}")

    hard_blockers_failed = [r.gate for r in results if r.is_hard_blocker and not r.passed]
    all_passed = all(r.passed for r in results)

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "decision": "APPROVED" if all_passed else "END_REJECTED",
        "hard_blockers_failed": hard_blockers_failed,
        "gates": [r.to_dict() for r in results],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Control Plane: Runner determinístico dos gates c1, v1, f1, f2 e v2.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    parser.add_argument("--code-dir", type=Path, default=None, help="Diretório opcional de código/SQL para varredura estática (c1/f2).")
    parser.add_argument("--gates", type=str, default=",".join(ALL_GATES), help="Lista separada por vírgula (ex.: c1,v1,f1,f2,v2).")
    parser.add_argument("--no-git", action="store_true", help="Desabilita verificação Git no gate v2.")
    args = parser.parse_args()

    selected = tuple(g.strip() for g in args.gates.split(",") if g.strip())
    report = run_gates(args.agents_dir, args.code_dir, selected_gates=selected, check_git=not args.no_git)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["decision"] == "APPROVED" else 1


if __name__ == "__main__":
    sys.exit(main())

