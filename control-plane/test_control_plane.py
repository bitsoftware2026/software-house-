"""End-to-end deterministic tests for runner.py, verify_endpoints.py and weekly_trace_digest.py."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import sys
import tempfile
import threading
import unittest
from unittest import mock

CONTROL_PLANE = Path(__file__).resolve().parent
REPO_ROOT = CONTROL_PLANE.parent
sys.path.insert(0, str(CONTROL_PLANE))
sys.path.insert(0, str(CONTROL_PLANE / "probes"))
sys.path.insert(0, str(CONTROL_PLANE / "audit"))

from runner import check_coverage_summary, check_rbac_diff, execute_phase_gate
from verify_endpoints import DEFAULT_LEADS_VALID_PAYLOAD, verify_endpoint
from weekly_trace_digest import (
    DEFAULT_TRACES_ENV_VAR,
    DEFAULT_TRACES_PATH,
    build_weekly_digest,
    render_markdown,
    resolve_default_traces_path,
)


class _CompliantHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"status":"healthy"}')

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        if not raw:
            self.send_response(400)
            self.send_header("Content-Type", "application/problem+json")
            self.end_headers()
            self.wfile.write(b'{"title":"Empty","status":400}')
            return
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            self.send_response(400)
            self.send_header("Content-Type", "application/problem+json")
            self.end_headers()
            self.wfile.write(b'{"title":"Malformed JSON","status":400}')
            return
        allowed = {"fullName", "businessEmail", "phone", "companyName", "solutionSlug", "planSelected", "source"}
        if not isinstance(body, dict) or set(body.keys()) - allowed:
            self.send_response(422)
            self.send_header("Content-Type", "application/problem+json")
            self.end_headers()
            self.wfile.write(b'{"title":"Schema Validation Failed","status":422}')
            return
        self.send_response(201)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"success":true,"leadId":"lead_123"}')


class _VulnerableHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        # Accepts anything including isAdmin, leaks raw PII and sets persistent cookie
        self.send_response(201)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", "sid=abc; Max-Age=86400")
        self.end_headers()
        self.wfile.write(raw or b"{}")


def _start_server(handler_cls: type[BaseHTTPRequestHandler]) -> tuple[ThreadingHTTPServer, str]:
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    return srv, f"http://127.0.0.1:{port}"


class TestControlPlane(unittest.TestCase):
    def test_runner_rbac_coverage_and_audit_receipt(self) -> None:
        squad = REPO_ROOT / ".agents" / "squads" / "engenharia.yaml"
        ok_rbac = check_rbac_diff(squad, "@carol", ["frontend/src/App.tsx", "public/logo.svg"])
        self.assertTrue(ok_rbac["passed"])

        bad_rbac = check_rbac_diff(squad, "@carol", ["backend/main.py"])
        self.assertFalse(bad_rbac["passed"])
        self.assertIn("backend/main.py", bad_rbac["violations"])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            cov_ok = tmp_dir / "cov_ok.json"
            cov_ok.write_text(
                json.dumps({"total": {"lines": {"pct": 98}, "statements": {"pct": 97}, "functions": {"pct": 100}, "branches": {"pct": 95.5}}}),
                encoding="utf-8",
            )
            self.assertTrue(check_coverage_summary(cov_ok)["passed"])

            cov_bad = tmp_dir / "cov_bad.json"
            cov_bad.write_text(
                json.dumps({"total": {"lines": {"pct": 80}, "statements": {"pct": 80}, "functions": {"pct": 80}, "branches": {"pct": 70}}}),
                encoding="utf-8",
            )
            self.assertFalse(check_coverage_summary(cov_bad)["passed"])

            audit_log = tmp_dir / "audit_log.jsonl"
            receipt = execute_phase_gate(
                graph_path=REPO_ROOT / ".agents" / "graphs" / "nova-feature.graph.yaml",
                node_id="step_5_deterministic_gate",
                agents_dir=REPO_ROOT / ".agents",
                evals_dir=REPO_ROOT / "evals" / "software-house",
                audit_log_path=audit_log,
                squad_path=squad,
                agent_handle="@carol",
                changed_files=["frontend/src/lib/pricing.ts"],
                coverage_summary_path=cov_ok,
                check_git=False,
            )
            self.assertEqual(receipt["decision"], "APPROVED")
            self.assertTrue(audit_log.exists())
            logged = json.loads(audit_log.read_text(encoding="utf-8").strip())
            self.assertEqual(logged["run_id"], receipt["run_id"])

    def test_verify_endpoints_compliant_and_vulnerable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            traces = Path(tmp) / "traces.jsonl"

            srv_ok, url_ok = _start_server(_CompliantHandler)
            try:
                rep_ok = verify_endpoint(url_ok, "/api/v1/leads", DEFAULT_LEADS_VALID_PAYLOAD, traces)
                self.assertEqual(rep_ok["decision"], "APPROVED")
                self.assertEqual(rep_ok["passed_probes"], 5)
            finally:
                srv_ok.shutdown()
                srv_ok.server_close()

            srv_bad, url_bad = _start_server(_VulnerableHandler)
            try:
                rep_bad = verify_endpoint(url_bad, "/api/v1/leads", DEFAULT_LEADS_VALID_PAYLOAD, traces)
                self.assertEqual(rep_bad["decision"], "END_REJECTED")
                self.assertLess(rep_bad["passed_probes"], 5)
            finally:
                srv_bad.shutdown()
                srv_bad.server_close()

            # Verify weekly digest prioritizes failures and masks PII
            raw_traces = traces.read_text(encoding="utf-8")
            self.assertNotIn("maria.probe@empresa-teste.com", raw_traces)

            digest = build_weekly_digest(traces, include_all=True, sample_size=30)
            self.assertEqual(digest["total_traces"], 10)
            self.assertGreater(digest["failed_traces"], 0)
            self.assertIn("guardrail_triggered", digest["error_taxonomy"])
            self.assertIn("schema_error", digest["error_taxonomy"])
            # First items in review_sample must be the failures
            self.assertFalse(digest["review_sample"][0]["passed"])
            md = render_markdown(digest)
            self.assertIn("Weekly GenAI Telemetry Digest", md)

    def test_weekly_trace_digest_env_var_config(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(DEFAULT_TRACES_ENV_VAR, None)
            self.assertEqual(resolve_default_traces_path(), Path(DEFAULT_TRACES_PATH))

        with mock.patch.dict(os.environ, {DEFAULT_TRACES_ENV_VAR: "/tmp/custom_traces.jsonl"}, clear=False):
            self.assertEqual(resolve_default_traces_path(), Path("/tmp/custom_traces.jsonl"))


if __name__ == "__main__":
    unittest.main()

