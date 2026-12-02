"""Schema 0 -> 1: the registry, policy.json and product.json layout becomes config/products/<slug>.json.

Pure over {companion path: parsed content}. A file left out of the result is consumed. Messages name
paths as patterns and fields as pointers, never values.

- product_root: the policy's explicit root wins, `<PRODUCT_ROOT>` defers to product.json, and anything
  that is not an absolute path (a placeholder or a deferral note) becomes null.
- allow and deny lists come from policy.json. The allowlist.txt and denylist.txt exports are consumed
  when they list the same globs; a difference is a conflict, settled with --prefer naming the winner.
- `@secret:<product>.<name>` and `@secret:<name>` pointers become `env:<NAME>`, the variable the
  delivery launcher injects from secrets/<slug>.discord.env. A literal value refuses the migration.
- An escalation or Discord block that was never filled in (a placeholder guild id) is dropped.
- Status flags (product status, secrets_captured, redteam_passed_on_real_product) move to
  data/product-status/<slug>.json.
"""
import re

import skill_config as sc

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ABSOLUTE = re.compile(r"^(?:[A-Za-z]:[\\/]|/)")
LEGACY = re.compile(r"^(?:registry\.json|products/[^/]+/[^/]+)$")


def _absolute(value):
    return isinstance(value, str) and "<" not in value and not value.startswith("@") and bool(ABSOLUTE.match(value))


def _ref(value, where):
    """A secret pointer in the new reference form."""
    if isinstance(value, str) and re.match(r"^(env:|artifact:)", value):
        return value
    if isinstance(value, str) and value.startswith("@secret:"):
        name = value[len("@secret:"):].rpartition(".")[2]
        name = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").upper()
        if name and not name[0].isdigit():
            return "env:" + name
    raise sc.ConfigError("products/*/policy.json %s is not a secret pointer; replace it with an @secret: or env: "
                         "reference in the companion, commit, and rerun" % where)


def _lines(text):
    return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


def _prefers(ctx, suffix):
    return any(p.replace("\\", "/").endswith(suffix) for p in ctx.get("prefer", []))


def _escalation(esc):
    out = {}
    if "founder_channel" in esc:
        out["founder_channel"] = _ref(esc["founder_channel"], "/escalation/founder_channel")
    for key in ("relay_cmd", "dedup_window_sec", "group_wait_sec", "critical_topics"):
        if key in esc:
            out[key] = esc[key]
    routing = esc.get("severity_routing")
    if isinstance(routing, dict):
        out["severity_routing"] = {k: routing[k] for k in ("critical", "low") if k in routing}
    if esc.get("webhook"):
        out["webhook"] = {"url": _ref(esc["webhook"], "/escalation/webhook")}
    return out


def _discord(discord, approvers):
    guild = discord.get("guild_id")
    if not (isinstance(guild, str) and guild.isdigit()):
        return None
    out = {"guild_id": guild}
    if "support_channels" in discord:
        out["support_channels"] = [_ref(v, "/discord/support_channels/*") for v in discord["support_channels"]]
    out["approver_user_ids"] = [_ref(v, "/approver_user_ids/*") for v in approvers]
    for key in ("intents", "trigger"):
        if key in discord:
            out[key] = discord[key]
    return out


def migrate(tree, ctx):
    out = {path: value for path, value in tree.items() if not LEGACY.match(path)}
    registry = tree.get("registry.json")
    entries = {}
    if isinstance(registry, dict) and isinstance(registry.get("products"), list):
        entries = {e["slug"]: e for e in registry["products"] if isinstance(e, dict) and isinstance(e.get("slug"), str)}
    slugs = sorted({path.split("/")[1] for path in tree if path.startswith("products/")})
    for slug in slugs:
        if not SLUG.match(slug):
            raise sc.ConfigError("a products/* directory is not a kebab-case slug; rename it, commit, and rerun")
        policy = tree.get("products/%s/policy.json" % slug) or {}
        product = tree.get("products/%s/product.json" % slug) or {}
        if not isinstance(policy, dict) or not isinstance(product, dict):
            raise sc.ConfigError("products/*/policy.json or product.json is not a JSON object; fix it and rerun")
        doc = {}
        root = policy.get("product_root")
        if root in (None, "<PRODUCT_ROOT>"):
            root = product.get("product_root")
        doc["product_root"] = root if _absolute(root) else None
        for key, export in (("index_allowlist", "allowlist.txt"), ("secret_denylist", "denylist.txt")):
            listed = policy.get(key)
            text = tree.get("products/%s/%s" % (slug, export))
            if isinstance(text, str) and listed is not None and _lines(text) != listed:
                if _prefers(ctx, export):
                    listed = _lines(text)
                elif not _prefers(ctx, "policy.json"):
                    raise sc.ConfigError("products/*/%s differs from policy.json /%s; rerun with --prefer naming the "
                                         "file that is right, or edit one to match and commit" % (export, key))
            if listed is not None:
                doc[key] = listed
        confidence = policy.get("confidence") if isinstance(policy.get("confidence"), dict) else {}
        doc["confidence"] = {k: confidence[k] for k in ("retrieval_min", "faithfulness_min", "high_band") if k in confidence}
        if "reply_mode" in policy:
            doc["reply_mode"] = policy["reply_mode"]
        if isinstance(policy.get("escalation"), dict) and policy["escalation"]:
            doc["escalation"] = _escalation(policy["escalation"])
        if isinstance(policy.get("discord"), dict):
            discord = _discord(policy["discord"], policy.get("approver_user_ids") or [])
            if discord:
                doc["discord"] = discord
        out["config/products/%s.json" % slug] = doc
        entry = entries.get(slug, {})
        status = {}
        if isinstance(product.get("status") or entry.get("status"), str):
            status["status"] = product.get("status") or entry.get("status")
        for flag in ("secrets_captured", "redteam_passed_on_real_product"):
            if isinstance(entry.get(flag), bool):
                status[flag] = entry[flag]
        if status:
            out["data/product-status/%s.json" % slug] = status
    return out
