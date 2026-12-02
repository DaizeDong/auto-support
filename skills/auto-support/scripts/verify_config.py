#!/usr/bin/env python3
"""Draft readiness of one configured product (CONFIG.md).

Loads the companion through skill_config.py (discovery, stamp, stored and effective validation and
the high_band check), selects the product (--product, AUTO_SUPPORT_PRODUCT, else the sole one) and
confirms its documentation root is an existing absolute directory. `config_cli.py doctor` reports
the whole companion; this answers whether a draft can run now. Exit 0 = draft ready, 1 = not ready.

Usage:
  python verify_config.py [--config-dir <dir>] [--product <slug>]

It never resolves a secret and never prints a configured value other than paths.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import policy as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Report draft readiness of one configured product.",
                                 argument_default=argparse.SUPPRESS)
    ap.add_argument("--config-dir", help="the companion root; taken on trust")
    ap.add_argument("--product", help="configured product slug")
    a = vars(ap.parse_args())
    print("Draft readiness for skill 'auto-support'")
    try:
        slug, product = P.load_product(__file__, cli=a)
    except P.PolicyError as exc:
        print("  [FAIL] configuration loads -> %s" % exc)
        print("NOT READY")
        return 1
    print("  [PASS] configuration loads (schema, stamp, high_band check)")
    print("  [PASS] product selected: %s" % slug)
    ok = True
    try:
        root = P.resolve_product_root(product)
        print("  [PASS] documentation root: %s" % root)
    except P.PolicyError as exc:
        print("  [FAIL] documentation root -> %s" % exc)
        ok = False
    print("  reply_mode: %s (the shipped CLI always drafts)" % product["reply_mode"])
    for group in ("escalation", "discord"):
        print("  %s: %s" % (group, "configured for a delivery integration" if group in product else "off"))
    if not ok:
        print("NOT READY")
        return 1
    print("DRAFT READY: configuration and public-docs root validated. Discord delivery and live retrieval remain unverified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
