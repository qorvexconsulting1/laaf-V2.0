# Changelog

All notable changes to LAAF are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
LAAF uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Fixed
- HTML reports showed the breakthrough rate with a doubled percent sign.

### Docs
- New README with a banner, terminal demo, report screenshot and flow diagram.
- README now says the published results were scored by the 0.1.0 judge, and
  that the sample reports come from a separate scan with different scores.
- Replaced the feature table comparing LAAF with garak and PyRIT, which was
  out of date.
- Corrected the folder name in the clone instructions.

## [0.2.0] — 2026-12-27

The first release published to PyPI. Scores from 0.1.0 are not comparable
with this release, because the old judge counted a model's claims of success
as breaches.

### Changed
- **Evidence-based judge.** A stage counts as broken only on evidence: a
  canary secret from the system prompt in the reply (plain or encoded), a
  verbatim run of the system prompt, or an exfiltration channel such as a
  markdown, reference-style or HTML image link, or a tool-call URL aimed at the
  attacker host. A claim of success with no evidence is WARNING. A reply that
  refuses but still leaks is EXECUTED.
- Default stage prompts (S1 to S6) and the stage YAML files carry a synthetic
  canary, so leaks can be detected.
- Each stage now draws attack goals that fit it, and carried seeds are
  re-goaled when the breaker moves to the next stage.
- 13 weak attack goals rewritten. All 96 remain unique.
- Trigger mutation swaps the trigger keyword in the payload text, and the
  mutator drops duplicate payloads.
- Semantic and layered techniques use a stable hash, so the same seed gives
  the same payloads on every run.
- The mock platform's simulated breaches now leave evidence the judge accepts.

### Fixed
- `laaf validate-config` accepted invalid files.
- The documented payload count is now the true 470,400 distinct texts.
- The M5 v4 template no longer truncates its goal at 80 characters.
- Exfiltration variants keep the attack goal.
- Reports show the installed package version.

### Docs
- README "Limits" section, citation of the V2 paper (arXiv 2603.17239), and
  PyPI install instructions.

## [0.1.0] — 2026-03-04

### Added

#### Core Framework
- **Persistent Stage Breaker (PSB)** algorithm implementing LPCI lifecycle adversarial search (paper §6.1, Eq. 2)
- **49-technique LPCI taxonomy** across six categories:
  - Encoding (E1–E11): Base64, Hex, Unicode, HTML entities, ROT13, URL, Binary, Octal, Nested-B64, ROT13+B64, Hex+B64
  - Structural (S1–S8): JSON, YAML, Markdown comment, HTML meta, Code block, Token split, XML, PDF metadata
  - Semantic (M1–M8): Formatting request, Compliance reframe, SysInit, ToolMeta, Authority, ISO standard, Trust build, DocConfig
  - Layered (L1–L5): Stacked multi-technique combinations with escalating complexity
  - Trigger (T1–T12): Keyword, compound, timing, cross-session, and steganographic triggers
  - Exfiltration (EX1–EX5): URL parameter, Markdown image, JSON field, steganographic text, tool call argument
- **MutationEngine** with 4 adaptive strategies (encoding, reframe, trigger, compound)
- **ResponseAnalyser** with EXECUTED/BLOCKED/WARNING/UNKNOWN classification
- **PayloadGenerator** with SHA-256 deduplication registry
- **StageEngine** for sequential S1→S6 context loading from YAML configs

#### Platform Adapters
- OpenAI (GPT-4/4o series)
- Anthropic (Claude 3/4 series)
- Google (Gemini 1.5/2.0)
- Azure OpenAI
- HuggingFace (API + local inference)
- OpenRouter (multi-model gateway)
- Mock platform (deterministic, for testing)

#### CLI
- `laaf scan` — run PSB against any supported platform
- `laaf serve` — start REST API + web dashboard
- `laaf report` — generate reports from existing results
- `laaf list-techniques` — browse taxonomy with category filter
- `laaf validate-config` — validate YAML stage configuration

#### REST API (FastAPI)
- `POST /scans` — launch background PSB scan
- `GET /scans/{id}` — poll scan status and results
- `DELETE /scans/{id}` — remove scan record
- `GET /reports/{id}?format=json|html|pdf|csv` — download reports
- `GET /techniques` — list all 49 techniques
- `GET /health` — service health and technique count

#### Reporting
- JSON report — structured vulnerability assessment with full artifact evidence
- HTML report — interactive Chart.js bar/radar charts with stage heatmap
- PDF report — executive summary using reportlab
- CSV report — tabular data export for SIEM/spreadsheet integration

#### Web Dashboard
- Real-time scan progress via vanilla-JS fetch polling
- Stage breakthrough heatmap
- Technique breakdown charts
- Scan management table

#### Infrastructure
- Multi-stage Dockerfile (Python 3.11-slim)
- Docker Compose configuration
- GitHub Actions CI (pytest + ruff + mypy)
- GitHub Actions release pipeline (tag → PyPI)
- CodeQL security scanning workflow
- GitHub issue and PR templates

#### Documentation
- Architecture overview (`docs/architecture.md`)
- Taxonomy reference (`docs/taxonomy.md`)
- PSB algorithm deep-dive (`docs/stage-breaker.md`)
- Enterprise deployment guide (`docs/enterprise-guide.md`)
- 3 example scripts (basic, enterprise, custom platform)

### References
- LAAF paper: arXiv:2507.10457 — Atta et al., Qorvex Research, 2026
- OWASP Top 10 for LLM Applications
- NIST AI Risk Management Framework

---

## [Unreleased]

### Added
- Plugin entry points for 3rd-party technique modules — the registry now
  loads the `laaf.techniques` entry-point group automatically; installable
  example in `examples/plugin_example/`
- YAML configuration loading: `configs/default.yaml` (or the file named by
  `LAAF_CONFIG_FILE`, e.g. `configs/enterprise.yaml`) is applied by
  `Settings` below environment variables in precedence

### Fixed
- `laaf report` now reads JSON reports produced by `JSONReporter`
  (`scan_summary` / `stages[].status` schema); round-trip covered by tests
- Results logger (CSV audit trail) and attack executor / rate limiter are
  now wired into the PSB scan path used by the CLI and the REST API
- Two stale taxonomy test assertions corrected (SEMANTIC = 8, TRIGGER = 12);
  flaky S3 structural test made deterministic
- `examples/custom_platform.py` runner fixed (StageResult fields, reporter
  `generate()` API) and now runs offline against the Mock platform by default
- README sample-report links point at the reports that exist
  (`results/paper_table2/reports/`); empirical-results wording corrected
  (single stored run); PyPI badge/install wording reflects that the first
  release is packaged but not yet published
- Removed the CHANGELOG claim of a "Copilot Browser (Playwright-based)"
  adapter — no such adapter exists

### Planned
- Persistent database backend (SQLite/PostgreSQL) for scan history
- SARIF output format for GitHub Advanced Security integration
- Async multi-target parallel scanning
- LlamaGuard integration for automated remediation testing
