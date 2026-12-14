"""Deterministic unit tests for Control Plane pre-production validators (c1, v1, v2, f1, f2)."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_c1_schema import validate_c1
from check_f1_limits import validate_f1
from check_f2_isolation import validate_f2
from check_v1_pinning import is_model_pinned, validate_v1
from check_v2_versioning import validate_v2
from run_preprod_gates import run_gates

VALID_TELEMETRY = """
telemetry_metadata:
  id: "genai-telemetry-core"
  maturity_stage: "v1_manual_review"
  owner_squad: "engenharia"
  version: "1.0"
hard_blockers_v1:
  c1_strict_schema_validation:
    enabled: true
    validator: "pydantic_forbid"
    parse_retry_max: 2
    deterministic_fallback: "return_safe_error_payload"
  v1_model_version_pinning:
    allow_floating_aliases: false
    pinned_llm_snapshot: "gemini-2.5-pro-001"
    pinned_embedding_snapshot: "text-embedding-004"
    vector_index_version: "pgvector_v1_768d"
  f1_execution_limits:
    max_steps: 8
    tool_timeout_sec: 15
    max_tokens_per_session: 40000
    max_cost_usd_per_session: 0.50
  f2_database_isolation:
    enforce_postgres_rls: true
    require_tenant_id_in_vector_query: true
    prompt_based_isolation_forbidden: true
model_params:
  temperature: 0.2
  top_p: 0.9
"""

VALID_GRAPH = """
graph_metadata:
  id: "novo-projeto-v1"
  tier: "complex"
  owner_squad: "produto"
  entry_trigger: "workflow:novo-projeto"
  version: "1.0"
state_and_contracts:
  context_file: ".context.md"
  handoff_schema: ".agents/workflows/schema-handoff.json"
  telemetry_ref: ".agents/telemetry/core.telemetry.yaml"
  pinned_model_snapshot: "gemini-2.5-pro-001"
  global_budget:
    max_steps: 10
    max_tokens: 100000
    max_cost_usd: 1.50
    max_duration_sec: 600
    max_retries_per_node: 2
nodes:
  - id: "phase_5_backend"
    type: "cognitive"
    squad: "engenharia"
    agent: "@rj"
    input_contract: "schemas/in.json"
    output_contract: "schemas/out.json"
    node_budget:
      max_tokens: 30000
      timeout_sec: 120
transitions_and_escalation:
  start_node: "phase_5_backend"
  terminal_states: ["END_APPROVED", "END_REJECTED"]
  circuit_breaker:
    max_consecutive_failures: 3
    escalate_to: "@rick"
"""

VALID_PLUGIN = """
plugin_metadata:
  id: "crm-outbound"
  tier: "simple"
  category: "crm_sales"
  owner_squad: "vendas"
  version: "1.0"
capabilities_and_io:
  actions:
    - name: "fetch_lead"
      mode: "deterministic"
      input_schema_ref: "schemas/lead_id.json"
      output_schema_ref: "schemas/lead_ctx.json"
execution_runtime:
  adapter_type: "cli_script"
  deterministic_scripts:
    - id: "fetch"
      cmd: "python fetch.py"
      timeout_sec: 15
security_and_rbac:
  allowed_squads: ["vendas"]
  data_classification: "pii"
  tenant_isolation_required: true
  strict_io_schema_required: true
telemetry_and_finops:
  max_latency_ms: 5000
  rate_limit_rpm: 60
