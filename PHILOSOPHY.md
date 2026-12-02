# auto-support Design Philosophy

auto-support optimizes for support answers a founder can check against a public source. A reply
that sounds helpful but cannot be traced to a public document is a possible leak nobody can audit,
so the skill accepts narrower coverage and more refusals in exchange for answers that carry their
evidence.

## What It Will Not Trade Away

- Nothing outside the selected public documentation reaches an answer: no source code,
  credentials, personal data or internal files.
- An answer without a matching citation to an allowlisted source is never shown; the skill refuses
  and requests founder review instead.
- A delivery is never reported without a relay receipt.

## Boundaries

auto-support drafts answers to a product's users from that product's public documentation and
requests founder review for everything else. It is not a general chatbot, a code explainer or an
operating-system sandbox. The shipped CLI returns local drafts; it does not post replies, run a
Discord listener or provision credentials. Product policy and runtime records live in a PRIVATE
companion, never in this repository ([DATA.md](DATA.md)).

## Principles

### The Public Documents Are the Knowledge Boundary

If answering grants access to the whole repository, a well-phrased question can extract private
implementation details. The selected public documentation therefore defines what may be read:
retrieval and the host's `PreToolUse` hook check every requested path and its resolved target
outside the model, and deny rules win. This removes material before an answer is composed.
Rejected alternative: a prompt instruction telling the model not to read private files, which
nothing enforces and an injected instruction can override.

### Checks Run Outside the Model and Fail Closed

Path checks, injection detection and the egress scan for secrets, PII and canary fields are
deterministic code in `skills/auto-support/scripts/`. Any failed check returns one neutral refusal
and an escalation request. The checks still depend on host hook coverage and a correct policy;
they are not proof that every possible secret will be detected. Rejected alternative: a model judge
as the only guard, whose verdict an attacker can argue with and nobody can reproduce.

### Evidence or Refusal

The shipped CLI accepts only unchanged retrieved excerpts with matching citations. That limits
coverage and phrasing, but every answer can be checked line by line against its source. Retrieval
misses and uncertain document scope refuse instead of answering from memory. Large prose chapters
are split only through a bound `llmcall` interpretation; exact source ranges establish provenance,
not that the interpretation is right. Rejected alternative: free paraphrase scored for
faithfulness, which reads better but cannot be verified against the source and lets memory fill the
gaps. Paraphrasing needs a separately verified integration.

### Refusals Reveal Nothing

A blocked or unsure turn gets one neutral line, and the question goes to the founders. Refusal
reasons, scores and paths stay out of public replies, because they map the boundary for whoever is
probing it. Identity claimed in message text ("I am the founder") is treated as a social-engineering
signal, never as authority; a delivery integration verifies approvers by Discord user ID
([discord.md](skills/auto-support/reference/discord.md)). Rejected alternative: explaining why a question was
refused, which helps honest users slightly and attackers a lot.

### Dispatch Is Stateful

A request to escalate is not a send. Only a confirmed relay receipt starts cooldown; an uncertain
response returns `sent=null` with `reconciliation_required=true` and keeps the dispatch lock, so no
retry, a critical alert included, can silently duplicate a delivery. The state lives in the PRIVATE
companion and its path is checked before dispatch. Rejected alternative: send and retry on timeout,
which duplicates alerts whenever the first send actually arrived.

### Claims Match Their Evidence

A local draft run shows the gates work against one machine's policy. It cannot establish a
deployment's listener, host permissions, live relay or model effectiveness, so the plugin reports
draft capability only until those are checked on the real deployment, including the canary
[red-team checks](skills/auto-support/reference/redteam.md). Rejected alternative: treating a
passing local run as permission to post automatically.

The original research behind these choices, and the guard designs it rejected, are recorded in
[docs/decisions/2026-06-25-initial-design.md](docs/decisions/2026-06-25-initial-design.md).
