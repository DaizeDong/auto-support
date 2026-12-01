# Configuration

Read this when initializing, validating or switching a product configuration, or before the first
persisted turn. Real configuration and runtime records live in a separate PRIVATE versioned
`auto-support-config` companion whose paths and retention are declared in
[`storage.contract.json`](../../../storage.contract.json). `scripts/policy.py` owns the policy schema
used by the initializer, doctor, hook and CLI.

## First-Time Setup

From the repository root, with the output outside the tool checkout:

```bash
python skills/auto-support/scripts/init_config.py --slug example --out ../auto-support-config
```

Set `products/example/product.json`'s `product_root` to the absolute directory of the product's
public documentation, then validate and generate a draft:

```bash
python skills/auto-support/scripts/verify_config.py --config-dir ../auto-support-config
python skills/auto-support/scripts/answer_pipeline.py --policy ../auto-support-config/products/example/policy.json --query "How do I install the SDK?"
```

The initializer writes the registry, the product and policy files, allow and deny text exports, an
inventory template, the metrics schema and secret exclusions. Re-running preserves existing files;
adding a product merges its slug into the registry. `--force` overwrites the selected product's
files. A malformed existing registry fails before anything is written. No `apply.py`, credential
capture helper or Discord listener is generated.

`DRAFT READY` means the configuration and local documentation root checks passed. It does not cover
the host hook, public-document freshness, Discord transport, a semantic judge or reminder
persistence.

## Discovery and Selection

The doctor uses `--config-dir`, then the shared runtime order: `AUTO_SUPPORT_DATA_DIR`,
`AUTO_SUPPORT_CONFIG`, then a proven sibling companion. There is no home-directory location. A
selected `data` child resolves to its companion root for settings. An explicit invalid directory
fails; it never selects a different config. Product selection uses `--policy`, then
`AUTO_SUPPORT_POLICY`, then `--slug`, then the sole product. Multiple products require a selector.

The draft CLI takes `--policy` or `AUTO_SUPPORT_POLICY`; the hook uses `AUTO_SUPPORT_POLICY`. An
explicit missing, malformed or incomplete policy fails before answering or permitting a read.
Without a policy, the hook binds its restricted project-layout globs to its working directory, and
the CLI requires `--demo --root <project-root>` for that demonstration mode (README, docs,
public-faq, examples and example files). Demo cannot override a supplied policy.

Hook requests resolve relative paths against the absolute event `cwd` and must stay within the
selected root before and after resolving links. `Grep` and `Glob` require an explicit `path`;
directory searches are rejected if any reachable file is outside the public policy. Shell reads
accept only the hook's small literal grammar, with no expansions or pipelines.

Escalation state resolves through the `fleet_guards` companion resolver. `--state-path` may only
select a location inside the resolved data directory. An unresolved companion fails before
dispatch; there is no in-repo fallback. The runtime checks are path-only and start no Git or `gh`
process: the destination must sit inside a Git worktree that is not this tool tree, with no parent
traversal, `.git` components, alternate streams, links or hard links. Nothing checks visibility, so
create the companion's GitHub remote as PRIVATE before adding any real data.

## Switching Products

Clear `AUTO_SUPPORT_DATA_DIR` first. Point `AUTO_SUPPORT_CONFIG` at the new companion for doctor and
state discovery, and `AUTO_SUPPORT_POLICY` at its product policy for the CLI and hook. Run the doctor
against each configuration after filling its root. `--root` on the draft CLI must match the selected
product; it cannot widen the policy to another directory.

## Schema

| File or Field | Contract |
|---|---|
| `registry.json` | `schema_version: 1`, `mode`, `spec` and the product slug list |
| `products/<slug>/product.json` | Matching `slug`, status `draft` or `active`, absolute existing `product_root` |
| `policy.schema_version` | Integer `1` |
| `policy.product_slug` | Lowercase kebab-case slug matching product.json |
| `policy.product_root` | `<PRODUCT_ROOT>`, resolved from product.json, or an explicit absolute directory |
| `index_allowlist`, `secret_denylist` | Nonempty lists of nonempty path globs; deny wins |
| `confidence` | Numeric `retrieval_min`, `faithfulness_min`, `high_band` in 0..1; the high band is at least both minima |
| `reply_mode` | `draft_human_review`, `relay_only` or `auto_post`; the shipped CLI always returns a draft |
| `escalation`, `discord` | Objects for a separately provisioned delivery integration |
| `@secret:...` | References to credentials, never literal secret values |

The draft pipeline reads the root, allow and deny lists and confidence fields. `escalate.py` uses its
own critical-topic constant, CLI dedup arguments and CLI or environment relay selection; it does not
load the policy's `escalation` fields, so an external adapter must map them. `allowlist.txt` and
`denylist.txt` are reference exports: changing them does not change enforcement.
`self_consistency_samples` and the Discord fields describe optional integrations and enable nothing.

Credentials stay out of Git: `secrets/*`, environment files and credential files are gitignored in
the companion and backed up separately. Never copy production records into public examples.

## Reminder Persistence Setup

Set `AUTO_SUPPORT_REMINDER_PY` to the installed `schedule-reminder` CLI and `SCHEDULE_DB_PATH` (or
pass `--db`) to an absolute database path inside the PRIVATE companion worktree, then initialize it:

```bash
python "$AUTO_SUPPORT_REMINDER_PY" --db "$SCHEDULE_DB_PATH" init
```

Require both a successful JSON receipt and exit code. The bridge checks the database and its SQLite
sidecars before every writing call; an unset path, a path outside any Git worktree, a nested
repository or a hard link stops before persistence. It never inherits a default database from the
reminder installation. [escalation.md](escalation.md#reminder-persistence) defines receipt
validation, replay and transitions.
