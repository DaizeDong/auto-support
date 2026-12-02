"""Product selection and policy helpers over the loaded configuration (CONFIG.md).

The fields, their defaults and their validation live in config.schema.json; skill_config.py loads
and validates them. This module selects one product, resolves its documentation root and holds the
one cross-field check the schema cannot express.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re

_SCHEMA = json.loads((Path(__file__).resolve().parents[3] / "config.schema.json").read_text(encoding="utf-8"))
_PRODUCT = _SCHEMA["$defs"]["product"]["properties"]
DEFAULT_ALLOW = list(_PRODUCT["index_allowlist"]["default"])
DEFAULT_DENY = list(_PRODUCT["secret_denylist"]["default"])
DEFAULT_CONFIDENCE = {k: v["default"] for k, v in _PRODUCT["confidence"]["properties"].items()}
REPLY_MODES = set(_PRODUCT["reply_mode"]["enum"])
LEGACY_ENV = "AUTO_SUPPORT_POLICY"
PRODUCT_ENV = "AUTO_SUPPORT_PRODUCT"


class PolicyError(ValueError):
    pass


def valid_slug(value):
    return isinstance(value, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value) is not None


def check_bands(view):
    """Cross-field check (config.schema.json x-config.checks): high_band is at least both minima."""
    out = []
    for product in (view.get("products") or {}).values():
        conf = product.get("confidence") or {}
        if conf.get("high_band", 1) < max(conf.get("retrieval_min", 0), conf.get("faithfulness_min", 0)):
            out.append("config/products/*.json /confidence/high_band: must be at least retrieval_min and faithfulness_min")
    return out


def refuse_legacy_env():
    if os.environ.get(LEGACY_ENV):
        raise PolicyError("%s is retired; migrate the companion (config_cli.py migrate) and select the product "
                          "with --product or %s" % (LEGACY_ENV, PRODUCT_ENV))


def load_product(start, cli=None, *, config_dir=None):
    """(slug, product view) for the selected product, or raise PolicyError naming the fix."""
    import skill_config as sc
    refuse_legacy_env()
    try:
        cfg = sc.load_config(start, cli=cli, config_dir=config_dir)
    except sc.ConfigProblem as exc:
        raise PolicyError("%s: %s" % (type(exc).__name__, exc)) from None
    products = cfg.collection("products")
    slug = cfg.get("settings", "/product")
    if slug is None:
        if len(products) != 1:
            raise PolicyError("%d products are configured; name one with --product or %s"
                              % (len(products), PRODUCT_ENV))
        slug = next(iter(products))
    if slug not in products:
        raise PolicyError("product %s is not configured; add config/products/%s.json" % (slug, slug))
    return slug, products[slug]


def resolve_product_root(product):
    """The product's documentation root as an existing absolute directory."""
    root = product.get("product_root")
    if root is None:
        raise PolicyError("product_root is null: the product's public docs are not available on this machine; "
                          "run config_cli.py set products:<slug> /product_root <absolute dir>")
    if not Path(root).expanduser().is_absolute():
        raise PolicyError("product_root must be an absolute directory")
    result = Path(root).expanduser().resolve()
    if not result.is_dir():
        raise PolicyError("product_root directory does not exist")
    return result
