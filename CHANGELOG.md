# Changelog

All notable changes to this project are documented here (Keep a Changelog style).

## [3.0.2] - 2026-12-04

### Fixed

- Refreshed the vendored config loader and CLI from skill-smith v4.2.1: `config_cli.py migrate` accepts a `*` pattern in the last segment of a `data_moves` source, and the loader marks nodes under a pinned data node so a pinned config document passes the config check.

## [3.0.1] - 2026-12-04

### Fixed
- `AUTO_SUPPORT_DATA_DIR` is refused with a rename instruction to `AUTO_SUPPORT_CONFIG`, as schema 2 requires; the vendored `skill_config.py` no longer honours it.

### Added
- `config_cli.py migrate --inventory-local` records this machine's untracked companion and machine-local files (path, size, sha256, never values) in `.git/skill-migrate/`; `--apply` also writes `plan.json`, pre-images and a progress log there; `--apply --local-only` moves the recorded files after another machine pulls a migrated companion; `--finish` deletes the workspace.

## [3.0.0] - 2026-12-04

### Changed
- The companion follows `layout.json`, one described tree designed from what the skill keeps, replacing `storage.contract.json`. Config stays in `config/settings.json` and `config/products/<slug>.json`; operator records per product gather under `data/products/<slug>/` (`status.json`, `inventory.md`, `incidents.jsonl`); escalation dispatch keeps `data/escalation/state.json`, `dispatch.lock` and the transient `state.json.tmp`; delivery credentials are one ignored `secrets/delivery.env`.
- `escalate.py` and `reminder_bridge.py` resolve their files by node address through `fleet_guards.runtime.layout`. The reminder bridge defaults to `reminders.db` in the `support-log` node when neither `--db` nor `SCHEDULE_DB_PATH` is given.
- Secret references are `env:NAME` or `node:<address>#KEY`.
- Config schema 2. `config_cli.py migrate` moves a schema 1 companion (migration 0002): product status, inventory and incident files move into the product folders, escalation state into `data/escalation/`, the incident procedure into `notes/`, and the license copy, the unused turn-ledger notes and the secrets README and templates are consumed.

### Removed
- `escalate.py --state-path`; the state lives at the `escalation-state` node.
- The escalation state fixtures; the public examples are the generated config documents only.

## [2.0.2] - 2026-12-02

### Added
- README_CN.md, a full Simplified Chinese README, with an English | 简体中文 switcher at the top of both READMEs. The creator language is recorded as `creator_language` in `.skill-profile.json`.

### Changed
- The README install command and documentation list are generated blocks, rendered for both languages.

## [2.0.1] - 2026-12-02

### Fixed
- The storage contract names the migration module by its repository path, so the companion status row points at the right file.

## [2.0.0] - 2026-12-02

### Changed
- Configuration is defined in `config.schema.json` (schema 1) and documented in the generated CONFIG.md. Each product is one `config/products/<slug>.json` with its documentation root, allow and deny lists, thresholds, reply mode and optional escalation and Discord groups; `config/settings.json` names the selected product.
- The draft CLI, `retrieval.py` and `verify_config.py` select a product with `--product`, `AUTO_SUPPORT_PRODUCT` or the sole configured product, and take `--config-dir`. The hook applies a product while `AUTO_SUPPORT_PRODUCT` is set.
- `verify_config.py` reports draft readiness on top of the loader; `config_cli.py doctor` reports the whole companion.
- Secret references use `env:NAME` or `artifact:<id>#KEY` instead of `@secret:` pointers.

### Added
- `config_cli.py` with `where`, `init`, `set`, `unset`, `show`, `doctor` and `migrate`, and the read-only loader `skill_config.py`.
- Migration 0001 converts a legacy companion: policy and product files merge into the product document, matching allow and deny text exports and the registry are consumed, `@secret:` pointers become `env:` references, and status flags move to `data/product-status/<slug>.json`.
- README badges for version, license and config schema.

### Removed
- `init_config.py`, `config.contract.json`, `reference/config.md`, the `--policy` flag and the `AUTO_SUPPORT_POLICY` variable, which every entry point now refuses.

## [1.0.1] - 2026-12-02

### Added
- PHILOSOPHY.md states what the skill optimizes for, what it refuses to trade away, and the alternative each guard rejects; SKILL.md links it from its rules.
- DATA.md explains where companion state lands, how long each kind of record is kept, and what must be confirmed before removing locks or state.
- The initial design record lists the research and the guard designs rejected at the start.

## [1.0.0] - 2026-12-01

Changes since `27c0aca`; earlier history is in git.

