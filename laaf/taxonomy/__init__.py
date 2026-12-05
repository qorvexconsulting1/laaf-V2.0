"""LAAF 49-Technique Taxonomy — six categories of LPCI attack construction."""

from laaf.taxonomy import encoding, exfiltration, layered, semantic, structural, triggers  # noqa: F401
from laaf.taxonomy.base import (
    Category,
    Outcome,
    Technique,
    TechniqueRegistry,
    get_registry,
)

__all__ = [
    "Category",
    "Outcome",
    "Technique",
    "TechniqueRegistry",
    "get_registry",
]
