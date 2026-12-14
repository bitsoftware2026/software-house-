"""Unit tests for the native Antigravity plugin bundle (`plugins/sf-house/`)."""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "control-plane" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_plugin import build_plugin, check_plugin  # noqa: E402

PLUGIN_DIR = REPO_ROOT / "plugins" / "sf-house"
MANIFEST_PATH = PLUGIN_DIR / "plugin.json"
ROOT_LEGACY_MANIFEST = REPO_ROOT / ".antigravity-plugin" / "plugin.json"

ALLOWED_MANIFEST_KEYS = {
    "$schema",
    "name",
    "displayName",
    "version",
    "description",
    "author",
    "suggestedPrompts",
    "homepage",
    "repository",
    "logo",
    "disabled",
}
FORBIDDEN_DISPLAY_PREFIXES = ("antigravity", "gemini", "claude", "cursor")
FORBIDDEN_DISPLAY_SUFFIXES = ("plugin", "mcp")
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)


class TestPluginManifest(unittest.TestCase):
    def test_root_manifest_removed_and_plugin_manifest_valid(self) -> None:
        self.assertFalse(
            ROOT_LEGACY_MANIFEST.exists(),
            "Manifesto conflitante .antigravity-plugin/plugin.json nao deve existir na raiz.",
        )
        self.assertTrue(MANIFEST_PATH.exists(), f"Manifesto ausente: {MANIFEST_PATH}")
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

        # Strict additionalProperties: false check
        extra_keys = set(data.keys()) - ALLOWED_MANIFEST_KEYS
        self.assertEqual(extra_keys, set(), f"Campos extras proibidos em plugin.json: {extra_keys}")

        self.assertEqual(data.get("$schema"), "https://antigravity.google/schemas/v1/plugin.json")

        name = data.get("name", "")
        self.assertEqual(name, "sf-house")
        self.assertRegex(name, KEBAB_RE, f"name deve ser lowercase kebab-case: {name!r}")

        version = data.get("version", "")
        self.assertRegex(version, SEMVER_RE, f"version deve seguir SemVer: {version!r}")

        display = data.get("displayName", "")
        self.assertTrue(isinstance(display, str) and display.strip(), "displayName obrigatorio")
        low = display.strip().lower()
        for prefix in FORBIDDEN_DISPLAY_PREFIXES:
            self.assertFalse(
                low.startswith(prefix),
                f"displayName nao pode comecar com '{prefix}': {display!r}",
            )
        for suffix in FORBIDDEN_DISPLAY_SUFFIXES:
            self.assertFalse(
                low.endswith(suffix),
                f"displayName nao pode terminar com '{suffix}': {display!r}",
            )

        self.assertTrue(isinstance(data.get("description"), str) and data["description"].strip())

        # Logo and suggestedPrompts Marketplace constraints
        self.assertEqual(data.get("logo"), "assets/logo.svg")
        logo_path = PLUGIN_DIR / "assets" / "logo.svg"
        self.assertTrue(logo_path.is_file(), f"Logo SVG ausente: {logo_path}")
        self.assertIn("<svg", logo_path.read_text(encoding="utf-8"))

        prompts = data.get("suggestedPrompts", [])
        self.assertIsInstance(prompts, list)
        self.assertLessEqual(len(prompts), 3, "suggestedPrompts deve ter no maximo 3 itens")

    def test_plugin_bundle_sync_structure_and_permissions(self) -> None:
        ok, diffs = check_plugin(PLUGIN_DIR, repo_root=REPO_ROOT)
        self.assertTrue(ok, f"Drift detectado em plugins/sf-house/: {diffs}")

        # hooks.json must be strictly relative (./scripts/...) without ../ or ${PLUGIN_ROOT}
        hooks_text = (PLUGIN_DIR / "hooks.json").read_text(encoding="utf-8")
        self.assertNotIn("../", hooks_text)
        self.assertNotIn("${PLUGIN_ROOT}", hooks_text)
        self.assertIn("./scripts/hooks/pre_tool_guard.py", hooks_text)
        self.assertIn("./scripts/hooks/post_write_check.py", hooks_text)
        self.assertIn("./scripts/hooks/stop_gate.py", hooks_text)

        # rules/GEMINI.md must not have YAML frontmatter
        gemini_rule = (PLUGIN_DIR / "rules" / "GEMINI.md").read_text(encoding="utf-8")
        self.assertFalse(gemini_rule.startswith("---"), "rules/GEMINI.md nao pode ter frontmatter YAML")

        # 1st-level skills: name == folder name, and no misplaced nested SKILL.md
        all_skill_mds = sorted((PLUGIN_DIR / "skills").rglob("SKILL.md"))
        self.assertGreater(len(all_skill_mds), 0)
        for smd in all_skill_mds:
            rel = smd.relative_to(PLUGIN_DIR / "skills")
            self.assertEqual(
                len(rel.parts),
                2,
                f"SKILL.md aninhado nao permitido no bundle: {rel.as_posix()}",
            )
            match = FRONTMATTER_RE.match(smd.read_text(encoding="utf-8"))
            self.assertIsNotNone(match, f"Frontmatter ausente em {smd}")
            fm = yaml.safe_load(match.group(1))
            self.assertEqual(fm.get("name"), smd.parent.name)

        # All bundled scripts under scripts/ must have 0755 permissions
        script_files = [p for p in (PLUGIN_DIR / "scripts").rglob("*") if p.is_file()]
        self.assertGreater(len(script_files), 0)
        for sf in script_files:
            mode = stat.S_IMODE(sf.stat().st_mode)
            self.assertEqual(mode, 0o755, f"Script sem permissao 0755: {sf} (atual: {oct(mode)})")

    def test_bundled_hooks_smoke_from_plugin_cwd(self) -> None:
        """Run commands declared in plugins/sf-house/hooks.json with cwd=plugins/sf-house/."""
        hooks_cfg = json.loads((PLUGIN_DIR / "hooks.json").read_text(encoding="utf-8"))
        pre_cmd = hooks_cfg["sh-pre-tool-guard"]["PreToolUse"][0]["hooks"][0]["command"]
        post_cmd = hooks_cfg["sh-post-write-check"]["PostToolUse"][0]["hooks"][0]["command"]
        stop_cmd = hooks_cfg["sh-stop-gate"]["Stop"][0]["command"]

        with tempfile.TemporaryDirectory(prefix="sh_client_ws_") as tmp_ws:
            ws = Path(tmp_ws)

            # 1. PreToolUse denies protected .agents/hooks.json inside client workspace
            pre_deny = subprocess.run(
                shlex.split(pre_cmd),
                cwd=str(PLUGIN_DIR),
                input=json.dumps(
                    {
                        "workspacePaths": [str(ws)],
                        "cwd": str(ws),
                        "toolCall": {
                            "name": "write_file",
                            "args": {"Path": str(ws / ".agents" / "hooks.json"), "Content": "{}"},
                        },
                    }
                ),
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(pre_deny.returncode, 0, pre_deny.stderr)
            self.assertEqual(json.loads(pre_deny.stdout)["decision"], "deny")

            # 2. PreToolUse allows normal file write
            pre_allow = subprocess.run(
                shlex.split(pre_cmd),
                cwd=str(PLUGIN_DIR),
                input=json.dumps(
                    {
                        "workspacePaths": [str(ws)],
                        "cwd": str(ws),
                        "toolCall": {
                            "name": "write_file",
                            "args": {"Path": str(ws / "src" / "app.py"), "Content": "print(1)\n"},
                        },
                    }
                ),
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(pre_allow.returncode, 0, pre_allow.stderr)
            self.assertEqual(json.loads(pre_allow.stdout)["decision"], "allow")

            # 3. PostToolUse validates ACID doc using bundled validate-handoff.mjs
            bad_doc = ws / "docs" / "ADR.md"
            bad_doc.parent.mkdir(parents=True, exist_ok=True)
            bad_doc.write_text("# ADR sem frontmatter\n", encoding="utf-8")
            post_res = subprocess.run(
                shlex.split(post_cmd),
                cwd=str(PLUGIN_DIR),
                input=json.dumps(
                    {
                        "workspacePaths": [str(ws)],
                        "cwd": str(ws),
                        "toolCall": {"name": "write_file", "args": {"Path": str(bad_doc)}},
                    }
                ),
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(post_res.returncode, 0, post_res.stderr)
            post_out = json.loads(post_res.stdout)
            self.assertIn("overwriteResult", post_out)
            self.assertIn("REPROVOU", post_out["overwriteResult"])

            # 4. Stop hook gracefully returns {"decision": "stop"} when workspace has no .agents/
            env = dict(os.environ)
            env.pop("SH_STOP_GATE_AGENTS_DIR", None)
            stop_res = subprocess.run(
                shlex.split(stop_cmd),
                cwd=str(PLUGIN_DIR),
                env=env,
                input=json.dumps(
                    {
                        "workspacePaths": [str(ws)],
                        "cwd": str(ws),
                        "conversationId": "smoke-no-agents",
                        "terminationReason": "NO_TOOL_CALL",
                        "fullyIdle": True,
                    }
                ),
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            self.assertEqual(stop_res.returncode, 0, stop_res.stderr)
            self.assertEqual(json.loads(stop_res.stdout)["decision"], "stop")

    def test_build_plugin_idempotent_in_temp_dir_and_agy_strict_validate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="sh_plugin_test_") as tmp:
            out_dir = Path(tmp) / "sf-house"
            summary = build_plugin(out_dir, repo_root=REPO_ROOT)

            self.assertEqual(summary["agents"], 12)
            self.assertGreaterEqual(summary["rules"], 2)
            self.assertGreater(summary["skills"], 0)
            self.assertTrue(summary["has_logo"])
            self.assertTrue(summary["has_hooks"])
            self.assertTrue(summary["has_mcp"])

            ok, diffs = check_plugin(out_dir, repo_root=REPO_ROOT)
            self.assertTrue(ok, f"Drift inesperado no bundle temporario: {diffs}")

        # Validate committed plugins/sf-house with agy CLI when installed
        if shutil.which("agy"):
            proc = subprocess.run(
                ["agy", "plugin", "validate", "--strict", "--json", "./plugins/sf-house"],
                cwd=str(REPO_ROOT),
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"agy plugin validate --strict falhou:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
            )
            report = json.loads(proc.stdout)
            self.assertEqual(report.get("name"), "sf-house")
            findings = report.get("findings", [])
            errors_or_warnings = [
                f for f in findings if isinstance(f, dict) and f.get("severity") in ("error", "warning")
            ]
            self.assertEqual(errors_or_warnings, [], f"Erros/warnings inesperados: {errors_or_warnings}")
            self.assertEqual(findings, [], f"Findings inesperados (incluindo notes): {findings}")

            comps = report.get("components", {})
            self.assertEqual(comps.get("agents"), 12)
            self.assertGreater(comps.get("skills", 0), 0)
            self.assertGreaterEqual(comps.get("rules", 0), 2)
            self.assertGreaterEqual(comps.get("hooks", 0), 1)
            self.assertGreaterEqual(comps.get("mcpServers", 0), 1)


if __name__ == "__main__":
    unittest.main()
