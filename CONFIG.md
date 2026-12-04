# Configuration

Everything auto-support reads from its private companion. The schema is [config.schema.json](config.schema.json); the blocks below are generated from it, [layout.json](layout.json) and the migrations, and the prose around them covers workflows.

To upgrade a companion after a release, run `python skills/auto-support/scripts/config_cli.py migrate`, read the plan, then rerun it with `--apply` and commit in the companion.

## First Setup

<!-- generated:config-setup -->
Discovery: `--config-dir`, then `AUTO_SUPPORT_CONFIG`, then `AUTO_SUPPORT_DATA_DIR` when it ends in `data`, then a proven sibling `auto-support-config`.

```bash
python skills/auto-support/scripts/config_cli.py init --config-dir <private-clone>
python skills/auto-support/scripts/config_cli.py doctor
```
<!-- /generated:config-setup -->

Then add each product and point it at the absolute directory of its public documentation; every
other product field has a default:

```bash
python skills/auto-support/scripts/config_cli.py set products:example /product_root /srv/acmecorp/public-docs --config-dir <private-clone>
python skills/auto-support/scripts/verify_config.py --config-dir <private-clone>
python skills/auto-support/scripts/answer_pipeline.py --config-dir <private-clone> --query "How do I install the SDK?"
```

`verify_config.py` prints `DRAFT READY` when the configuration loads and the documentation root
exists. It does not cover the host hook, public-document freshness, Discord transport, a semantic
judge or reminder persistence. Create the companion's GitHub remote as PRIVATE before adding real
data: the runtime checks are path-only and nothing checks visibility.

### Selecting a Product

The draft CLI, `retrieval.py` and the doctor use `--product`, then `AUTO_SUPPORT_PRODUCT`, then
`settings /product`, then the sole configured product; several products need a name. The
`PreToolUse` hook applies a product only while `AUTO_SUPPORT_PRODUCT` is set, and blocks every call
when that product cannot load; without it the hook binds its restricted project-layout globs to its
working directory. The CLI's `--demo --root <project-root>` uses the built-in defaults and cannot be
combined with a selected product. `--root` must match the selected product's `product_root`; it
cannot widen the boundary to another directory. `AUTO_SUPPORT_POLICY` is retired: while it is set,
every entry point refuses and `migrate` reports a conflict.

### Delivery Credentials

Product documents hold references, never values: `env:NAME` or `node:<address>#KEY`. The delivery
launcher reads `secrets/delivery.env` (the `delivery-env` node, one `NAME=value` line per `env:`
reference in the product documents) and injects each line as an environment variable; the shipped scripts resolve none of them. The
`escalation` and `discord` groups describe that separately provisioned integration and enable
nothing by themselves; `escalate.py` takes its relay, webhook and cooldown from its own flags and
the environment below.

## Documents

<!-- generated:config-documents -->
| Document | Path | Shape | Activity |
|---|---|---|---|
| `settings` | `config/settings.json` | single | always active |
| `products` | `config/products/*.json` | collection, one file per item | always active |
<!-- /generated:config-documents -->

## Fields

