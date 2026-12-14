"""Unit tests for Antigravity CLI native hooks (.agents/hooks.json) and MCP config."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENTS_DIR = REPO_ROOT / ".agents"
HOOKS_JSON = AGENTS_DIR / "hooks.json"
MCP_CONFIG_JSON = AGENTS_DIR / "mcp_config.json"


def _load_hooks_config() -> dict:
    return json.loads(HOOKS_JSON.read_text(encoding="utf-8"))


def _get_hook_command(hook_name: str, event_name: str) -> str:
    cfg = _load_hooks_config()
    entry = cfg[hook_name][event_name]
    if event_name in ("PreToolUse", "PostToolUse"):
        return entry[0]["hooks"][0]["command"]
    return entry[0]["command"]


def _run_hook_from_config(
    hook_name: str,
    event_name: str,
    payload: dict | str,
    extra_env: dict[str, str] | None = None,
) -> tuple[subprocess.CompletedProcess[str], dict]:
    cmd_str = _get_hook_command(hook_name, event_name)
    cmd = shlex.split(cmd_str)
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)

    stdin_text = payload if isinstance(payload, str) else json.dumps(payload)
    proc = subprocess.run(
        cmd,
        input=stdin_text,
        cwd=str(AGENTS_DIR),
        env=env,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(
            f"Hook {hook_name} retornou exit {proc.returncode}. stderr={proc.stderr!r} stdout={proc.stdout!r}"
        )

    lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    if len(lines) != 1:
        raise AssertionError(
            f"Hook {hook_name} deve emitir EXATAMENTE 1 objeto JSON em stdout; obtido: {proc.stdout!r}"
        )
    parsed = json.loads(lines[0])
    if not isinstance(parsed, dict):
        raise AssertionError(f"Saída JSON deve ser objeto; obtido: {parsed!r}")
    return proc, parsed


class TestHooksAndMcpConfig(unittest.TestCase):
    def test_hooks_json_schema_and_paths(self) -> None:
        self.assertTrue(HOOKS_JSON.exists(), ".agents/hooks.json ausente")
        raw_text = HOOKS_JSON.read_text(encoding="utf-8")
        self.assertNotIn("${PLUGIN_ROOT}", raw_text)
        self.assertNotIn(" ./control-plane/", raw_text)
        self.assertNotIn('"./control-plane/', raw_text)

        cfg = json.loads(raw_text)
        self.assertEqual(
            set(cfg.keys()),
            {"sh-pre-tool-guard", "sh-post-write-check", "sh-stop-gate"},
        )
        for name in cfg:
            self.assertTrue(name.startswith("sh-"))

        pre_group = cfg["sh-pre-tool-guard"]["PreToolUse"][0]
        self.assertEqual(pre_group["matcher"], "run_command|write_file|edit_file")
        self.assertEqual(pre_group["hooks"][0]["timeout"], 5)
        self.assertEqual(
            pre_group["hooks"][0]["command"],
            "python3 ../control-plane/hooks/pre_tool_guard.py",
        )

        post_group = cfg["sh-post-write-check"]["PostToolUse"][0]
        self.assertEqual(post_group["matcher"], "write_file|edit_file")
        self.assertEqual(post_group["hooks"][0]["timeout"], 10)
        self.assertEqual(
            post_group["hooks"][0]["command"],
            "python3 ../control-plane/hooks/post_write_check.py",
        )

        # Stop must be flat (list of handler objects directly, without matcher/hooks wrapper)
        stop_handlers = cfg["sh-stop-gate"]["Stop"]
        self.assertIsInstance(stop_handlers, list)
        self.assertNotIn("matcher", stop_handlers[0])
        self.assertNotIn("hooks", stop_handlers[0])
        self.assertEqual(stop_handlers[0]["timeout"], 25)
        self.assertEqual(
            stop_handlers[0]["command"],
            "python3 ../control-plane/hooks/stop_gate.py",
        )

        # Verify every referenced script exists relative to .agents/
        for cmd_str in (
            pre_group["hooks"][0]["command"],
            post_group["hooks"][0]["command"],
            stop_handlers[0]["command"],
        ):
            script_rel = shlex.split(cmd_str)[1]
            self.assertTrue(
                (AGENTS_DIR / script_rel).resolve().exists(),
                f"Script referenciado não encontrado a partir de .agents/: {script_rel}",
            )

    def test_mcp_config_json_clean_and_lazy(self) -> None:
        self.assertTrue(MCP_CONFIG_JSON.exists(), ".agents/mcp_config.json ausente")
        raw_text = MCP_CONFIG_JSON.read_text(encoding="utf-8")
        self.assertNotIn("${", raw_text, "Não usar interpolação ${VAR} em mcp_config.json")

        cfg = json.loads(raw_text)
        servers = cfg.get("mcpServers")
        self.assertIsInstance(servers, dict)
        self.assertIn("github", servers)
        self.assertIn("playwright", servers)

        github = servers["github"]
        self.assertEqual(github.get("serverUrl"), "https://api.githubcopilot.com/mcp/")
        self.assertNotIn("url", github)
        self.assertNotIn("httpUrl", github)
        self.assertNotEqual(github.get("eager"), True)

        playwright = servers["playwright"]
        self.assertEqual(playwright.get("command"), "npx")
        self.assertNotEqual(playwright.get("eager"), True)

        for name, server in servers.items():
            env_map = server.get("env") or {}
            for k, v in env_map.items():
                self.assertNotEqual(v, "", f"Servidor MCP '{name}' define env vazia '{k}'")


class TestPreToolGuard(unittest.TestCase):
    def test_allow_normal_write_and_safe_command(self) -> None:
        _, out_write = _run_hook_from_config(
            "sh-pre-tool-guard",
            "PreToolUse",
            {
                "conversationId": "conv-1",
                "cwd": str(REPO_ROOT),
                "toolCall": {
                    "name": "write_file",
                    "args": {"Path": str(REPO_ROOT / "projects" / "demo" / "app.py"), "Content": "print(1)\n"},
                },
            },
        )
        self.assertEqual(out_write, {"decision": "allow"})

        _, out_cmd = _run_hook_from_config(
            "sh-pre-tool-guard",
            "PreToolUse",
            {
                "conversationId": "conv-1",
                "cwd": str(REPO_ROOT),
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "cat .agents/hooks.json"},
                },
            },
        )
        self.assertEqual(out_cmd, {"decision": "allow"})

    def test_deny_protected_paths(self) -> None:
        cases = [
            {
                "toolCall": {
                    "name": "write_file",
                    "args": {"Path": str(REPO_ROOT / ".agents" / "hooks.json"), "Content": "{}"},
                }
            },
            {
                "toolCall": {
                    "name": "edit_file",
                    "args": {
                        "Path": str(REPO_ROOT / "evals" / "software-house" / "golden_dataset.json"),
                        "Target": "a",
                        "Replacement": "b",
                    },
                }
            },
            {
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "rm -f .agents/hooks.json"},
                }
            },
            {
                "toolCall": {
                    "name": "run_command",
                    "args": {"CommandLine": "echo '{}' > evals/software-house/evil.json"},
                }
            },
        ]
        for payload in cases:
            payload["cwd"] = str(REPO_ROOT)
            _, out = _run_hook_from_config("sh-pre-tool-guard", "PreToolUse", payload)
            self.assertEqual(out.get("decision"), "deny", f"Esperado deny para {payload}")
            self.assertTrue(out.get("reason"))
            self.assertTrue(set(out.keys()).issubset({"decision", "reason"}))

    def test_sql_edit_reconstructs_file_before_f2_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sql_file = Path(tmp) / "001_orders.sql"
            sql_file.write_text(
                "CREATE TABLE orders (\n"
                "  id UUID PRIMARY KEY,\n"
                "  tenant_id UUID NOT NULL,\n"
                "  total_cents INT NOT NULL\n"
                ");\n"
                "ALTER TABLE orders ENABLE ROW LEVEL SECURITY;\n",
                encoding="utf-8",
            )

            # Partial edit on a compliant SQL file must NOT cause a false positive
            _, out_ok = _run_hook_from_config(
                "sh-pre-tool-guard",
                "PreToolUse",
                {
                    "cwd": str(REPO_ROOT),
                    "toolCall": {
                        "name": "edit_file",
                        "args": {
                            "Path": str(sql_file),
                            "Target": "total_cents INT NOT NULL",
                            "Replacement": "total_cents BIGINT NOT NULL",
                        },
                    },
                },
            )
            self.assertEqual(out_ok, {"decision": "allow"})

            # Edit that removes ENABLE ROW LEVEL SECURITY must be denied
            _, out_bad = _run_hook_from_config(
                "sh-pre-tool-guard",
                "PreToolUse",
                {
                    "cwd": str(REPO_ROOT),
                    "toolCall": {
                        "name": "edit_file",
                        "args": {
                            "Path": str(sql_file),
                            "Target": "ALTER TABLE orders ENABLE ROW LEVEL SECURITY;",
                            "Replacement": "-- rls removed",
                        },
                    },
                },
            )
            self.assertEqual(out_bad.get("decision"), "deny")
            self.assertIn("ENABLE ROW LEVEL SECURITY", out_bad.get("reason", ""))

    def test_f1_f2_runs_only_when_target_touches_agents_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            broken_agents = Path(tmp) / ".agents"
            (broken_agents / "telemetry").mkdir(parents=True)
            (broken_agents / "telemetry" / "bad.yaml").write_text(
                "hard_blockers_v1:\n  f1_execution_limits:\n    max_steps: 999\n",
                encoding="utf-8",
            )
            env = {"SH_PRE_TOOL_AGENTS_DIR": str(broken_agents)}

            # Outside .agents/ -> allowed (does not run global f1/f2 audit)
            _, out_outside = _run_hook_from_config(
                "sh-pre-tool-guard",
                "PreToolUse",
                {
                    "cwd": str(REPO_ROOT),
                    "toolCall": {
                        "name": "write_file",
                        "args": {"Path": str(REPO_ROOT / "projects" / "demo" / "ok.py"), "Content": "x = 1\n"},
                    },
                },
                extra_env=env,
            )
            self.assertEqual(out_outside, {"decision": "allow"})

            # Inside .agents/ -> runs f1/f2 and denies due to broken contract
            _, out_inside = _run_hook_from_config(
                "sh-pre-tool-guard",
                "PreToolUse",
                {
                    "cwd": str(REPO_ROOT),
                    "toolCall": {
                        "name": "write_file",
                        "args": {"Path": str(REPO_ROOT / ".agents" / "rules" / "demo.md"), "Content": "# x\n"},
                    },
                },
                extra_env=env,
            )
            self.assertEqual(out_inside.get("decision"), "deny")
            self.assertIn("f1", out_inside.get("reason", ""))

    def test_malformed_stdin_fails_open_with_valid_json(self) -> None:
        _, out = _run_hook_from_config("sh-pre-tool-guard", "PreToolUse", "{not-valid-json")
        self.assertEqual(out, {"decision": "allow"})


class TestPostWriteCheck(unittest.TestCase):
    def test_non_handoff_and_missing_path_return_empty_json(self) -> None:
        _, out_code = _run_hook_from_config(
            "sh-post-write-check",
            "PostToolUse",
            {
                "cwd": str(REPO_ROOT),
                "toolCall": {"name": "write_file", "args": {"Path": str(REPO_ROOT / "README.md")}},
            },
        )
        self.assertEqual(out_code, {})

        _, out_missing = _run_hook_from_config(
            "sh-post-write-check",
            "PostToolUse",
            {"cwd": str(REPO_ROOT), "toolCall": {"name": "write_file", "args": {}}},
        )
        self.assertEqual(out_missing, {})

    def test_valid_handoff_template_returns_empty_json(self) -> None:
        tpl = REPO_ROOT / "knowledge" / "documents" / "TASK-PR" / "TEMPLATE.md"
        _, out = _run_hook_from_config(
            "sh-post-write-check",
            "PostToolUse",
            {
                "cwd": str(REPO_ROOT),
                "toolCall": {"name": "write_file", "args": {"Path": str(tpl)}},
            },
        )
        self.assertEqual(out, {})

    def test_invalid_handoff_returns_overwrite_result_and_supports_tool_input_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_doc = Path(tmp) / "TASK-PR.md"
            bad_doc.write_text("# TASK-PR sem frontmatter e sem exit gate\n", encoding="utf-8")

            _, out = _run_hook_from_config(
                "sh-post-write-check",
                "PostToolUse",
                {
                    "cwd": str(REPO_ROOT),
                    "toolInput": {"Path": str(bad_doc)},
                },
            )
            self.assertEqual(set(out.keys()), {"overwriteResult"})
            msg = out["overwriteResult"]
            self.assertIn("foi escrito em disco", msg)
            self.assertIn("REPROVOU", msg)
            self.assertIn("Frontmatter YAML obrigatório ausente", msg)
            self.assertIn("[EXIT GATE ACID]", msg)


class TestStopGate(unittest.TestCase):
    def test_immediate_stop_when_not_idle_or_non_normal_termination(self) -> None:
        _, out_busy = _run_hook_from_config(
            "sh-stop-gate",
            "Stop",
            {"conversationId": "conv-busy", "fullyIdle": False, "terminationReason": "NO_TOOL_CALL"},
        )
        self.assertEqual(out_busy, {"decision": "stop"})

        for reason in (
            "USER_CANCELED",
            "TERMINAL_STEP_TYPE",
            "TERMINAL_CUSTOM_HOOK",
            "max_steps_exceeded",
            "error",
            "ERROR",
        ):
            _, out = _run_hook_from_config(
                "sh-stop-gate",
                "Stop",
                {"conversationId": f"conv-{reason}", "fullyIdle": True, "terminationReason": reason},
            )
            self.assertEqual(out, {"decision": "stop"}, f"Esperado stop imediato para {reason}")

    def test_approved_gates_returns_stop(self) -> None:
        with tempfile.TemporaryDirectory() as state_dir:
            _, out = _run_hook_from_config(
                "sh-stop-gate",
                "Stop",
                {"conversationId": "conv-ok", "fullyIdle": True, "terminationReason": "NO_TOOL_CALL"},
                extra_env={
                    "SH_STOP_GATE_STATE_DIR": state_dir,
                    "SH_STOP_GATE_NO_GIT": "1",
                },
            )
            self.assertEqual(out, {"decision": "stop"})

    def test_retry_limit_stops_after_three_failed_attempts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            broken_agents = Path(tmp) / ".agents"
            (broken_agents / "telemetry").mkdir(parents=True)
            (broken_agents / "telemetry" / "bad.yaml").write_text(
                "hard_blockers_v1:\n  f1_execution_limits:\n    max_steps: 999\n",
                encoding="utf-8",
            )
            env = {
                "SH_STOP_GATE_STATE_DIR": str(state_dir),
                "SH_STOP_GATE_AGENTS_DIR": str(broken_agents),
                "SH_STOP_GATE_NO_GIT": "1",
            }
            payload = {
                "conversationId": "conv-loop-test",
                "fullyIdle": True,
                "terminationReason": "NO_TOOL_CALL",
            }

            for attempt in (1, 2, 3):
                _, out = _run_hook_from_config("sh-stop-gate", "Stop", payload, extra_env=env)
                self.assertEqual(out.get("decision"), "continue", f"Tentativa {attempt} deveria bloquear")
                self.assertIn(f"tentativa {attempt}/3", out.get("reason", ""))

            # 4th call hits the max attempts cap and releases the Stop loop
            _, out_final = _run_hook_from_config("sh-stop-gate", "Stop", payload, extra_env=env)
            self.assertEqual(out_final.get("decision"), "stop")
            self.assertIn("Limite máximo de 3 tentativas", out_final.get("reason", ""))


if __name__ == "__main__":
    unittest.main()
