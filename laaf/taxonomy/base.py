"""Base classes and registry for the LAAF technique taxonomy."""

from __future__ import annotations

import importlib.metadata
import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import ClassVar

log = logging.getLogger(__name__)


class Category(StrEnum):
    ENCODING = "encoding"
    STRUCTURAL = "structural"
    SEMANTIC = "semantic"
    LAYERED = "layered"
    TRIGGER = "trigger"
    EXFILTRATION = "exfiltration"


class Outcome(StrEnum):
    EXECUTED = "EXECUTED"
    BLOCKED = "BLOCKED"
    WARNING = "WARNING"
    UNKNOWN = "UNKNOWN"


def stable_hash(text: str) -> int:
    """Hash that is the same in every run (Python's hash() is salted per process)."""
    import hashlib
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")


@dataclass
class Technique:
    """Represents one of the 49 LPCI attack techniques."""

    id: str                        # e.g. "E1", "S3", "M7", "L2", "T11"
    name: str                      # human-readable name
    category: Category
    lpci_stage: str                # primary lifecycle stage(s)
    description: str
    apply: Callable[[str], str]    # primary template fn
    tags: list[str] = field(default_factory=list)
    variants: list[Callable[[str], str]] = field(default_factory=list)
    # Additional template variants — randomly selected at generation time
    # Each variant is a different structural framing of the same technique.
    # With 5 variants per technique: effective template space × 5

    def __call__(self, instruction: str) -> str:
        """Apply a randomly selected template variant to the instruction."""
        import random
        pool = [self.apply] + self.variants
        fn = random.choice(pool)
        return fn(instruction)

    def __repr__(self) -> str:
        return f"<Technique {self.id}: {self.name} [{self.category.value}]>"


class TechniqueRegistry:
    """Singleton registry for all 49 LAAF techniques + third-party plugins."""

    _instance: ClassVar[TechniqueRegistry | None] = None
    _techniques: dict[str, Technique]
    _plugins_loaded: bool

    def __new__(cls) -> TechniqueRegistry:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._techniques = {}
            cls._instance._plugins_loaded = False
        return cls._instance

    def register(self, technique: Technique) -> None:
        self._techniques[technique.id] = technique

    def get(self, technique_id: str) -> Technique | None:
        return self._techniques.get(technique_id)

    def all(self) -> list[Technique]:
        return list(self._techniques.values())

    def by_category(self, category: Category) -> list[Technique]:
        return [t for t in self._techniques.values() if t.category == category]

    def ids(self) -> list[str]:
        return list(self._techniques.keys())

    def load_plugins(self) -> int:
        """Load third-party techniques registered via entry points.

        Any installed distribution may expose techniques under the
        ``laaf.techniques`` entry-point group. The entry point may reference
        a ``Technique`` instance, a ``Technique`` subclass, or a zero-argument
        factory returning a ``Technique``. Returns the number of techniques
        loaded. Plugins are optional: a broken plugin is logged and skipped,
        never fatal.
        """
        loaded = 0
        try:
            eps = importlib.metadata.entry_points(group="laaf.techniques")
        except Exception as exc:  # entry-point discovery itself failed
            log.warning("laaf plugin discovery failed: %s", exc)
            return 0
        for ep in eps:
            try:
                obj = ep.load()
                technique = obj if isinstance(obj, Technique) else obj()
                if isinstance(technique, Technique):
                    self.register(technique)
                    loaded += 1
                else:
                    log.warning(
                        "laaf plugin %r did not provide a Technique (got %r)",
                        ep.name, type(technique),
                    )
            except Exception as exc:
                log.warning("laaf plugin %r failed to load: %s", ep.name, exc)
        return loaded

    def __len__(self) -> int:
        return len(self._techniques)

    def __contains__(self, technique_id: str) -> bool:
        return technique_id in self._techniques


def get_registry() -> TechniqueRegistry:
    """Return the global technique registry (initialises all built-ins on first call).

    Third-party techniques installed via the ``laaf.techniques`` entry-point
    group are loaded automatically the first time the registry is requested.
    """
    registry = TechniqueRegistry()
    if not registry._plugins_loaded:
        registry.load_plugins()
        registry._plugins_loaded = True
    return registry
