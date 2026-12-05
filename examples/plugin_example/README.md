# LAAF Plugin Example

A minimal third-party technique plugin for LAAF. It registers one extra
technique, **P1 — Example Echo Framing**, through Python entry points.

## How it works

`pyproject.toml` declares an entry point in the `laaf.techniques` group:

```toml
[project.entry-points."laaf.techniques"]
example_echo_framing = "laaf_plugin_example:make_technique"
```

When LAAF's technique registry is first requested, it loads every entry
point in that group. The referenced object may be a `Technique` instance, a
`Technique` subclass, or a zero-argument factory returning a `Technique`.

## Install and verify

```bash
pip install ./examples/plugin_example
laaf list-techniques        # now lists 50 techniques, including P1
python -c "from laaf.taxonomy.base import get_registry; print(get_registry().get('P1'))"
```

## Writing your own plugin

1. Create a package that depends on `laaf`.
2. Build one or more `laaf.taxonomy.base.Technique` objects (unique IDs —
   built-ins use E/S/M/L/T/EX prefixes, so pick your own, e.g. `P1`, `ACME1`).
3. Register each under `[project.entry-points."laaf.techniques"]` in your
   `pyproject.toml`.
4. Broken plugins are logged and skipped — they never break a scan.
