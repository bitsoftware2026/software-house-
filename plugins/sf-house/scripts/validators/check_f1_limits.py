"""Validator f1 (Hard Blocker): Hard Recursion, Timeout & Budget Limits.

Checks:
- Telemetry YAML defines f1_execution_limits: max_steps (1..50), tool_timeout_sec (1..300),
  max_tokens_per_session (> 0), max_cost_usd_per_session (> 0).
- Graph YAMLs define global_budget (max_steps, max_tokens, max_cost_usd, max_duration_sec,
  max_retries_per_node <= 3), circuit_breaker (max_consecutive_failures 1..5, escalate_to),
  and per-node node_budget on every cognitive node (<= global_budget).
- Plugin YAMLs define timeout_sec > 0 on every deterministic_script and positive
  max_latency_ms & rate_limit_rpm in telemetry_and_finops.
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

from common import Finding, GateResult, discover_contracts, load_yaml_file


def _is_pos_num(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def validate_f1(agents_dir: Path) -> GateResult:
    findings: list[Finding] = []
    contracts = discover_contracts(agents_dir)
    checked = 0

    for path in contracts["telemetry"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.yaml_parse", err or "YAML inválido"))
            continue
        f1 = (data.get("hard_blockers_v1") or {}).get("f1_execution_limits")
        if not isinstance(f1, dict):
            findings.append(
                Finding("f1", "BLOCKER", str(path), "f1.missing_block", "Bloco hard_blockers_v1.f1_execution_limits ausente.")
            )
            continue
        max_steps = f1.get("max_steps")
        if not isinstance(max_steps, int) or isinstance(max_steps, bool) or not (1 <= max_steps <= 50):
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.max_steps", "max_steps deve ser inteiro entre 1 e 50."))
        timeout = f1.get("tool_timeout_sec")
        if not _is_pos_num(timeout) or float(timeout) > 300:
            findings.append(
                Finding("f1", "BLOCKER", str(path), "f1.tool_timeout_sec", "tool_timeout_sec deve estar entre 1 e 300 segundos.")
            )
        if not _is_pos_num(f1.get("max_tokens_per_session")):
            findings.append(
                Finding("f1", "BLOCKER", str(path), "f1.max_tokens", "max_tokens_per_session deve ser número positivo.")
            )
        if not _is_pos_num(f1.get("max_cost_usd_per_session")):
            findings.append(
                Finding("f1", "BLOCKER", str(path), "f1.max_cost_usd", "max_cost_usd_per_session deve ser número positivo.")
            )

    for path in contracts["graphs"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.yaml_parse", err or "YAML inválido"))
            continue
        gb = (data.get("state_and_contracts") or {}).get("global_budget") or {}
        if not isinstance(gb.get("max_steps"), int) or not (1 <= gb["max_steps"] <= 50):
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.graph_max_steps", "global_budget.max_steps deve ser inteiro entre 1 e 50."))
        if not _is_pos_num(gb.get("max_tokens")):
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.graph_max_tokens", "global_budget.max_tokens deve ser positivo."))
        if not _is_pos_num(gb.get("max_cost_usd")):
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.graph_max_cost", "global_budget.max_cost_usd deve ser positivo."))
        if not _is_pos_num(gb.get("max_duration_sec")):
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.graph_max_duration", "global_budget.max_duration_sec deve ser positivo."))
        retries = gb.get("max_retries_per_node")
        if not isinstance(retries, int) or not (0 <= retries <= 3):
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.graph_max_retries", "global_budget.max_retries_per_node deve estar entre 0 e 3."))

        cb = (data.get("transitions_and_escalation") or {}).get("circuit_breaker") or {}
        mcf = cb.get("max_consecutive_failures")
        if not isinstance(mcf, int) or not (1 <= mcf <= 5) or not cb.get("escalate_to"):
            findings.append(
                Finding(
                    "f1",
                    "BLOCKER",
                    str(path),
                    "f1.circuit_breaker",
                    "circuit_breaker exige max_consecutive_failures (1..5) e escalate_to.",
                )
            )

        global_tokens = gb.get("max_tokens") if _is_pos_num(gb.get("max_tokens")) else None
        for node in data.get("nodes") or []:
            if node.get("type") == "cognitive":
                nid = node.get("id", "<sem-id>")
                nb = node.get("node_budget") or {}
                if not _is_pos_num(nb.get("max_tokens")) or not _is_pos_num(nb.get("timeout_sec")):
                    findings.append(
                        Finding(
                            "f1",
                            "BLOCKER",
                            str(path),
                            "f1.node_budget",
                            f"Nó cognitivo '{nid}' exige node_budget.max_tokens e node_budget.timeout_sec positivos.",
                        )
                    )
                elif global_tokens is not None and nb["max_tokens"] > global_tokens:
                    findings.append(
                        Finding(
                            "f1",
                            "BLOCKER",
                            str(path),
                            "f1.node_exceeds_global",
                            f"Nó '{nid}' tem node_budget.max_tokens ({nb['max_tokens']}) maior que global_budget.max_tokens ({global_tokens}).",
                        )
                    )

    for path in contracts["plugins"]:
        checked += 1
        data, err = load_yaml_file(path)
        if err or data is None:
            findings.append(Finding("f1", "BLOCKER", str(path), "f1.yaml_parse", err or "YAML inválido"))
            continue
        scripts = (data.get("execution_runtime") or {}).get("deterministic_scripts") or []
        for sc in scripts:
            if not _is_pos_num(sc.get("timeout_sec")):
                findings.append(
                    Finding(
                        "f1",
                        "BLOCKER",
                        str(path),
                        "f1.script_timeout",
                        f"Script determinístico '{sc.get('id', '?')}' exige timeout_sec positivo.",
                    )
                )
        tf = data.get("telemetry_and_finops") or {}
        if not _is_pos_num(tf.get("max_latency_ms")) or not _is_pos_num(tf.get("rate_limit_rpm")):
            findings.append(
                Finding(
                    "f1",
                    "BLOCKER",
                    str(path),
                    "f1.plugin_finops",
                    "telemetry_and_finops exige max_latency_ms e rate_limit_rpm positivos.",
                )
            )

    return GateResult(gate="f1", is_hard_blocker=True, passed=len(findings) == 0, checked_files=checked, findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador f1: limites rígidos de recursão, timeout e custo/tokens.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    args = parser.parse_args()
    result = validate_f1(args.agents_dir)
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())

