"""Schema 1 -> 2: the companion follows layout.json, one tree designed from what the skill keeps.

Pure over {companion path: parsed content}. A file left out of the result is consumed. Paths are
named as patterns, never by a real product key.

- Per-product operator records gather under data/products/<slug>/: status.json from
  data/product-status/<slug>.json, inventory.md from inventory/<slug>.md and incidents.jsonl from
  metrics/<slug>/incidents.jsonl, byte for byte.
- Escalation state moves to data/escalation/state.json and a retained dispatch lock to
  data/escalation/dispatch.lock, from either the data/ or the root location.
- The incident procedure moves to notes/incident-response.md with its ledger path updated.
- Consumed: the companion LICENSE copy, metrics/SCHEMA.md (a turn ledger nothing writes),
  secrets/README.md, secrets/.gitkeep and secrets/*.env.template; the generated README lists the
  credential node and the product document names every variable as an env: reference.
"""
import re

import skill_config as sc

PER_PRODUCT = [
    (re.compile(r"^data/product-status/([a-z0-9]+(?:-[a-z0-9]+)*)\.json$"), "status.json"),
    (re.compile(r"^inventory/([a-z0-9]+(?:-[a-z0-9]+)*)\.md$"), "inventory.md"),
    (re.compile(r"^metrics/([a-z0-9]+(?:-[a-z0-9]+)*)/incidents\.jsonl$"), "incidents.jsonl"),
]
ESCALATION = {"escalation_state.json": "state.json", "data/escalation_state.json": "state.json",
              "escalation_state.json.lock": "dispatch.lock", "data/escalation_state.json.lock": "dispatch.lock"}
CONSUMED = re.compile(r"^(?:LICENSE|metrics/SCHEMA\.md|secrets/README\.md|secrets/\.gitkeep|secrets/[^/]+\.env\.template)$")
RUNBOOK = "runbooks/incident-response.md"


def _put(out, rel, value, source):
    if rel in out:
        raise sc.ConfigError("%s and another source both map to %s; keep one in the companion, commit, and rerun"
                             % (source, rel))
    out[rel] = value


def migrate(tree, ctx):
    out = {}
    for rel, value in tree.items():
        for regex, name in PER_PRODUCT:
            m = regex.match(rel)
            if m:
                _put(out, "data/products/%s/%s" % (m.group(1), name), value, regex.pattern)
                break
        else:
            if rel in ESCALATION:
                _put(out, "data/escalation/" + ESCALATION[rel], value, rel)
            elif rel == RUNBOOK:
                text = value.replace("metrics/<slug>/incidents.jsonl", "data/products/<slug>/incidents.jsonl")
                _put(out, "notes/incident-response.md", text, rel)
            elif CONSUMED.match(rel):
                continue
            else:
                out[rel] = value
    return out
