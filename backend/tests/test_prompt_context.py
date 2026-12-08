"""
Tests for per-jurisdiction prompt context (lib/prompt_context.py + prompts/jurisdiction_context.yaml).

Guards against two regressions:
- a jurisdiction-context placeholder left unfilled in a rendered prompt
- one jurisdiction's legal context (e.g. NY Article 23-A) leaking into another's prompt
"""

import re
from pathlib import Path

import pytest
import yaml

from lib.jurisdictions import VALID_JURISDICTIONS
from lib.prompt_context import jurisdiction_prompt_vars, render_jurisdiction_context

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"
CONTEXT_KEYS = set(yaml.safe_load((PROMPTS_DIR / "jurisdiction_context.yaml").read_text())["_default"])
PLACEHOLDER_RE = re.compile(r"\{(" + "|".join(sorted(CONTEXT_KEYS | {"jurisdiction_full_name", "jurisdiction_full_name_upper"})) + r")\}")

PROMPT_FILES = [
    "compliance_issues.yaml",
    "tournament.yaml",
    "topic_classification.yaml",
    "issue_configs/criminal_history_barrier.yaml",
    "issue_configs/good_moral_character.yaml",
    "issue_configs/english_only.yaml",
]


@pytest.mark.parametrize("jurisdiction", VALID_JURISDICTIONS)
def test_every_jurisdiction_defines_every_key(jurisdiction):
    values = jurisdiction_prompt_vars(jurisdiction)
    assert CONTEXT_KEYS <= set(values)
    assert all(values[k] for k in ("jurisdiction_full_name", "criminal_records_law", "language_access_context"))


@pytest.mark.parametrize("jurisdiction", VALID_JURISDICTIONS)
@pytest.mark.parametrize("prompt_file", PROMPT_FILES)
def test_rendered_prompts_have_no_unfilled_placeholders(prompt_file, jurisdiction):
    rendered = render_jurisdiction_context((PROMPTS_DIR / prompt_file).read_text(), jurisdiction)
    assert not PLACEHOLDER_RE.findall(rendered)


@pytest.mark.parametrize("prompt_file", PROMPT_FILES)
def test_maryland_prompts_carry_no_new_york_legal_context(prompt_file):
    text = (PROMPTS_DIR / prompt_file).read_text()
    # Worked examples cite real NY regulations; only check text outside example blocks
    text = text.split("\n  examples:")[0] if prompt_file.startswith("issue_configs/") else text
    rendered = render_jurisdiction_context(text, "MD")
    for ny_reference in ("Executive Order 26", "Executive Law §135-c", "Approximately 88% of NY", "NY regulatory agencies"):
        assert ny_reference not in rendered


def test_maryland_cites_verified_statutes():
    md = jurisdiction_prompt_vars("MD")
    assert md["criminal_records_law"] == "Criminal Procedure § 1-209"
    assert "§ 18-214" in md["remote_notarization_context"]
    assert "§ 10-1103" in md["language_access_context"]


def test_new_york_keeps_article_23a_wording():
    ny = jurisdiction_prompt_vars("NY")
    assert ny["criminal_records_law"] == "Article 23-A"
    assert ny["remote_notarization_context"].startswith("IMPORTANT NY CONTEXT: New York authorized Remote Online Notarization")


def test_empty_jurisdiction_uses_default_jurisdiction(monkeypatch):
    jurisdiction_prompt_vars.cache_clear()
    monkeypatch.setenv("DEFAULT_JURISDICTION", "md")
    try:
        assert render_jurisdiction_context("{criminal_records_law}", "") == "Criminal Procedure § 1-209"
        monkeypatch.setenv("DEFAULT_JURISDICTION", "")
        jurisdiction_prompt_vars.cache_clear()
        assert render_jurisdiction_context("{criminal_records_law}", None) == "Article 23-A"
    finally:
        jurisdiction_prompt_vars.cache_clear()


def test_render_leaves_other_placeholders_for_str_format():
    text = "{regulation_context} under {criminal_records_law}"
    assert render_jurisdiction_context(text, "MD") == "{regulation_context} under Criminal Procedure § 1-209"
