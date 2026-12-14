"""Validator v2: Prompt, Template & Parameter Versioning Alongside Code.

Checks:
- All YAML contracts (telemetry, graphs, plugins, squads) declare an explicit `version` field.
- No remote unversioned prompt/template URLs (http:// or https://) inside contracts.
- Optional inference parameters (`temperature`, `top_p`) when declared are numeric and within valid bounds.
- When running inside a Git repository (`--check-git`, enabled by default), verifies that
  contract files under `.agents/` are tracked by Git (no untracked floating prompts/contracts).
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import re
import subprocess
import sys

from common import Finding, GateResult, discover_contracts, load_yaml_file

REMOTE_URL_RE = re.compile(r"https?://", re.IGNORECASE)
SEMVER_LIKE_RE = re.compile(r"^\d+\.\d+(\.\d+)?(-[a-zA-Z0-9._-]+)?$")

METADATA_KEY_BY_GROUP = {
    "telemetry": "telemetry_metadata",
    "graphs": "graph_metadata",
    "plugins": "plugin_metadata",
    "squads": "squad_metadata",
}


def _git_tracked_files(repo_root: Path) -> set[Path] | None:
    try:
        proc = subprocess.run(
            ["git", "ls-files"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    return {(repo_root / line.strip()).resolve() for line in proc.stdout.splitlines() if line.strip()}


def _check_inference_params(path: Path, params: dict, context: str, findings: list[Finding]) -> None:
    if "temperature" in params:
        temp = params["temperature"]
        if not isinstance(temp, (int, float)) or not (0.0 <= float(temp) <= 2.0):
            findings.append(
                Finding("v2", "ERROR", str(path), "v2.invalid_temperature", f"{context}: temperature deve estar entre 0.0 e 2.0.")
            )
    if "top_p" in params:
        top_p = params["top_p"]
        if not isinstance(top_p, (int, float)) or not (0.0 < float(top_p) <= 1.0):
            findings.append(
                Finding("v2", "ERROR", str(path), "v2.invalid_top_p", f"{context}: top_p deve estar entre (0.0, 1.0].")
            )


def validate_v2(agents_dir: Path, check_git: bool = True) -> GateResult:
    findings: list[Finding] = []
    contracts = discover_contracts(agents_dir)
    checked = 0

    repo_root = agents_dir.resolve().parent
    tracked = _git_tracked_files(repo_root) if check_git else None

    for group, paths in contracts.items():
        meta_key = METADATA_KEY_BY_GROUP[group]
        for path in paths:
            checked += 1
            if tracked is not None and path.resolve() not in tracked:
                findings.append(
                    Finding(
                        "v2",
                        "ERROR",
                        str(path),
                        "v2.untracked_contract",
                        "Contrato/prompt não versionado no Git (adicione via git add/commit).",
                    )
                )

            data, err = load_yaml_file(path)
            if err or data is None:
                findings.append(Finding("v2", "ERROR", str(path), "v2.yaml_parse", err or "YAML inválido"))
                continue

            meta = data.get(meta_key) or {}
            version = str(meta.get("version", "")).strip()
            if not version or not SEMVER_LIKE_RE.match(version):
                findings.append(
                    Finding(
                        "v2",
                        "ERROR",
                        str(path),
                        "v2.missing_version",
                        f"{meta_key}.version deve declarar versão explícita (ex.: '1.0' ou '1.0.0').",
                    )
                )

            # Check for remote unversioned prompt references
            serialized = json.dumps(data, ensure_ascii=False)
            for key in ("prompt_ref", "template_ref", "system_prompt_ref"):
                if key in serialized and REMOTE_URL_RE.search(serialized):
                    findings.append(
                        Finding(
                            "v2",
                            "ERROR",
                            str(path),
                            "v2.remote_prompt_url",
                            f"Referência remota HTTP/HTTPS detectada em {key}; prompts devem ser versionados no repositório.",
                        )
                    )
                    break

            if isinstance(data.get("model_params"), dict):
                _check_inference_params(path, data["model_params"], "model_params", findings)

            if group == "graphs":
                for node in data.get("nodes") or []:
                    if isinstance(node.get("model_params"), dict):
                        _check_inference_params(path, node["model_params"], f"node '{node.get('id', '?')}'", findings)

    return GateResult(gate="v2", is_hard_blocker=False, passed=len(findings) == 0, checked_files=checked, findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador v2: versionamento de prompts, templates e parâmetros com o código.")
    parser.add_argument("--agents-dir", type=Path, default=Path(".agents"))
    parser.add_argument("--no-git", action="store_true", help="Desabilita verificação de rastreamento Git.")
    args = parser.parse_args()
    result = validate_v2(args.agents_dir, check_git=not args.no_git)
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())

