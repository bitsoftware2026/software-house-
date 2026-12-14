"""Weekly GenAI Telemetry Digest & 30-Trace Manual Review Selector (v1 -> 2pitch-mvp).

Reads `control-plane/audit/traces.jsonl`, computes deterministic SLO/FinOps metrics:
- Error taxonomy breakdown (t4)
- Latency P50 / P95 (t2)
- Total cost_usd vs session budget (f1)
- Prioritized sample of up to 30 real traces for weekly manual review (100% failures first,
  then latency/cost outliers, then remaining traces) feeding Ishikawa -> PDCA -> 5W2H -> CMMI.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import argparse
import json
import math
import os
import sys

DEFAULT_TRACES_ENV_VAR = "CONTROL_PLANE_TRACES_PATH"
DEFAULT_TRACES_PATH = "control-plane/audit/traces.jsonl"


def resolve_default_traces_path() -> Path:
    env_val = os.environ.get(DEFAULT_TRACES_ENV_VAR, "").strip()
    return Path(env_val) if env_val else Path(DEFAULT_TRACES_PATH)


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    k = max(0, min(len(sorted_vals) - 1, math.ceil((pct / 100.0) * len(sorted_vals)) - 1))
    return round(sorted_vals[k], 2)


def _parse_iso(ts: str) -> datetime | None:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def build_weekly_digest(
    traces_path: Path,
    *,
    days: int = 7,
    sample_size: int = 30,
    include_all: bool = False,
    cost_budget_usd: float = 2.00,
) -> dict[str, Any]:
    if not traces_path.exists():
        return {
            "total_traces": 0,
            "failed_traces": 0,
            "error_rate_pct": 0.0,
            "error_taxonomy": {},
            "latency_ms": {"p50": 0.0, "p95": 0.0},
            "total_cost_usd": 0.0,
            "budget_alerts": [],
            "review_sample_count": 0,
            "review_sample": [],
        }

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    rows: list[dict[str, Any]] = []
    for line in traces_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not include_all:
            ts = _parse_iso(str(obj.get("timestamp_utc", "")))
            if ts is not None and ts < cutoff:
                continue
        rows.append(obj)

    latencies = sorted(
        float((r.get("stage_latencies_ms") or {}).get("total_p95", 0.0)) for r in rows
    )
    taxonomy = Counter(
        str(r["error_taxonomy"]) for r in rows if r.get("error_taxonomy")
    )
    failures = [
        r for r in rows if r.get("error_taxonomy") or r.get("passed") is False or int(r.get("status_code", 200)) >= 500
    ]
    non_failures = [r for r in rows if r not in failures]
    non_failures.sort(
        key=lambda r: (
            float(r.get("cost_usd", 0.0)),
            float((r.get("stage_latencies_ms") or {}).get("total_p95", 0.0)),
        ),
        reverse=True,
    )

    review_sample = (failures + non_failures)[:sample_size]
    total_cost = round(sum(float(r.get("cost_usd", 0.0)) for r in rows), 4)
    budget_alerts = [
        r.get("trace_id")
        for r in rows
        if float(r.get("cost_usd", 0.0)) > cost_budget_usd
    ]

    error_rate = round((len(failures) / len(rows)) * 100.0, 2) if rows else 0.0
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "window_days": None if include_all else days,
        "total_traces": len(rows),
        "failed_traces": len(failures),
        "error_rate_pct": error_rate,
        "error_taxonomy": dict(taxonomy),
        "latency_ms": {
            "p50": _percentile(latencies, 50),
            "p95": _percentile(latencies, 95),
        },
        "total_cost_usd": total_cost,
        "budget_alerts": budget_alerts,
        "review_sample_count": len(review_sample),
        "review_sample": review_sample,
    }


def render_markdown(digest: dict[str, Any]) -> str:
    lines = [
        "# Weekly GenAI Telemetry Digest (Ritual v1 — 30 Traces/Semana)",
        "",
        f"- **Gerado em:** `{digest.get('generated_at_utc', '')}`",
        f"- **Total de Traces:** `{digest['total_traces']}` · **Falhas:** `{digest['failed_traces']}` (`{digest['error_rate_pct']}%`)",
        f"- **Latência:** P50 `{digest['latency_ms']['p50']} ms` · P95 `{digest['latency_ms']['p95']} ms`",
        f"- **Custo Total:** `${digest['total_cost_usd']:.4f}` · **Alertas Budget (`f1`):** `{len(digest['budget_alerts'])}`",
        "",
        "## Taxonomia de Erros (`t4`)",
    ]
    if digest["error_taxonomy"]:
        for k, v in sorted(digest["error_taxonomy"].items()):
            lines.append(f"- `{k}`: **{v}**")
    else:
        lines.append("- Nenhum erro operacional registrado na janela.")

    lines.extend([
        "",
        f"## Amostra Prioritária para Revisão Manual ({digest['review_sample_count']} traces)",
        "| Trace ID | Endpoint / Nó | Status | Latência (ms) | Taxonomia (`t4`) | Passed |",
        "|---|---|---|---|---|---|",
    ])
    for r in digest["review_sample"]:
        lat = (r.get("stage_latencies_ms") or {}).get("total_p95", 0.0)
        lines.append(
            f"| `{r.get('trace_id', '-')}` | `{r.get('node_or_endpoint', '-')}` | `{r.get('status_code', '-')}` | `{lat}` | `{r.get('error_taxonomy') or '-'}` | `{r.get('passed')}` |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Control Plane: Digest semanal de telemetria e seleção de 30 traces reais.")
    parser.add_argument(
        "--traces",
        type=Path,
        default=resolve_default_traces_path(),
        help=f"Caminho para traces.jsonl (padrão via {DEFAULT_TRACES_ENV_VAR} ou {DEFAULT_TRACES_PATH}).",
    )
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--sample-size", type=int, default=30)
    parser.add_argument("--all", action="store_true", help="Ignora janela de dias e lê todos os traces.")
    parser.add_argument("--cost-budget", type=float, default=2.00)
    parser.add_argument("--markdown-out", type=Path, default=None)
    args = parser.parse_args()

    digest = build_weekly_digest(
        args.traces,
        days=args.days,
        sample_size=args.sample_size,
        include_all=args.all,
        cost_budget_usd=args.cost_budget,
    )
    if args.markdown_out:
        args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_out.write_text(render_markdown(digest), encoding="utf-8")
    print(json.dumps(digest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

