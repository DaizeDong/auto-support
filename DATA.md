# Private Support Data

Real configuration and runtime records live only in a PRIVATE, versioned `auto-support-config`
companion. [layout.json](layout.json) is the only definition of what may live there: one tree, each
node with an address and a description, rendered under [Layout](#layout). Code asks for an address
and the tree decides the path. Every setting, product selection and first-time setup are in
[CONFIG.md](CONFIG.md).

## What the Skill Keeps

The tree follows the skill's operations, not any one deployment:

- **Answering** a question reads the `settings` and `products` config nodes and the product's
  public documentation; it writes nothing.
- **Escalating** keeps the `escalation` group: delivery fingerprints (`escalation-state`), the
  dispatch lock that marks a send in flight or unresolved (`escalation-lock`) and the atomic staging
  file (`escalation-staging`).
- **Persisting support turns** goes through the schedule-reminder CLI into the `support-log` node,
  unless `--db` or `SCHEDULE_DB_PATH` selects another absolute database in a private worktree.
- **Operating a product** keeps one `product-records` folder per product: rollout status and
  evidence, the confidential inventory used to review the deny list, and the incident timeline.
- **Delivering** through an external launcher reads the `delivery-env` credentials, which
  stay machine-local and ignored.

## Initializing

`config_cli.py init` stamps an empty companion (see [CONFIG.md](CONFIG.md)). Create its GitHub remote
as PRIVATE before adding real data: the runtime checks are path-only and never check repository
visibility. Discovery uses the installed `fleet_guards` package; without it, every write stops with
the install command. An unresolved companion fails before any write or dispatch; there is no in-repo
fallback. A destination outside a Git worktree, inside this repository, or reached through a link,
hard link, alternate stream or `.git` component also fails, and the reminder bridge applies the same
checks to its database and SQLite sidecars. The draft CLI and the doctor need no runtime state and
no delivery credentials.

## Retention

- **Escalation state.** Keep it while dispatch, cooldown or reconciliation depends on it. Deleting
  it does not make an uncertain delivery safe to retry.
- **Dispatch lock.** Confirm the writer has stopped and the delivery outcome is known before
  removing it. The staging file is transient and never versioned.
- **Configuration.** The stamp, `config/settings.json` and each current product's
  `config/products/<slug>.json` are core; the product document is the enforcement input.
- **Product records.** `status.json` is evidence, never configuration. Keep `inventory.md` only
  while someone uses it to review the deny policy. An operator following the incident procedure
  (kept in the companion's `notes/`) appends `incidents.jsonl` (record schema version 1:
  `incident_id`, `ts`, `product_slug`, `status`, `summary`, `recovery_dependencies`); no automatic
  incident writer ships. Keep the records until their dependencies close.
- **Credentials.** Product documents hold `env:` references only. The `delivery-env` file is
  ignored in the companion and restored from the owner's credential store; a saved reference
  provisions nothing.

Any other file needs a node in `layout.json`, with a description, before use.

## What the Policy Does Not Drive

The draft pipeline reads the root, the allow and deny lists and the confidence fields. `escalate.py`
uses its own critical-topic set, CLI dedup arguments and CLI or environment relay selection; it
does not load the policy's `escalation` fields, so an external adapter must map them.

## Migrating and Retiring

A layout change is a versioned transition in
[migrations.json](skills/auto-support/config/migrations.json); `config_cli.py migrate` prints the
plan and `--apply` stages it. skill-smith's `storage_contract.py` inventories the companion by node
and retires explicitly reviewed inactive files; config, secrets and protected nodes are never
retired, and retirement does not erase Git history.

## Layout

<!-- generated:layout -->
Generated from `layout.json`. Code asks for an address; the tree decides the path.

- `config/`: owner-written settings, never written by the skill
  - `settings.json` `settings`: Choices that apply across products, such as which product to answer for; overrides only, never copies of defaults (validated by `config.schema.json` document `settings`).
  - `products/{product}.json` `products`: One document per product: public documentation root, allow and deny lists, confidence thresholds and delivery references (env: names, never values) (validated by `config.schema.json` document `products`).
- `secrets/`: credentials, never printed
  - `delivery.env` `delivery-env`: NAME=value lines a delivery launcher injects as env: each product's bot token, relay webhook, review channel, founder and support channel ids. The names match the env: references in the product documents (written by the owner; local, ignored, recovery credential-store).
- `data/`: everything else the skill keeps
  - `escalation/` `escalation`: Founder escalation dispatch: what was sent, and whether a send is in flight or unresolved.
    - `state.json` `escalation-state`: Delivery fingerprints with last send time and severity; drives cooldown and deduplication. Never cleared to retry an uncertain delivery.
    - `dispatch.lock` `escalation-lock`: Present while a dispatch runs or after one whose outcome is unknown; remove only after the delivery is reconciled (protected).
    - `state.json.tmp` `escalation-staging`: Atomic replacement staging for the state file; exists only during a save and is never versioned.
  - `support-log/` `support-log`: Reminder database of every support turn and its state (pending, doing, done, blocked, cancelled), written only through the schedule-reminder CLI; holds the SQLite file and its sidecars.
  - `products/{product}/` `product-records`: Operator records per product, one folder each, kept apart from the product's configuration.
    - `status.json` `product-status`: Rollout status and evidence: whether credentials were captured and the red-team checks passed on the real deployment. Evidence, never configuration (written by the owner).
    - `inventory.md` `product-inventory`: Confidential asset inventory used to review the product's deny list: asset class, example path or glob, why confidential, owner; never values. Keep only while maintained (written by the owner).
    - `incidents.jsonl` `product-incidents`: Incident timeline appended by an operator following the incident procedure; kept until every recovery dependency closes (written by the owner; protected).

Skeleton: `.companion`, `.skill-config.json`, `README.md`, `.gitignore`, `notes/` (the owner's, never read by the skill).
<!-- /generated:layout -->
