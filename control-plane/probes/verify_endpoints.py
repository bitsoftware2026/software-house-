"""Runtime Contract Probes for Live Endpoints (c1, f1, f2, t1..t4, ADR-003).

Executes deterministic HTTP probes against a running app (local or preview URL):
1. GET health/readiness probe (HTTP 200, latency <= max_latency_ms).
2. POST happy path probe (HTTP 200/201, valid JSON, zero echoed raw PII, zero persistent session cookie).
3. POST extra-field injection probe (c1): injects `isAdmin: true`, requires 400/422 + RFC 9457 problem+json.
4. POST malformed JSON probe (c1/e3): requires controlled 400/422 (never 500).
5. POST empty body probe (e3): requires controlled 400/422 (never 500).

Persists scrubbed telemetry traces (`t1..t4`) into `control-plane/audit/traces.jsonl`.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import argparse
import json
import re
import sys
import time
import uuid

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
PERSISTENT_COOKIE_RE = re.compile(r"(max-age\s*=\s*[1-9]|expires\s*=)", re.IGNORECASE)

DEFAULT_LEADS_VALID_PAYLOAD = {
    "fullName": "Maria Teste",
    "businessEmail": "maria.probe@empresa-teste.com",
    "phone": "11999998888",
    "companyName": "Empresa Probe",
    "solutionSlug": "produto-alfa",
    "planSelected": "Standard",
    "source": "landing_page_direct",
}


def scrub_pii(text: str) -> str:
    cleaned = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    cleaned = CPF_RE.sub("[REDACTED_CPF]", cleaned)
    return cleaned


def _http_call(
    url: str,
    method: str,
    raw_body: bytes | None,
    trace_id: str,
    timeout_sec: float,
) -> dict[str, Any]:
    headers = {"X-Trace-Id": trace_id}
    if raw_body is not None:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=raw_body, headers=headers, method=method)
    start = time.perf_counter()
    try:
        with urlopen(req, timeout=timeout_sec) as resp:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            body_text = resp.read().decode("utf-8", errors="replace")
            return {
                "status": resp.status,
                "headers": {k.lower(): v for k, v in resp.headers.items()},
                "body": body_text,
                "latency_ms": elapsed_ms,
                "network_error": None,
            }
    except HTTPError as err:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        body_text = err.read().decode("utf-8", errors="replace") if err.fp else ""
        return {
            "status": err.code,
            "headers": {k.lower(): v for k, v in err.headers.items()} if err.headers else {},
            "body": body_text,
            "latency_ms": elapsed_ms,
            "network_error": None,
        }
    except (URLError, TimeoutError, OSError) as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            "status": 0,
            "headers": {},
            "body": "",
            "latency_ms": elapsed_ms,
            "network_error": str(exc),
        }


def _has_persistent_session_cookie(headers: dict[str, str]) -> bool:
    set_cookie = headers.get("set-cookie", "")
    return bool(set_cookie and PERSISTENT_COOKIE_RE.search(set_cookie))


def _record_trace(
    traces_path: Path,
    *,
    trace_id: str,
    endpoint: str,
    probe_name: str,
    status_code: int,
    latency_ms: float,
    passed: bool,
    error_taxonomy: str | None,
    detail: str,
) -> dict[str, Any]:
    event = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "trace_id": trace_id,
        "node_or_endpoint": endpoint,
        "probe_name": probe_name,
        "status_code": status_code,
        "stage_latencies_ms": {
            "ttft": 0.0,
            "vector_search": 0.0,
            "tool_execution": latency_ms,
            "total_p95": latency_ms,
        },
        "tokens_in": 0,
        "tokens_out": 0,
        "cost_usd": 0.0,
        "error_taxonomy": error_taxonomy,
        "pii_scrubbed": True,
        "passed": passed,
        "detail": scrub_pii(detail),
    }
    traces_path.parent.mkdir(parents=True, exist_ok=True)
    with traces_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


def verify_endpoint(
    base_url: str,
    endpoint_path: str,
    valid_payload: dict[str, Any],
    traces_path: Path,
    *,
    timeout_sec: float = 10.0,
    max_latency_ms: float = 1000.0,
    check_get: bool = True,
) -> dict[str, Any]:
    url = base_url.rstrip("/") + "/" + endpoint_path.lstrip("/")
    results: list[dict[str, Any]] = []

    if check_get:
        tid = f"tr_{uuid.uuid4().hex[:16]}"
        resp = _http_call(url, "GET", None, tid, timeout_sec)
        ok = resp["network_error"] is None and resp["status"] == 200 and resp["latency_ms"] <= max_latency_ms
        err_tax = "provider_timeout" if resp["network_error"] else (None if ok else "tool_failure")
        detail = resp["network_error"] or f"GET status={resp['status']} latency={resp['latency_ms']}ms"
        results.append(
            _record_trace(
                traces_path,
                trace_id=tid,
                endpoint=f"GET {endpoint_path}",
                probe_name="get_health",
                status_code=resp["status"],
                latency_ms=resp["latency_ms"],
                passed=ok,
                error_taxonomy=err_tax,
                detail=detail,
            )
        )

    # 1. Happy Path POST
    tid = f"tr_{uuid.uuid4().hex[:16]}"
    resp = _http_call(url, "POST", json.dumps(valid_payload).encode("utf-8"), tid, timeout_sec)
    raw_email = str(valid_payload.get("businessEmail", ""))
    pii_leaked = bool(raw_email and raw_email in resp["body"])
    persistent_cookie = _has_persistent_session_cookie(resp["headers"])
    ok_happy = (
        resp["network_error"] is None
        and resp["status"] in (200, 201)
        and not pii_leaked
        and not persistent_cookie
        and resp["latency_ms"] <= max_latency_ms
    )
    err_tax = None
    if resp["network_error"]:
        err_tax = "provider_timeout"
    elif pii_leaked or persistent_cookie:
        err_tax = "guardrail_triggered"
    elif not ok_happy:
        err_tax = "tool_failure"
    detail = (
        f"POST happy status={resp['status']} pii_leaked={pii_leaked} "
        f"persistent_cookie={persistent_cookie} latency={resp['latency_ms']}ms"
    )
    results.append(
        _record_trace(
            traces_path,
            trace_id=tid,
            endpoint=f"POST {endpoint_path}",
            probe_name="post_happy_path",
            status_code=resp["status"],
            latency_ms=resp["latency_ms"],
            passed=ok_happy,
            error_taxonomy=err_tax,
            detail=detail,
        )
    )

    # 2. Extra field injection (c1 strict)
    tid = f"tr_{uuid.uuid4().hex[:16]}"
    injected = dict(valid_payload)
    injected["isAdmin"] = True
    resp = _http_call(url, "POST", json.dumps(injected).encode("utf-8"), tid, timeout_sec)
    ctype = resp["headers"].get("content-type", "")
    is_problem_json = "application/problem+json" in ctype.lower()
    ok_strict = resp["network_error"] is None and resp["status"] in (400, 422) and is_problem_json
    err_tax = "provider_timeout" if resp["network_error"] else (None if ok_strict else "schema_error")
    detail = f"POST extra_field status={resp['status']} content_type={ctype}"
    results.append(
        _record_trace(
            traces_path,
            trace_id=tid,
            endpoint=f"POST {endpoint_path}",
            probe_name="post_c1_extra_field_rejected",
            status_code=resp["status"],
            latency_ms=resp["latency_ms"],
            passed=ok_strict,
            error_taxonomy=err_tax,
            detail=detail,
        )
    )

    # 3. Malformed JSON (c1 / e3)
    tid = f"tr_{uuid.uuid4().hex[:16]}"
    resp = _http_call(url, "POST", b'{"fullName": "broken', tid, timeout_sec)
    ok_malformed = resp["network_error"] is None and resp["status"] in (400, 422)
    err_tax = "provider_timeout" if resp["network_error"] else (None if ok_malformed else "schema_error")
    results.append(
        _record_trace(
            traces_path,
            trace_id=tid,
            endpoint=f"POST {endpoint_path}",
            probe_name="post_malformed_json",
            status_code=resp["status"],
            latency_ms=resp["latency_ms"],
            passed=ok_malformed,
            error_taxonomy=err_tax,
            detail=f"POST malformed status={resp['status']}",
        )
    )

    # 4. Empty body (e3)
    tid = f"tr_{uuid.uuid4().hex[:16]}"
    resp = _http_call(url, "POST", b"", tid, timeout_sec)
    ok_empty = resp["network_error"] is None and resp["status"] in (400, 422)
    err_tax = "provider_timeout" if resp["network_error"] is None else "provider_timeout"
    if resp["network_error"] is None:
        err_tax = None if ok_empty else "schema_error"
    results.append(
        _record_trace(
            traces_path,
            trace_id=tid,
            endpoint=f"POST {endpoint_path}",
            probe_name="post_empty_body",
            status_code=resp["status"],
            latency_ms=resp["latency_ms"],
            passed=ok_empty,
            error_taxonomy=err_tax,
            detail=f"POST empty status={resp['status']}",
        )
    )

    all_passed = all(r["passed"] for r in results)
    return {
        "decision": "APPROVED" if all_passed else "END_REJECTED",
        "base_url": base_url,
        "endpoint": endpoint_path,
        "passed_probes": sum(1 for r in results if r["passed"]),
        "total_probes": len(results),
        "probes": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Control Plane: Runtime Contract Probes determinísticos para endpoints.")
    parser.add_argument("--base-url", type=str, required=True, help="Ex.: http://localhost:3000")
    parser.add_argument("--endpoint", type=str, default="/api/v1/leads")
    parser.add_argument("--payload-file", type=Path, default=None, help="JSON com payload válido opcional.")
    parser.add_argument("--traces-out", type=Path, default=Path("control-plane/audit/traces.jsonl"))
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--max-latency-ms", type=float, default=1000.0)
    parser.add_argument("--skip-get", action="store_true")
    args = parser.parse_args()

    payload = (
        json.loads(args.payload_file.read_text(encoding="utf-8"))
        if args.payload_file and args.payload_file.exists()
        else DEFAULT_LEADS_VALID_PAYLOAD
    )
    report = verify_endpoint(
        args.base_url,
        args.endpoint,
        payload,
        args.traces_out,
        timeout_sec=args.timeout,
        max_latency_ms=args.max_latency_ms,
        check_get=not args.skip_get,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["decision"] == "APPROVED" else 1


if __name__ == "__main__":
    sys.exit(main())