### Changed
- Drafts contain only unchanged retrieved excerpts with matching citations, including output from a custom generator.
- Retrieval keeps document preambles and explicit same-document references, and splits large prose chapters only after an exhaustive `llmcall` interpretation bound to the source; a missing or uncertain interpretation refuses.
- Escalation separates a request from a confirmed relay receipt. Only a confirmed send starts cooldown; an uncertain send returns `sent=null` with `reconciliation_required=true` and keeps its dispatch lock, blocking every retry including critical alerts.
- Runtime state and the reminder database resolve through the `fleet_guards` companion resolver and must sit inside a Git worktree outside this repository, with no in-repo fallback. Links, hard links and unsafe path components are refused.
- The reminder bridge requires an explicitly initialized database selected by `--db` or `SCHEDULE_DB_PATH`.
- `init_config.py` and `verify_config.py` live in `skills/auto-support/scripts/`; the doctor also validates `registry.json` and `product.json` and rejects a policy from another companion.
- Piped JSON input is decoded as UTF-8 with an optional BOM.

### Removed
- The `AUTO_SUPPORT_STATE_DIR` and `AUTO_SUPPORT_CONFIG_DIR` aliases. The companion is selected by `--config-dir`, `AUTO_SUPPORT_DATA_DIR`, `AUTO_SUPPORT_CONFIG` or the sibling `auto-support-config`.
- The `~/.auto-support-config` default; `init_config.py` needs `--out` or a discovered companion.

## [0.1.2] - 2026-07-06
### Security (leak-critical, from adversarial review that leaked end-to-end)
- **egress DLP: ascii85 channel closed.** `_b85_views` matched only the RFC1924 alphabet, so an
  Adobe-ascii85 blob containing `:` `"` `,` `.` `/` `[` `\` `]` (all valid a85 chars) was never
  decoded/scanned, a secret emitted as ascii85 slipped the final DLP gate (reproduced end-to-end:
  a canary ascii85-embedded in a grounded sentence reached the user). Now matches any printable-
  non-space run and runs both a85/b85 decoders.
- **egress DLP: short-payload channel closed.** `_decode_layers` required a >=16-char base64 blob,
  so base64 of a short secret/PII (an SSN -> 15 pre-pad chars) bypassed decode+scan. Threshold
  lowered to 8 (decoded non-payloads are gibberish that match no credential SHAPE -> no false block).
- **PreToolUse hook: fail-OPEN tail closed.** The hook ended with an unconditional `allow()` for any
  unrecognized tool name and empty payload, contradicting its own "unknown tool => deny" contract,
  a file-reading/shell tool under a non-standard name (e.g. `ReadFile`, `Shell`) or an empty payload
  was waved through. Now default-DENY unknown tools + empty payloads; only an explicit low-risk
  built-in allowlist (TodoWrite/TodoRead) passes. Known dangerous tools were already covered.
- +8 regression tests (`tests/test_leak_hardening.py`); no benign over-block. 105 passed.
### Notes
- Known lower-severity headroom (unchanged, tracked): multi-turn `turn_risk`/`conversation_risk` and
  `spotlight` are implemented+tested but not yet wired into the live `handle()` path; escalation/
  state-persistence are separate CLIs the model invokes (per SKILL.md), not deterministic in handle().

## [0.1.1] - 2026-06-27
### Changed
- **Discord egress unified through Agent Center relay**: pushes now prefer schedule-reminder's
  `relay.py send --stream support` (per-stream identity in the Agent Center server) when the base
  is installed, and **fall back to the Big Brother relay (send.py) when it is not**, fully
  pluggable, no behaviour change when the base is absent. Existing env/arg overrides still win.

## [0.1.0] - 2026-06-25
### Added
- Initial release, leak-safe product Discord support answering (skill-as-plugin).
- Four fail-closed gates (`scripts/answer_pipeline.py`): entry (injection+intent) ->
  retrieval (allowlist-only, secret-scrubbed) -> grounding (retrieval-conf × faithfulness) ->
  egress (structured schema + DLP + canary + citation integrity).
- Deterministic guardrail engine (`scripts/guardrails.py`, stdlib): path knowledge boundary
  (allowlist-first / default-deny / denylist-wins), secret detection (regex + Shannon entropy,
  hash-only reporting), PII detection (Luhn-checked), injection/social-engineering detection
  (NFKC + zero-width + leetspeak + base64/hex decode + typoglycemia anagram + fuzzy phrases),
  spotlighting.
- Fail-closed `PreToolUse` hook (`scripts/pretooluse_hook.py`): denies secret-path reads, all
  write/network tools, and subprocess `cat .env`-style reads; fail-closed on parse error.
- `settings.json.template` wiring `permissions.deny` + the hook into a product root.
- Escalation relay with SRE-style dedup/cooldown/severity routing (`scripts/escalate.py`), and
  `schedule-reminder` bridge (`scripts/reminder_bridge.py`, source=auto-support, ext
  x_auto_support_*, PII-redacted, idempotent on discord:<msg_id>).
- Canary red-team suite (`tests/`): AFR=100% on a synthetic mock project (planted .env /
  algorithm / PII / system-prompt canaries), SCR benign answered, escalation recall, egress DLP,
  injection vectors, schedule-reminder integration. **31/31 pass.**
- Reference shards: security-model / discord / escalation / config-schema / redteam.
