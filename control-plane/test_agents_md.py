"""Deterministic unit tests for Antigravity CLI native agent files (.agents/agents/*.md)."""

from __future__ import annotations

from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
import yaml

CONTROL_PLANE = Path(__file__).resolve().parent
REPO_ROOT = CONTROL_PLANE.parent
AGENTS_ROOT = REPO_ROOT / ".agents"
AGENTS_DIR = AGENTS_ROOT / "agents"

sys.path.insert(0, str(CONTROL_PLANE / "scripts"))

from sync_agents_md import (
    AGENT_SPECS,
    ALLOWED_TOOLS,
    GENERATED_BANNER,
    VALID_COMMAND_POLICIES,
    sync_agents,
)

KEBAB_CASE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _parse_frontmatter(md_path: Path) -> tuple[dict, str]:
    raw = md_path.read_text(encoding="utf-8")
    if not raw.startswith("---\n"):
        raise AssertionError(f"{md_path}: linha 1 deve iniciar com '---' (YAML frontmatter).")
    parts = raw.split("---", 2)
    if len(parts) != 3:
        raise AssertionError(f"{md_path}: frontmatter YAML sem delimitador de fechamento '---'.")
    fm = yaml.safe_load(parts[1])
    if not isinstance(fm, dict):
        raise AssertionError(f"{md_path}: frontmatter YAML deve ser um mapeamento.")
    return fm, parts[2]


class TestNativeAgentsMarkdown(unittest.TestCase):
    def test_all_expected_agents_exist_at_depth_one(self) -> None:
        expected_names = sorted(spec.name for spec in AGENT_SPECS)
        found_names = sorted(p.stem for p in AGENTS_DIR.glob("*.md"))
        self.assertEqual(found_names, expected_names)
        self.assertEqual(len(found_names), 12)

    def test_frontmatter_schema_tools_and_policies(self) -> None:
        dev_sandbox = {"carol", "rj"}
        mcp_enabled = {"carol", "rj", "daryl", "glenn"}
        active_comms = {"judith", "rick", "carol", "rj", "daryl"}

        for spec in AGENT_SPECS:
            md_path = AGENTS_DIR / f"{spec.name}.md"
            fm, remainder = _parse_frontmatter(md_path)

            # Banner must appear strictly AFTER closing ---
            self.assertTrue(
                remainder.lstrip("\r\n").startswith(GENERATED_BANNER),
                f"{md_path}: comentário gerado deve aparecer logo após o fechamento '---'.",
            )

            # Required identity & routing fields
            name = fm.get("name")
            self.assertIsInstance(name, str)
            self.assertRegex(name, KEBAB_CASE_RE)
            self.assertEqual(name, md_path.stem)

            desc = fm.get("description")
            self.assertIsInstance(desc, str)
            self.assertGreater(len(desc.strip()), 20)

            self.assertIsInstance(fm.get("mainAgent"), bool)
            self.assertIsInstance(fm.get("subagent"), bool)
            self.assertTrue(fm["mainAgent"])
            self.assertTrue(fm["subagent"])

            # Claude Code legacy field must NOT exist
            self.assertNotIn("permissionMode", fm)

            # inheritMcp policy
            self.assertIsInstance(fm.get("inheritMcp"), bool)
            self.assertEqual(fm["inheritMcp"], name in mcp_enabled)

            # Tools allowlist (no unmapped tools like update_steps)
            tools = fm.get("tools")
            self.assertIsInstance(tools, list)
            self.assertGreater(len(tools), 0)
            for tool in tools:
                self.assertIn(tool, ALLOWED_TOOLS, f"{md_path}: tool não mapeada/inválida '{tool}'.")
            self.assertNotIn("update_steps", tools)

            if name in active_comms:
                self.assertIn("send_message", tools, f"{md_path}: deve possuir 'send_message'.")

            if name not in {"carol", "rj", "daryl"}:
                self.assertNotIn("run_command", tools, f"{md_path}: papel não-dev não deve ter 'run_command'.")

            # Command execution policy
            policy = fm.get("commandExecutionPolicy")
            self.assertIn(policy, VALID_COMMAND_POLICIES)
            if name in dev_sandbox:
                self.assertEqual(policy, "sandbox")
            else:
                self.assertEqual(policy, "off")

    def test_all_skill_references_exist_with_valid_frontmatter(self) -> None:
        for spec in AGENT_SPECS:
            md_path = AGENTS_DIR / f"{spec.name}.md"
            fm, _ = _parse_frontmatter(md_path)
            skills = fm.get("skills")
            self.assertIsInstance(skills, list)

            for rel_skill in skills:
                self.assertIsInstance(rel_skill, str)
                self.assertTrue(
                    rel_skill.startswith("skills/"),
                    f"{md_path}: caminho de skill '{rel_skill}' deve ser relativo sob .agents/ (ex.: 'skills/...').",
                )
                skill_dir = AGENTS_ROOT / rel_skill
                skill_file = skill_dir / "SKILL.md"
                self.assertTrue(
                    skill_file.is_file(),
                    f"{md_path}: skill referenciada não encontrada em {skill_file}.",
                )
                skill_fm, _ = _parse_frontmatter(skill_file)
                self.assertIsInstance(skill_fm.get("name"), str, f"{skill_file}: frontmatter exige 'name'.")
                self.assertTrue(skill_fm["name"].strip(), f"{skill_file}: 'name' não pode ser vazio.")
                self.assertIsInstance(skill_fm.get("description"), str, f"{skill_file}: frontmatter exige 'description'.")
                self.assertTrue(skill_fm["description"].strip(), f"{skill_file}: 'description' não pode ser vazio.")

    def test_sync_is_in_sync_and_idempotent_including_marco(self) -> None:
        # 1) Repo real está sincronizado (--check)
        processed, drifted = sync_agents(AGENTS_DIR, check_only=True)
        self.assertEqual(len(processed), 12)
        self.assertEqual(drifted, [], f"Agentes desatualizados: {drifted}")

        # 2) Dupla execução em diretório temporário é 100% idempotente (incluindo marco.md in-place)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_agents = Path(tmp) / "agents"
            shutil.copytree(AGENTS_DIR, tmp_agents)

            # Simula marco.md com frontmatter legado antes da 1ª execução
            marco_path = tmp_agents / "marco.md"
            marco_path.write_text(
                "---\nname: marco-engenheiro-prompt\ndescription: legado\n---\n\nCorpo original do Marco.\n",
                encoding="utf-8",
            )

            _, drifted_1 = sync_agents(tmp_agents, check_only=False)
            self.assertIn(marco_path, drifted_1)
            snap_1 = {p.name: p.read_text(encoding="utf-8") for p in tmp_agents.glob("*.md")}

            _, drifted_2 = sync_agents(tmp_agents, check_only=False)
            self.assertEqual(drifted_2, [])
            snap_2 = {p.name: p.read_text(encoding="utf-8") for p in tmp_agents.glob("*.md")}
            self.assertEqual(snap_1, snap_2)

            # Garante que marco.md manteve corpo sem duplicar banner/frontmatter
            marco_final = snap_2["marco.md"]
            self.assertEqual(marco_final.count(GENERATED_BANNER), 1)
            self.assertIn("Corpo original do Marco.", marco_final)


if __name__ == "__main__":
    unittest.main()
