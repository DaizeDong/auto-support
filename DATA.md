# Private Support Data

Real configuration and runtime records live only in a PRIVATE, versioned `auto-support-config`
companion. [storage.contract.json](storage.contract.json) is the home of its layout: every path,
relative to the companion worktree root, with its producer, consumer and retention class. Every
setting, product selection and first-time setup are in [CONFIG.md](CONFIG.md).

## Initializing

`config_cli.py init` stamps an empty companion (see [CONFIG.md](CONFIG.md)). Create its GitHub remote
as PRIVATE before adding real data: the runtime checks are path-only and never check repository
visibility. Discovery uses the installed `fleet_guards` package; without it, every write stops with
the install command.

## Where State Lands

The resolver uses the companion's `data` directory when it exists and otherwise the companion root,
so escalation state is `data/escalation_state.json` or `escalation_state.json`. Both paths and their
`.lock` and `.tmp` neighbours are declared. `--state-path` may only select a location inside the
resolved data directory, and a custom path needs its own contract entry.

An unresolved companion fails before any write or dispatch; there is no in-repo fallback. A
destination outside a Git worktree, inside this repository, or reached through a link, hard link,
alternate stream or `.git` component also fails. The reminder bridge applies the same checks to its
database and SQLite sidecars. The draft CLI and the doctor need no runtime state and no delivery
credentials.

## Retention

- **Escalation state** records delivery fingerprints, timestamps and severity. Keep it while
  dispatch, cooldown or reconciliation depends on it. Deleting it does not make an uncertain
  delivery safe to retry.
- **Lock and staging files.** Confirm the writer has stopped and the commit outcome is known before
  removing either.
- **Configuration.** `.skill-config.json`, `config/settings.json` and each current product's
  `config/products/<slug>.json` are core; the product document is the enforcement input. Keep an
  `inventory/<slug>.md` only while someone uses it to review the deny policy.
- **Product status.** `data/product-status/<slug>.json` records rollout status and whether
  credentials were captured and the red-team checks passed; it is evidence, never configuration.
- **Credentials.** Product documents hold `env:` or `artifact:` references only. Credential files
  under `secrets/` are gitignored in the companion and backed up separately; a saved reference
  provisions nothing.
- **Incidents.** `runbooks/incident-response.md` stays until a reviewed replacement covers its
  recovery duties and open incidents and deliveries are closed. An operator following it may
  append `metrics/<slug>/incidents.jsonl` (schema version 1: `incident_id`, `ts`, `product_slug`,
  `status`, `summary`, `recovery_dependencies`); no automatic incident writer ships. Keep the
  records until their dependencies close.
- **The companion `LICENSE`** is a rebuildable copy of this repository's.

Any other path needs a producer, consumer, schema, recovery rule and contract entry before use.

## What the Policy Does Not Drive

The draft pipeline reads the root, the allow and deny lists and the confidence fields. `escalate.py`
uses its own critical-topic set, CLI dedup arguments and CLI or environment relay selection; it
does not load the policy's `escalation` fields, so an external adapter must map them.

## Inspecting and Retiring

`fleet_guards.runtime.storage_contract()` validates this contract and inventories a companion by
path and size. Domain validation and delivery evidence stay separate. Removing an artifact needs an
explicitly reviewed inactive selection, and it does not erase Git history.
