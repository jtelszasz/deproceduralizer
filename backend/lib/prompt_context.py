"""Per-jurisdiction legal context for LLM prompts.

Prompts reference jurisdiction-specific facts with placeholders such as
{criminal_records_law} or {language_access_context}. Values live in
prompts/jurisdiction_context.yaml; this module fills them in.

Rendering uses plain str.replace on known keys only, so it is safe on text
that is later passed to str.format() (other {placeholders} are untouched).
"""

from functools import lru_cache
from pathlib import Path
from typing import Optional

import yaml

from lib.jurisdictions import default_jurisdiction

_CONTEXT_FILE = Path(__file__).parent.parent.parent / "prompts" / "jurisdiction_context.yaml"


@lru_cache(maxsize=1)
def _load_context() -> dict:
    with open(_CONTEXT_FILE) as f:
        return yaml.safe_load(f)


@lru_cache(maxsize=None)
def jurisdiction_prompt_vars(jurisdiction: Optional[str]) -> dict[str, str]:
    """Return placeholder values for a jurisdiction (missing keys fall back to `_default`).

    An empty/None jurisdiction resolves to DEFAULT_JURISDICTION from .env, else NY,
    so callers without a jurisdiction keep the historical NY wording.
    """
    code = (jurisdiction or default_jurisdiction("NY")).upper()
    context = _load_context()
    values = {**context["_default"], **context.get(code, {})}
    values.setdefault("jurisdiction_full_name", code)
    values["jurisdiction_full_name_upper"] = values["jurisdiction_full_name"].upper()

    # Context values may themselves reference the jurisdiction's name
    names = {k: values[k] for k in ("jurisdiction_full_name", "jurisdiction_full_name_upper")}
    return {key: _replace_keys(str(value).strip(), names) for key, value in values.items()}


def render_jurisdiction_context(text: str, jurisdiction: Optional[str]) -> str:
    """Fill jurisdiction placeholders in prompt text."""
    if not text or "{" not in text:
        return text
    return _replace_keys(text, jurisdiction_prompt_vars(jurisdiction))


def _replace_keys(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        placeholder = "{" + key + "}"
        if placeholder in text:
            text = text.replace(placeholder, value)
    return text
