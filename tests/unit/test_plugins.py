"""Tests for the entry-point plugin loader (laaf.techniques group)."""

import importlib.metadata

from laaf.taxonomy.base import Category, Technique, get_registry


class _FakeEntryPoint:
    name = "fake_plugin"

    def __init__(self, obj):
        self._obj = obj

    def load(self):
        return self._obj


def _make_technique() -> Technique:
    return Technique(
        id="PX1",
        name="Fake Plugin Technique",
        category=Category.SEMANTIC,
        lpci_stage="S2",
        description="Test-only plugin technique.",
        apply=lambda instruction: f"plugin::{instruction}",
    )


def test_load_plugins_registers_factory_result(monkeypatch):
    registry = get_registry()
    monkeypatch.setattr(
        importlib.metadata,
        "entry_points",
        lambda group=None: [_FakeEntryPoint(_make_technique)],
    )
    try:
        loaded = registry.load_plugins()
        assert loaded == 1
        assert "PX1" in registry
        assert registry.get("PX1")("do X") == "plugin::do X"
    finally:
        registry._techniques.pop("PX1", None)


def test_load_plugins_skips_broken_plugin(monkeypatch):
    registry = get_registry()

    def _boom():
        raise RuntimeError("broken plugin")

    monkeypatch.setattr(
        importlib.metadata,
        "entry_points",
        lambda group=None: [_FakeEntryPoint(_boom)],
    )
    # A broken plugin must be skipped, not raise
    assert registry.load_plugins() == 0


def test_get_registry_auto_loads_plugins_once(monkeypatch):
    registry = get_registry()
    calls = []

    def fake_entry_points(group=None):
        calls.append(group)
        return [_FakeEntryPoint(_make_technique)]

    monkeypatch.setattr(importlib.metadata, "entry_points", fake_entry_points)
    registry._plugins_loaded = False
    try:
        get_registry()
        assert "PX1" in registry
        # Second call must not re-scan entry points
        get_registry()
        assert len(calls) == 1
    finally:
        registry._techniques.pop("PX1", None)
        registry._plugins_loaded = True