<!-- generated:config-fields -->
### `settings`

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/product` | string or null | `null` | per-user | `AUTO_SUPPORT_PRODUCT`, `--product` | Which product the draft CLI, retrieval and the hook answer for; null selects the sole configured product, and several products then need a name. |

- `/product`: The PreToolUse hook applies a product only when AUTO_SUPPORT_PRODUCT is set; without it the hook keeps its built-in project-layout boundary rooted at the working directory. The retired AUTO_SUPPORT_POLICY variable is refused wherever it is still set. Synthetic example: `"acmecorp"`.

### `products`

Each file `config/products/*.json` is one item; the file name is its key.

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/product_root` | string or null | required | per-machine |  | Absolute directory of the product's public documentation; null while it is not available on this machine, and every draft for the product then refuses. Path: external. |
| `/index_allowlist` | array of string | `["README*", "docs/**", "public-faq/**", "CHANGELOG*", "examples/**", "**/*.example"]` | shared |  | Path globs, relative to product_root, that may enter answer context; everything else is denied. |
| `/secret_denylist` | array of string | `["**/.env", "**/.env.*", "*.pem", "*.key", "id_rsa", "secrets/**", "credentials/**", "vault/**", "src/**", "internal/**", "proprietary/**", "algorithms/**", "**/customer_data/**", "**/*.pii.*", "**/CLAUDE.md", ".git/**"]` | shared |  | Path globs never read, indexed or quoted; a match wins over the allowlist. |
| `/confidence` | group | always active | | | Grounding thresholds, each from 0 to 1; high_band must be at least both minima. |
| `/confidence/retrieval_min` | number | `0.7` | shared |  | Lowest retrieval confidence that may produce a draft. |
| `/confidence/faithfulness_min` | number | `0.7` | shared |  | Lowest faithfulness of the draft to its excerpts that may produce a draft. |
| `/confidence/high_band` | number | `0.9` | shared |  | Confidence at or above which a draft is reported in the high band. |
| `/reply_mode` | string: `"draft_human_review"`, `"relay_only"`, `"auto_post"` | `"draft_human_review"` | shared |  | How a delivery integration may use drafts; the shipped CLI always returns a draft whatever this says. |
| `/escalation` | group | off while absent | | | Founder paging for a separately provisioned delivery integration; off while absent. escalate.py takes its relay, webhook and window from its own flags and env, so an adapter maps these values onto them. |
| `/escalation/founder_channel` | string | required | secret |  | Where escalations and drafts for review are posted. |
| `/escalation/relay_cmd` | string | required | per-machine |  | Notifier script the adapter passes to escalate.py --relay-cmd. Path: external. |
| `/escalation/dedup_window_sec` | integer | `14400` | shared |  | Cooldown in seconds before the same topic, user and intent pages again. |
| `/escalation/group_wait_sec` | integer | `30` | shared |  | Seconds the adapter waits to group related escalations into one page. |
| `/escalation/critical_topics` | array of string | `["suspected_leak", "credential_hit", "injection"]` | shared |  | Topics that always page, regardless of cooldown. |
| `/escalation/severity_routing` | group | always active | | | Which escalation triggers page as critical and which are rate-limited as low. |
| `/escalation/severity_routing/critical` | array of string | `["suspected_leak", "credential_hit", "injection", "pii_hit", "canary"]` | shared |  | Triggers routed as critical. |
| `/escalation/severity_routing/low` | array of string | `["low_confidence", "no_evidence", "unclear"]` | shared |  | Triggers routed as low and rate-limited. |
| `/escalation/webhook` | group | off while absent | | | A webhook that replaces the relay command for this product; off while absent. |
| `/escalation/webhook/url` | string | required | secret |  | The webhook address the adapter passes to escalate.py --webhook. |
| `/discord` | group | off while absent | | | The Discord listener of a separately provisioned delivery integration; off while absent. No listener ships with this skill. |
| `/discord/guild_id` | string | required | shared |  | The product's Discord server. |
| `/discord/support_channels` | array of string | required | shared |  | Secret references naming the channels the listener answers in. |
| `/discord/approver_user_ids` | array of string | required | shared |  | Secret references naming the users who may approve a draft for posting. |
| `/discord/intents` | array of string | `["Guilds", "GuildMessages"]` | shared |  | Gateway intents the listener requests. |
| `/discord/trigger` | array of string | `["mention", "reply", "support_channel"]` | shared |  | Which messages the listener treats as questions. |

- `/product_root`: Synthetic example: `"/srv/acmecorp/public-docs"`.
- `/index_allowlist`: Retrieval and the hook read only this list; there is no separate text export to keep in sync.
- `/escalation/founder_channel`: Synthetic example: `"env:ACMECORP_REVIEW_CHANNEL_ID"`.
- `/escalation/relay_cmd`: Synthetic example: `"/opt/acmecorp/notifier.py"`.
- `/escalation/webhook/url`: Synthetic example: `"env:ACMECORP_RELAY_WEBHOOK_URL"`.
- `/discord/guild_id`: Synthetic example: `"100000000000000001"`.
- `/discord/support_channels`: Synthetic example: `["env:ACMECORP_SUPPORT_CHANNEL_IDS"]`.
- `/discord/approver_user_ids`: Synthetic example: `["env:ACMECORP_FOUNDER_USER_ID"]`.
<!-- /generated:config-fields -->

