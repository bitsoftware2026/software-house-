"""Parity and quality tests between projects/landpages/ and evals/landpages/."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATORS_DIR = REPO_ROOT / "control-plane" / "validators"
if str(VALIDATORS_DIR) not in sys.path:
    sys.path.insert(0, str(VALIDATORS_DIR))

from check_eval_datasets import validate_eval_datasets  # noqa: E402

PROJECTS_LANDPAGES = REPO_ROOT / "projects" / "landpages"
EVALS_LANDPAGES = REPO_ROOT / "evals" / "landpages"
EVALS_HOUSE = REPO_ROOT / "evals" / "software-house"

CANONICAL_LANDPAGE_NICHES = (
    "accountech",
    "autotech",
    "beauttech",
    "comtech",
    "criatech",
    "customer",
    "edutech",
    "financas",
    "fintech",
    "govtech",
    "healttech",
    "legaltech",
    "logtech",
    "martech",
    "retailtech",
)

NEW_VERTICALS = ("autotech", "beauttech", "financas", "govtech", "logtech", "retailtech")


def _discover_eval_niches() -> list[str]:
    """List only non-hidden subdirectories in evals/landpages/."""
    if not EVALS_LANDPAGES.is_dir():
        return []
    return sorted(
        p.name
        for p in EVALS_LANDPAGES.iterdir()
        if p.is_dir() and not p.name.startswith(".")
    )


def _discover_landpage_niches() -> list[str]:
    """Discover local landpage niches when present, or fall back to canonical + eval niches in clean CI clones."""
    if PROJECTS_LANDPAGES.is_dir():
        return sorted(
            p.name
            for p in PROJECTS_LANDPAGES.iterdir()
            if p.is_dir() and not p.name.startswith(".")
        )
    return sorted(set(CANONICAL_LANDPAGE_NICHES) | set(_discover_eval_niches()))


class TestEvalParity(unittest.TestCase):
    def test_software_house_eval_suite_approved(self) -> None:
        report = validate_eval_datasets(EVALS_HOUSE)
        self.assertEqual(report["decision"], "APPROVED", f"Erros em evals/software-house: {report['errors']}")

    def test_every_landpage_niche_has_approved_evals(self) -> None:
        niches = _discover_landpage_niches()
        self.assertGreaterEqual(len(niches), 15)
        for niche in CANONICAL_LANDPAGE_NICHES:
            self.assertIn(niche, niches, f"Vertical canônica ausente: {niche}")
        for niche in NEW_VERTICALS:
            self.assertIn(niche, niches, f"Vertical esperada ausente: {niche}")

        if PROJECTS_LANDPAGES.is_dir():
            eval_niches = _discover_eval_niches()
            self.assertEqual(
                set(niches),
                set(eval_niches),
                f"Paridade 1:1 quebrada entre projects/landpages/ ({niches}) e evals/landpages/ ({eval_niches})",
            )

        for niche in niches:
            eval_dir = EVALS_LANDPAGES / niche
            self.assertTrue(eval_dir.is_dir(), f"Dataset de eval ausente para nicho '{niche}': {eval_dir}")
            report = validate_eval_datasets(eval_dir)
            self.assertEqual(
                report["decision"],
                "APPROVED",
                f"Eval reprovado para '{niche}': {report['errors']}",
            )

    def test_clean_clone_fallback_when_projects_landpages_missing(self) -> None:
        missing_dir = REPO_ROOT / "projects" / "__nonexistent_landpages_ci__"
        with patch.object(sys.modules[__name__], "PROJECTS_LANDPAGES", missing_dir):
            niches = _discover_landpage_niches()
            expected = sorted(set(CANONICAL_LANDPAGE_NICHES) | set(_discover_eval_niches()))
            self.assertEqual(niches, expected)
            self.assertGreaterEqual(len(niches), 15)
            for niche in niches:
                eval_dir = EVALS_LANDPAGES / niche
                self.assertTrue(eval_dir.is_dir(), f"Dataset de eval ausente no fallback CI para '{niche}': {eval_dir}")
                report = validate_eval_datasets(eval_dir)
                self.assertEqual(
                    report["decision"],
                    "APPROVED",
                    f"Eval reprovado no fallback CI para '{niche}': {report['errors']}",
                )

    def test_new_verticals_have_unique_domain_specific_inputs(self) -> None:
        for niche in NEW_VERTICALS:
            golden_path = EVALS_LANDPAGES / niche / "golden_set.jsonl"
            rows = [
                json.loads(line)
                for line in golden_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            inputs = [r["input"] for r in rows]
            self.assertEqual(
                len(inputs),
                len(set(inputs)),
                f"Inputs duplicados encontrados em {golden_path}",
            )


if __name__ == "__main__":
    unittest.main()
