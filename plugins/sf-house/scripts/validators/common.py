"""Shared types and helpers for Control Plane pre-production validators."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
import json
import yaml


@dataclass(frozen=True)
class Finding:
    gate: str
    severity: str  # "BLOCKER" | "ERROR" | "WARNING"
    file: str
    rule: str
    message: str


@dataclass
class GateResult:
    gate: str
    is_hard_blocker: bool
    passed: bool
    checked_files: int = 0
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate": self.gate,
            "is_hard_blocker": self.is_hard_blocker,
            "passed": self.passed,
            "checked_files": self.checked_files,
            "findings": [asdict(f) for f in self.findings],
        }


def load_yaml_file(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    """Load a YAML file safely and ensure the root object is a mapping."""
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - defensive
        return None, f"Falha ao parsear YAML: {exc}"
    if not isinstance(raw, dict):
        return None, "Raiz do YAML deve ser um mapeamento (objeto)."
    return raw, None


def load_json_file(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    """Load a JSON file safely and ensure the root object is a mapping."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # pragma: no cover - defensive
        return None, f"Falha ao parsear JSON: {exc}"
    if not isinstance(raw, dict):
        return None, "Raiz do JSON deve ser um objeto."
    return raw, None


def discover_contracts(agents_dir: Path) -> dict[str, list[Path]]:
    """Discover YAML contracts in .agents/{telemetry,graphs,plugins,squads}."""
    return {
        "telemetry": sorted((agents_dir / "telemetry").glob("*.yaml"))
        if (agents_dir / "telemetry").exists()
        else [],
        "graphs": sorted((agents_dir / "graphs").glob("*.graph.yaml"))
        if (agents_dir / "graphs").exists()
        else [],
        "plugins": sorted((agents_dir / "plugins").glob("*/plugin.yaml"))
        if (agents_dir / "plugins").exists()
        else [],
        "squads": sorted((agents_dir / "squads").glob("*.yaml"))
        if (agents_dir / "squads").exists()
        else [],
    }