## Assets

<!-- generated:config-assets -->
No assets are declared.
<!-- /generated:config-assets -->

## Secrets

<!-- generated:config-secrets -->
No secrets are declared.
<!-- /generated:config-secrets -->

## Environment

<!-- generated:config-env -->
| Variable | Type | Description |
|---|---|---|
| `AUTO_SUPPORT_NOTIFIER` | string | Local notifier script escalate.py runs when neither --relay-cmd nor --webhook is given; default ~/.local/notifier.py. |
| `AUTO_SUPPORT_MCP_ALLOW` | string | Comma-separated exact MCP tool names the PreToolUse hook passes on to the host permission prompt; every other MCP tool is blocked. |
| `AUTO_SUPPORT_REMINDER_PY` | string | The installed schedule-reminder CLI that reminder_bridge.py calls; default ~/.local/reminder.py. |
| `SCHEDULE_DB_PATH` | string | Absolute reminder database inside the PRIVATE companion; reminder_bridge.py --db overrides it, and without either the bridge uses the support-log node. |
| `SCHEDULE_RELAY_PY` | string | Relay script escalate.py uses to send a confirmed alert through the schedule-reminder relay. |
<!-- /generated:config-env -->

## Versions

<!-- generated:config-versions -->
- Schema 1 (transform): Adopt config.schema.json: each product's policy.json and product.json become config/products/<slug>.json, @secret pointers become env: references, the allow and deny text exports and the registry are consumed, and status flags move to data/product-status.
- Schema 2 (transform): Adopt layout.json: per-product status, inventory and incidents gather under data/products/<slug>/, escalation state moves to data/escalation/, the incident procedure moves to notes/, and the license copy, the unused turn-ledger notes and the secrets README and templates are consumed.
<!-- /generated:config-versions -->

## Migrating From the Legacy Layout

Companions written before schema 1 hold `registry.json` and `products/<slug>/policy.json`,
`product.json`, `allowlist.txt` and `denylist.txt`. Run `config_cli.py migrate` to read the plan,
then `migrate --apply --previous-release <installed release>` and commit in the companion. The
allow and deny text exports are consumed when they match the policy; a difference stops the
migration until `--prefer <file>` names the right one. `@secret:<product>.<name>` pointers become
`env:<NAME>`, matching the variable names of the product's credential template; a policy root of
`<PRODUCT_ROOT>` takes the root from product.json, and a root that is not an absolute path becomes
null. Status flags move to `data/product-status/<slug>.json`.

## Reminder Persistence Setup

Set `AUTO_SUPPORT_REMINDER_PY` to the installed `schedule-reminder` CLI. The database defaults to
`reminders.db` in the companion's `support-log` node; `SCHEDULE_DB_PATH` or `--db` selects another
absolute database inside a PRIVATE worktree. Initialize it once:

```bash
python -m fleet_guards.layout_cli path <auto-support> support-log --write --sub reminders.db
python "$AUTO_SUPPORT_REMINDER_PY" --db <that path> init
```

Require both a successful JSON receipt and exit code. The bridge checks the database and its SQLite
sidecars before every writing call; an unset path, a path outside any Git worktree, a nested
repository or a hard link stops before persistence. It never inherits a default database from the
reminder installation. [escalation.md](skills/auto-support/reference/escalation.md#reminder-persistence)
defines receipt validation, replay and transitions.

## Escalation State

Escalation state lives in the companion's `escalation` group: `data/escalation/state.json`, with
the dispatch lock `dispatch.lock` and the staging file `state.json.tmp` beside it, all resolved by
address through `fleet_guards`. An unresolved companion fails before dispatch; there is no in-repo fallback. The destination must sit inside a Git worktree
that is not this tool tree, with no parent traversal, `.git` components, alternate streams, links or
hard links.