"""


def _write_valid_workspace(root: Path) -> Path:
    agents = root / ".agents"
    (agents / "telemetry").mkdir(parents=True)
    (agents / "graphs").mkdir(parents=True)
    (agents / "plugins" / "crm-outbound").mkdir(parents=True)
    (agents / "telemetry" / "core.telemetry.yaml").write_text(VALID_TELEMETRY, encoding="utf-8")
    (agents / "graphs" / "novo-projeto.graph.yaml").write_text(VALID_GRAPH, encoding="utf-8")
    (agents / "plugins" / "crm-outbound" / "plugin.yaml").write_text(VALID_PLUGIN, encoding="utf-8")
    return agents


class TestPreProdValidators(unittest.TestCase):
    def test_all_gates_pass_on_valid_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents = _write_valid_workspace(root)
            code_dir = root / "src"
            code_dir.mkdir()
            (code_dir / "models.py").write_text(
                'from pydantic import BaseModel, ConfigDict\nclass Out(BaseModel):\n    model_config = ConfigDict(extra="forbid")\n',
                encoding="utf-8",
            )
            (code_dir / "001_init.sql").write_text(
                "CREATE TABLE items (id uuid, tenant_id uuid not null);\nALTER TABLE items ENABLE ROW LEVEL SECURITY;\n",
                encoding="utf-8",
            )
            report = run_gates(agents, code_dir=code_dir, check_git=False)
            self.assertEqual(report["decision"], "APPROVED")
            self.assertEqual(report["hard_blockers_failed"], [])

    def test_c1_blocks_missing_strict_schemas_and_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents = _write_valid_workspace(root)
            (agents / "graphs" / "novo-projeto.graph.yaml").write_text(
                VALID_GRAPH.replace('output_contract: "schemas/out.json"', ""), encoding="utf-8"
            )
            code_dir = root / "src"
            code_dir.mkdir()
            (code_dir / "bad_schema.json").write_text('{"type": "object", "properties": {}}', encoding="utf-8")
            (code_dir / "bad.ts").write_text("const S = z.object({ a: z.string() });", encoding="utf-8")
            res = validate_c1(agents, code_dir=code_dir)
            self.assertFalse(res.passed)
            rules = {f.rule for f in res.findings}
            self.assertIn("c1.graph_node_contracts", rules)
            self.assertIn("c1.json_schema_strict", rules)
            self.assertIn("c1.zod_strict", rules)

    def test_v1_blocks_floating_aliases(self) -> None:
        self.assertFalse(is_model_pinned("gemini-2.5-pro-latest")[0])
        self.assertFalse(is_model_pinned("gpt-4o")[0])
        self.assertTrue(is_model_pinned("gemini-2.5-pro-001")[0])
        self.assertTrue(is_model_pinned("claude-3-7-sonnet-2025-02-19")[0])

        with tempfile.TemporaryDirectory() as tmp:
            agents = _write_valid_workspace(Path(tmp))
            (agents / "telemetry" / "core.telemetry.yaml").write_text(
                VALID_TELEMETRY.replace("gemini-2.5-pro-001", "gemini-2.5-pro-latest"), encoding="utf-8"
            )
            res = validate_v1(agents)
            self.assertFalse(res.passed)
            self.assertTrue(any(f.rule == "v1.pinned_llm_snapshot" for f in res.findings))

    def test_v2_blocks_missing_version_and_invalid_temperature(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            agents = _write_valid_workspace(Path(tmp))
            (agents / "telemetry" / "core.telemetry.yaml").write_text(
                VALID_TELEMETRY.replace('version: "1.0"', "").replace("temperature: 0.2", "temperature: 5.0"),
                encoding="utf-8",
            )
            res = validate_v2(agents, check_git=False)
            self.assertFalse(res.passed)
            rules = {f.rule for f in res.findings}
            self.assertIn("v2.missing_version", rules)
            self.assertIn("v2.invalid_temperature", rules)

    def test_f1_blocks_missing_limits_and_node_exceeding_global(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            agents = _write_valid_workspace(Path(tmp))
            (agents / "graphs" / "novo-projeto.graph.yaml").write_text(
                VALID_GRAPH.replace("max_tokens: 30000", "max_tokens: 500000"), encoding="utf-8"
            )
            res = validate_f1(agents)
            self.assertFalse(res.passed)
            self.assertTrue(any(f.rule == "f1.node_exceeds_global" for f in res.findings))

    def test_f2_blocks_disabled_rls_and_unsafe_sql(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents = _write_valid_workspace(root)
            (agents / "telemetry" / "core.telemetry.yaml").write_text(
                VALID_TELEMETRY.replace("enforce_postgres_rls: true", "enforce_postgres_rls: false"),
                encoding="utf-8",
            )
            code_dir = root / "sql"
            code_dir.mkdir()
            (code_dir / "bad.sql").write_text(
                "CREATE TABLE docs (id uuid, embedding vector(768));\nSELECT * FROM docs ORDER BY embedding <-> $1 LIMIT 5;\n",
                encoding="utf-8",
            )
            res = validate_f2(agents, code_dir=code_dir)
            self.assertFalse(res.passed)
            rules = {f.rule for f in res.findings}
            self.assertIn("f2.rls_disabled", rules)
            self.assertIn("f2.sql_missing_tenant_id", rules)
            self.assertIn("f2.sql_missing_rls", rules)
            self.assertIn("f2.vector_query_missing_tenant", rules)

    def test_f2_ignores_textual_arrow_in_tests_but_blocks_real_vector_query(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents = _write_valid_workspace(root)
            code_dir = root / "src"
            code_dir.mkdir()
            (code_dir / "pricing.test.ts").write_text(
                'it("converte BRL <-> centavos", () => { expect(1).toBe(1); });\n',
                encoding="utf-8",
            )
            res_ok = validate_f2(agents, code_dir=code_dir)
            self.assertTrue(res_ok.passed)

            (code_dir / "search.ts").write_text(
                'const q = "SELECT * FROM docs ORDER BY embedding <-> $1 LIMIT 5";\n',
                encoding="utf-8",
            )
            res_fail = validate_f2(agents, code_dir=code_dir)
            self.assertFalse(res_fail.passed)
            self.assertTrue(any(f.rule == "f2.code_vector_missing_tenant" for f in res_fail.findings))


if __name__ == "__main__":
    unittest.main()

