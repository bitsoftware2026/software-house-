"""Control Plane Deterministic Phase/Node Runner.

Enforces real proof of delivery before any task/phase can be considered DONE:
1. RBAC Diff Gate: changed files must match the agent's write_territory in squad YAML.
2. Real Coverage Gate: parses coverage-summary.json (Vitest/Jest) and enforces >= 95%.
3. Pre-Production Blockers Gate: runs c1, v1, f1, f2, v2 (run_preprod_gates.py).
4. Eval Suite Gate: runs e1, e2, e3 (check_eval_datasets.py).
5. Immutable Evidence Receipt: appends structured JSONL record to audit_log.jsonl.
"""

from __future__ import annotations

from datetime import datetime, timezone
from fnmatch import fnmatch
from pathlib import Path
import argparse
import json
import subprocess
import sys
import uuid
import yaml

VALIDATORS_DIR = Path(__file__).resolve().parent / "validators"
sys.path.insert(0, str(VALIDATORS_DIR))

from check_eval_datasets import validate_eval_datasets
from run_preprod_gates import run_gates


def _load_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"YAML inválido em {path}")
    return data


def _git_changed_files(repo_root: Path) -> list[str]:
    proc = subprocess.run(
        ["git", "diff", "--name-only", "HEAD"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def _match_territory(file_path: str, patterns: list[str]) -> bool:
    norm = file_path.replace("\\", "/").lstrip("./")
    for pat in patterns:
        p = pat.replace("\\", "/").lstrip("./")
        if fnmatch(norm, p):
            return True
        # Handle directory prefix globs like "frontend/**" matching nested paths
        if p.endswith("/**"):
            prefix = p[:-3]
            if norm == prefix or norm.startswith(prefix + "/") or ("/" + prefix + "/") in ("/" + norm):
                return True
        if norm.endswith("/" + p) or norm == p:
            return True
    return False


def check_rbac_diff(squad_yaml_path: Path, agent_handle: str, changed_files: list[str]) -> dict:
    squad = _load_yaml(squad_yaml_path)
    members = (squad.get("roster_and_rbac") or {}).get("members") or []
    territory: list[str] | None = None
    for m in members:
        if m.get("handle") == agent_handle:
            territory = list(m.get("write_territory") or [])
            break
    if territory is None:
        return {
            "passed": False,
            "agent": agent_handle,
            "territory": [],
            "violations": [f"Agente '{agent_handle}' não encontrado em {squad_yaml_path}."],
        }
    violations = [f for f in changed_files if not _match_territory(f, territory)]
    return {
        "passed": len(violations) == 0,
        "agent": agent_handle,
        "territory": territory,
        "checked_files": len(changed_files),
        "violations": violations,
    }


def check_coverage_summary(summary_path: Path, min_pct: float = 95.0) -> dict:
    if not summary_path.exists():
        return {"passed": False, "error": f"Arquivo de cobertura ausente: {summary_path}", "metrics": {}}
    data = json.loads(summary_path.read_text(encoding="utf-8"))
    total = data.get("total") or {}
    metrics: dict[str, float] = {}
    failed: list[str] = []
    for key in ("lines", "statements", "functions", "branches"):
        pct = float((total.get(key) or {}).get("pct", 0.0))
        metrics[key] = pct
        if pct < min_pct:
            failed.append(f"{key}={pct:.2f}% < {min_pct:.2f}%")
    return {"passed": len(failed) == 0, "min_pct": min_pct, "metrics": metrics, "failed": failed}


def execute_phase_gate(
    *,
    graph_path: Path,
    node_id: str,
    agents_dir: Path,
    evals_dir: Path,
    audit_log_path: Path,
    code_dir: Path | None = None,
    squad_path: Path | None = None,
    agent_handle: str | None = None,
    changed_files: list[str] | None = None,
    coverage_summary_path: Path | None = None,
    min_coverage_pct: float = 95.0,
    check_git: bool = True,
) -> dict:
    graph = _load_yaml(graph_path)
    graph_id = (graph.get("graph_metadata") or {}).get("id", graph_path.stem)
    nodes = {n.get("id"): n for n in (graph.get("nodes") or [])}
    if node_id not in nodes:
        raise ValueError(f"Nó '{node_id}' não encontrado no grafo '{graph_id}'.")

    run_id = f"run_{uuid.uuid4().hex[:12]}"
    trace_id = f"tr_{uuid.uuid4().hex[:16]}"

    rbac_result = None
    if squad_path and agent_handle:
        files = changed_files if changed_files is not None else _git_changed_files(agents_dir.resolve().parent)
        rbac_result = check_rbac_diff(squad_path, agent_handle, files)

    coverage_result = None
    if coverage_summary_path is not None:
        coverage_result = check_coverage_summary(coverage_summary_path, min_pct=min_coverage_pct)

    preprod_report = run_gates(agents_dir, code_dir=code_dir, check_git=check_git)
    eval_report = validate_eval_datasets(evals_dir)

    all_ok = (
        (rbac_result is None or rbac_result["passed"])
        and (coverage_result is None or coverage_result["passed"])
        and preprod_report["decision"] == "APPROVED"
        and eval_report["decision"] == "APPROVED"
    )

    receipt = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "trace_id": trace_id,
        "graph_id": graph_id,
        "node_id": node_id,
        "agent": agent_handle or nodes[node_id].get("agent"),
        "decision": "APPROVED" if all_ok else "END_REJECTED",
        "rbac_gate": rbac_result,
        "coverage_gate": coverage_result,
        "preprod_gates": {
            "decision": preprod_report["decision"],
            "hard_blockers_failed": preprod_report["hard_blockers_failed"],
        },
        "eval_gate": {
            "decision": eval_report["decision"],
            "golden_count": eval_report["golden_count"],
            "adversarial_count": eval_report["adversarial_count"],
        },
    }

    audit_log_path.parent.mkdir(parents=True, exist_ok=True)
    with audit_log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(receipt, ensure_ascii=False) + "\n")

    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description="Control Plane: Runner determinístico de recibo de evidência por fase/nó.")
    parser.add_argument("--graph", type=Path, required=True, help="Caminho do .graph.yaml.")
    parser.add_argument("--node-id", type=str, required=True, help="ID do nó no grafo.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    parser.add_argument("--code-dir", type=Path, default=None)
    parser.add_argument("--evals-dir", type=Path, default=Path("evals/software-house"))
    parser.add_argument("--squad", type=Path, default=None, help="YAML da squad para validação RBAC diff.")
    parser.add_argument("--agent", type=str, default=None, help="Handle do agente (ex.: @carol, @rj, @daryl).")
    parser.add_argument("--changed-files", type=str, default=None, help="Lista separada por vírgula (opcional; padrão usa git diff).")
    parser.add_argument("--coverage-summary", type=Path, default=None, help="Caminho para coverage-summary.json.")
    parser.add_argument("--min-coverage", type=float, default=95.0)
    parser.add_argument("--audit-log", type=Path, default=Path("control-plane/audit/audit_log.jsonl"))
    parser.add_argument("--no-git", action="store_true")
    args = parser.parse_args()

    changed = [f.strip() for f in args.changed_files.split(",") if f.strip()] if args.changed_files else None
    receipt = execute_phase_gate(
        graph_path=args.graph,
        node_id=args.node_id,
        agents_dir=args.agents_dir,
        evals_dir=args.evals_dir,
        audit_log_path=args.audit_log,
        code_dir=args.code_dir,
        squad_path=args.squad,
        agent_handle=args.agent,
        changed_files=changed,
        coverage_summary_path=args.coverage_summary,
        min_coverage_pct=args.min_coverage,
        check_git=not args.no_git,
    )
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0 if receipt["decision"] == "APPROVED" else 1


if __name__ == "__main__":
    sys.exit(main())

