"""Deterministic builder for the self-contained Antigravity plugin bundle.

Packages the Software House governance layer (.agents/ + root GEMINI.md +
control-plane hooks/validators) into a self-contained plugin directory at
`plugins/sf-house/` ready for `agy plugin validate --strict` and
`agy plugin install`.

Layout generated at `<output>` (default: `plugins/sf-house`):
  plugin.json
  assets/logo.svg
  agents/*.md
  rules/GEMINI.md
  rules/*.md
  skills/<skill-name>/SKILL.md (+ internal references/scripts)
  mcp_config.json
  hooks.json               (portable `./scripts/hooks/...` commands)
  scripts/hooks/*.py       (0755 bundled hook wrappers)
  scripts/validators/*.py  (0755 bundled deterministic validators)
  scripts/validators/validate-handoff.mjs (0755 ACID handoff validator)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = REPO_ROOT / "plugins" / "sf-house"

PLUGIN_MANIFEST: dict[str, Any] = {
    "$schema": "https://antigravity.google/schemas/v1/plugin.json",
    "name": "sf-house",
    "displayName": "Software House Governanca",
    "version": "1.0.0",
    "description": (
        "Governanca de engenharia, agentes RBAC, skills modulares e quality gates "
        "deterministas para entrega de software."
    ),
    "logo": "assets/logo.svg",
    "author": {
        "name": "Software House SF",
    },
    "suggestedPrompts": [
        "Inicie a Fase 0 (Discovery) de um novo projeto com @morgan",
        "Audite a arquitetura e os bloqueadores c1/v1/f1/f2/v2 com @judith",
        "Estruture o backlog e criterios Gherkin (BDD) com @rosita",
    ],
}

PLUGIN_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" aria-label="Software House SF">
  <rect width="64" height="64" rx="14" fill="#0F172A"/>
  <path d="M16 42V22l16-9 16 9v20l-16 9-16-9z" fill="none" stroke="#38BDF8" stroke-width="3" stroke-linejoin="round"/>
  <path d="M24 33l6 6 12-14" fill="none" stroke="#22C55E" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

# Map workspace hook command paths to portable relative paths inside the plugin bundle
HOOK_CMD_REWRITES = {
    "../control-plane/hooks/pre_tool_guard.py": "./scripts/hooks/pre_tool_guard.py",
    "../control-plane/hooks/post_write_check.py": "./scripts/hooks/post_write_check.py",
    "../control-plane/hooks/stop_gate.py": "./scripts/hooks/stop_gate.py",
}

# Category folders under .agents/skills/ whose child skills are promoted to 1st level
PROMOTED_SKILL_CATEGORIES = ("desenvolvimento", "dev")

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)


def _split_frontmatter(text: str) -> tuple[dict[str, Any] | None, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, text
    fm_data = yaml.safe_load(match.group(1))
    body = text[match.end() :]
    return (fm_data if isinstance(fm_data, dict) else {}), body


def _rewrite_hooks_json(src_path: Path) -> dict[str, Any]:
    raw = json.loads(src_path.read_text(encoding="utf-8"))

    def _walk(node: Any) -> Any:
        if isinstance(node, dict):
            out: dict[str, Any] = {}
            for k, v in node.items():
                if k == "command" and isinstance(v, str):
                    cmd = v
                    for old, new in HOOK_CMD_REWRITES.items():
                        cmd = cmd.replace(old, new)
                    out[k] = cmd
                else:
                    out[k] = _walk(v)
            return out
        if isinstance(node, list):
            return [_walk(item) for item in node]
        return node

    return _walk(raw)


def _rewrite_agent_skills(text: str) -> str:
    """Rewrite category-prefixed skill paths in agent frontmatter to 1st-level plugin paths."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return text
    fm_text = match.group(1)
    body = text[match.end() :]

    def _rewrite_line(line: str) -> str:
        for cat in PROMOTED_SKILL_CATEGORIES:
            prefix = f"skills/{cat}/"
            if prefix in line:
                line = line.replace(prefix, "skills/")
        return line

    rewritten_fm = "\n".join(_rewrite_line(line) for line in fm_text.splitlines())
    return f"---\n{rewritten_fm}\n---\n{body}"


