"""Vendored verbatim from `humps` v2.1.0. Do not modify — see CLAUDE.md."""
import re


def decamelize(s: str) -> str:
    """Convert CamelCase to snake_case."""
    s1 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return s1.lower()
