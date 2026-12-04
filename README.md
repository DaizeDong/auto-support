# auto-support

<!-- generated:languages -->
**English** | [简体中文](README_CN.md)
<!-- /generated:languages -->

Draft cited answers to product questions from public documentation, with path and content checks
outside the model and escalation requests for anything the docs cannot support.

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v3.0.2](https://img.shields.io/badge/Version-v3.0.2-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## What It Is

A Claude Code plugin for answering a product's Discord users from that product's public docs. The
selected docs are an allowlisted knowledge boundary: retrieval and a `PreToolUse` hook check every
path outside the model, the draft must carry unchanged excerpts with matching citations, and an
egress check scans for secrets, PII and canary fields before anything is shown. Any failed check
returns one neutral refusal and an escalation request to the founders. Why it is built this way is
in [PHILOSOPHY.md](PHILOSOPHY.md); the gates are in
[security-model.md](skills/auto-support/reference/security-model.md).

It is not a general chatbot or a code explainer, and it never answers from memory. The shipped CLI
returns local drafts; it does not post replies or run a Discord listener.

## Install

<!-- generated:install -->
```text
/plugin install github:DaizeDong/auto-support
```
<!-- /generated:install -->

Companion discovery uses the `fleet_guards` package: clone
[fleet-guards](https://github.com/DaizeDong/fleet-guards), record it with
`git config --global fleet.guards <checkout>`, then run
`pip install -e "$(git config --get fleet.guards)"`. In a source checkout, also run
`git config core.hooksPath .githooks`.

Every setting, its default and the setup commands are in [CONFIG.md](CONFIG.md), generated from
[config.schema.json](config.schema.json). Configuration needs `jsonschema>=4.17`. In short, with an
empty PRIVATE clone as the companion:

```bash
python skills/auto-support/scripts/config_cli.py init --config-dir ../auto-support-config
python skills/auto-support/scripts/config_cli.py set products:example /product_root /srv/acmecorp/public-docs --config-dir ../auto-support-config
python skills/auto-support/scripts/verify_config.py --config-dir ../auto-support-config
python skills/auto-support/scripts/answer_pipeline.py --config-dir ../auto-support-config --query "How do I install the SDK?"
```

A passing turn returns a draft citing its source, such as `usage.md:1`; a blocked or unsure turn
returns one neutral line and an escalation request, which is not a delivery receipt.

## Limits

- Answers are literal retrieved excerpts. Paraphrasing needs a separately verified integration.
- Splitting large prose chapters depends on the installed `llmcall` judge. Exact source ranges prove
  provenance, not that the interpretation is right; see
  [source-scope.md](skills/auto-support/reference/source-scope.md).
- Host hook coverage, the Discord listener, secret provisioning and live relay delivery must be
  checked on the real deployment, including the [red-team checks](skills/auto-support/reference/redteam.md),
  before any mode beyond drafting is enabled. No operating-system sandbox is installed.
- Configuration and runtime records live only in a PRIVATE `auto-support-config` companion, laid
  out by [layout.json](layout.json), one described tree; retention and recovery are in
  [DATA.md](DATA.md). Writes refuse any destination outside a
  Git worktree or inside this repository, with no in-repo fallback. These are path checks only:
  nothing checks visibility, so create the companion's GitHub remote as PRIVATE before adding data.
- Turn persistence requires `schedule-reminder` and an explicitly initialized database.

## Documentation

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)
- [DATA.md](DATA.md)
- [PHILOSOPHY.md](PHILOSOPHY.md)
<!-- /generated:docs -->

The [initial design record](docs/decisions/2026-06-25-initial-design.md) keeps the research and the
rejected guard designs that PHILOSOPHY.md cites. Changes are in [CHANGELOG.md](CHANGELOG.md).

## Acknowledgements and Citation

Built with [skill-smith](https://github.com/DaizeDong/skill-smith) (MIT); auto-support keeps its own [LICENSE](LICENSE). To cite auto-support, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).

## License

MIT, see [LICENSE](LICENSE).