def _normalize_rule_markdown(text: str) -> str:
    """Ensure rule frontmatter never uses YAML arrays for `globs` (must be comma-separated string)."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return text
    fm_data = yaml.safe_load(match.group(1))
    if not isinstance(fm_data, dict) or not isinstance(fm_data.get("globs"), list):
        return text
    fm_data["globs"] = ", ".join(str(item).strip() for item in fm_data["globs"] if str(item).strip())
    dumped = yaml.safe_dump(fm_data, sort_keys=False, allow_unicode=True).strip()
    body = text[match.end() :]
    return f"---\n{dumped}\n---\n{body}"


def _strip_frontmatter(text: str) -> str:
    _, body = _split_frontmatter(text)
    return body.lstrip("\r\n")


def _discover_first_level_skills(skills_src: Path) -> list[Path]:
    """Return 1st-level skill directories (direct children + promoted category children)."""
    skill_dirs: list[Path] = []
    if not skills_src.exists():
        return skill_dirs

    for child in sorted(skills_src.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if (child / "SKILL.md").is_file():
            skill_dirs.append(child)
        elif child.name in PROMOTED_SKILL_CATEGORIES:
            for sub in sorted(child.iterdir()):
                if sub.is_dir() and not sub.name.startswith(".") and (sub / "SKILL.md").is_file():
                    skill_dirs.append(sub)

    return sorted(skill_dirs, key=lambda p: p.name)


def _copy_skill_dir(src_dir: Path, dst_dir: Path, *, rename_nested_skill_md: bool = True) -> None:
    """Copy a skill directory cleanly, validating 1st-level SKILL.md name == folder name."""
    skill_md = src_dir / "SKILL.md"
    fm, _ = _split_frontmatter(skill_md.read_text(encoding="utf-8"))
    declared_name = (fm or {}).get("name")
    if declared_name != dst_dir.name:
        raise ValueError(
            f"Skill '{skill_md}' declara name={declared_name!r}, diferente da pasta '{dst_dir.name}'."
        )

    dst_dir.mkdir(parents=True, exist_ok=True)
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__pycache__")
        rel_root = Path(root).relative_to(src_dir)
        target_root = dst_dir / rel_root
        target_root.mkdir(parents=True, exist_ok=True)
        for fname in sorted(files):
            if fname.startswith(".") or fname.endswith((".pyc", ".pyo")):
                continue
            src_file = Path(root) / fname
            out_name = fname
            if rename_nested_skill_md and rel_root != Path(".") and fname == "SKILL.md":
                out_name = "GUIDE.md"
            dst_file = target_root / out_name
            shutil.copy2(src_file, dst_file)
            if "scripts" in rel_root.parts:
                os.chmod(dst_file, 0o755)


def build_plugin(output_dir: Path, repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    """Build the self-contained plugin bundle into `output_dir`."""
    agents_src = repo_root / ".agents"
    hooks_src = repo_root / "control-plane" / "hooks"
    validators_src = repo_root / "control-plane" / "validators"
    handoff_validator_src = repo_root / "knowledge" / "documents" / "validate-handoff.mjs"
    root_gemini_md = repo_root / "GEMINI.md"

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. plugin.json (official schema v1 fields only) + assets/logo.svg
    (output_dir / "plugin.json").write_text(
        json.dumps(PLUGIN_MANIFEST, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    assets_dst = output_dir / "assets"
    assets_dst.mkdir(parents=True, exist_ok=True)
    (assets_dst / "logo.svg").write_text(PLUGIN_LOGO_SVG, encoding="utf-8")

    # 2. agents/*.md (12 native agents with internal plugin skill paths)
    agents_dst = output_dir / "agents"
    agents_dst.mkdir(parents=True, exist_ok=True)
    agent_files = sorted((agents_src / "agents").glob("*.md"))
    for af in agent_files:
        rewritten = _rewrite_agent_skills(af.read_text(encoding="utf-8"))
        (agents_dst / af.name).write_text(rewritten, encoding="utf-8")

    # 3. rules/GEMINI.md (no YAML frontmatter) + rules/*.md (normalized globs)
    rules_dst = output_dir / "rules"
    rules_dst.mkdir(parents=True, exist_ok=True)
    rules_count = 0
    if root_gemini_md.exists():
        gemini_clean = _strip_frontmatter(root_gemini_md.read_text(encoding="utf-8"))
        (rules_dst / "GEMINI.md").write_text(gemini_clean, encoding="utf-8")
        rules_count += 1
    for rf in sorted((agents_src / "rules").glob("*.md")):
        normalized = _normalize_rule_markdown(rf.read_text(encoding="utf-8"))
        (rules_dst / rf.name).write_text(normalized, encoding="utf-8")
        rules_count += 1

    # 4. skills/<name>/SKILL.md (1st-level skills with name == folder)
    skills_dst = output_dir / "skills"
    skills_dst.mkdir(parents=True, exist_ok=True)
    skill_dirs = _discover_first_level_skills(agents_src / "skills")
    seen_names: set[str] = set()
    for sdir in skill_dirs:
        if sdir.name in seen_names:
            raise ValueError(f"Colisão de nome de skill ao empacotar plugin: '{sdir.name}'")
        seen_names.add(sdir.name)
        _copy_skill_dir(sdir, skills_dst / sdir.name, rename_nested_skill_md=True)

    # 5. mcp_config.json
    mcp_src = agents_src / "mcp_config.json"
    if mcp_src.exists():
        shutil.copy2(mcp_src, output_dir / "mcp_config.json")

    # 6. hooks.json (portable `./scripts/...` only) + 0755 bundled scripts
    hooks_json_src = agents_src / "hooks.json"
    if hooks_json_src.exists():
        portable_hooks = _rewrite_hooks_json(hooks_json_src)
        (output_dir / "hooks.json").write_text(
            json.dumps(portable_hooks, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    bundled_hooks_dst = output_dir / "scripts" / "hooks"
    bundled_hooks_dst.mkdir(parents=True, exist_ok=True)
    for py_file in sorted(hooks_src.glob("*.py")):
        dst_file = bundled_hooks_dst / py_file.name
        shutil.copy2(py_file, dst_file)
        os.chmod(dst_file, 0o755)

    bundled_val_dst = output_dir / "scripts" / "validators"
    bundled_val_dst.mkdir(parents=True, exist_ok=True)
    for py_file in sorted(validators_src.glob("*.py")):
        if py_file.name.startswith("test_"):
            continue
        dst_file = bundled_val_dst / py_file.name
        shutil.copy2(py_file, dst_file)
        os.chmod(dst_file, 0o755)

    if handoff_validator_src.exists():
        dst_mjs = bundled_val_dst / handoff_validator_src.name
        shutil.copy2(handoff_validator_src, dst_mjs)
        os.chmod(dst_mjs, 0o755)

    return {
        "output_dir": str(output_dir),
        "agents": len(agent_files),
        "rules": rules_count,
        "skills": len(skill_dirs),
        "has_logo": (assets_dst / "logo.svg").exists(),
        "has_hooks": (output_dir / "hooks.json").exists(),
        "has_mcp": (output_dir / "mcp_config.json").exists(),
    }


def _tree_digest(root: Path) -> dict[str, tuple[str, bool]]:
    """Map relative POSIX path -> (sha256, is_executable_for_scripts)."""
    digests: dict[str, tuple[str, bool]] = {}
    if not root.exists():
        return digests
    for path in sorted(root.rglob("*")):
        if path.is_file():
            rel = path.relative_to(root).as_posix()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            is_exec = bool(path.stat().st_mode & 0o111) if rel.startswith("scripts/") else False
            digests[rel] = (digest, is_exec)
    return digests


def check_plugin(output_dir: Path, repo_root: Path = REPO_ROOT) -> tuple[bool, list[str]]:
    if not output_dir.exists():
        return False, [f"Diretório de plugin não encontrado: {output_dir}"]
    with tempfile.TemporaryDirectory(prefix="sh_plugin_check_") as tmp:
        expected_dir = Path(tmp) / "sf-house"
        build_plugin(expected_dir, repo_root=repo_root)
        actual = _tree_digest(output_dir)
        expected = _tree_digest(expected_dir)

    diffs: list[str] = []
    for key in sorted(set(actual) | set(expected)):
        if key not in actual:
            diffs.append(f"Ausente no bundle: {key}")
        elif key not in expected:
            diffs.append(f"Arquivo extra no bundle: {key}")
        elif actual[key][0] != expected[key][0]:
            diffs.append(f"Conteúdo divergente: {key}")
        elif actual[key][1] != expected[key][1]:
            diffs.append(f"Permissão executável divergente (esperado 0755): {key}")
    return len(diffs) == 0, diffs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Monta ou verifica o bundle autocontido do plugin Antigravity."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Diretório de saída do plugin (padrão: plugins/sf-house)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verifica se o diretório de saída está sincronizado sem sobrescrever.",
    )
    args = parser.parse_args(argv)

    if args.check:
        ok, diffs = check_plugin(args.output)
        if not ok:
            print(json.dumps({"status": "DRIFT", "diffs": diffs}, indent=2, ensure_ascii=False))
            return 1
        print(json.dumps({"status": "OK", "output_dir": str(args.output)}, indent=2, ensure_ascii=False))
        return 0

    summary = build_plugin(args.output)
    print(json.dumps({"status": "BUILT", **summary}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
