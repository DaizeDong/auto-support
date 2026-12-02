"""Generate the synthetic public examples without reading live records.

Runtime-state examples are fixed strings. Config examples get one `<file name>.example` per declared
document from config.schema.json (a collection item is named after its document), built from each
field's synthetic `examples`, else its default; optional groups are included so every field shows.
The default writes at the repository root; --out emits the flat copy fleet-guards data_boundary.py checks.
"""
import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FILES = {
    "escalation_state.json.example": "{}\n",
    "escalation_state.json.lock.example": "escalation dispatch in progress\n",
    "escalation_state.json.tmp.example": "{}\n",
}


def build(schema, node):
    while isinstance(node, dict) and "$ref" in node:
        target = schema
        for part in node["$ref"][2:].split("/"):
            target = target[part]
        node = dict(target, **{k: v for k, v in node.items() if k != "$ref"})
    if node.get("examples"):
        return node["examples"][0]
    if "default" in node:
        return node["default"]
    if node.get("type") == "object" and "properties" in node:
        return {k: build(schema, sub) for k, sub in node["properties"].items()}
    if node.get("type") == "object" and isinstance(node.get("additionalProperties"), dict):
        return {"example": build(schema, node["additionalProperties"])}
    if node.get("type") == "array":
        return [build(schema, node["items"])] if isinstance(node.get("items"), dict) else []
    kind = node.get("type")
    kind = [t for t in kind if t != "null"][0] if isinstance(kind, list) else kind
    return {"integer": node.get("minimum", 0), "number": node.get("minimum", 0), "boolean": False}.get(kind, "example")


def config_examples(out):
    schema = json.loads((REPO / "config.schema.json").read_text(encoding="utf-8"))
    rows = {a["artifact_id"]: a["path_pattern"]
            for a in json.loads((REPO / "storage.contract.json").read_text(encoding="utf-8"))["artifacts"]}
    for doc, spec in schema["x-config"]["documents"].items():
        pattern = rows[spec["artifact"]]
        value = build(schema, schema["properties"][doc])
        if "*" in pattern:
            value = value["example"]
        name = pattern.rsplit("/", 1)[-1].replace("*", doc) + ".example"
        (Path(out) / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    out = args.out or REPO
    out.mkdir(parents=True, exist_ok=True)
    for name, content in FILES.items():
        (out / name).write_text(content, encoding="utf-8", newline="\n")
    config_examples(out)


if __name__ == "__main__":
    main()
