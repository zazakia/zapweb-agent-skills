#!/usr/bin/env python3
"""Validate purchase-order JSON produced by the purchase-order-extraction skill.

Checks required fields, line-item math, subtotal/VAT/total consistency, and
flags low-confidence fields for human review. Dependency-free (Python 3.9+).

Usage:
    python3 tools/po_validator.py [--min-confidence 0.9] [--strict] FILE.json

Exit code 0 = internally consistent, 1 = at least one error found.
Warnings fail the run only with --strict.
"""

import argparse
import json
import sys

TOLERANCE = 0.01  # one centavo of rounding


def close(a, b, tol=TOLERANCE):
    return a is not None and b is not None and abs(a - b) <= tol


def validate(po, min_confidence=0.9):
    """Return (errors, warnings) lists of strings for a PO dict."""
    errors, warnings = [], []

    if not isinstance(po, dict):
        return ["top-level value is not a JSON object"], warnings

    if not po.get("po_number"):
        warnings.append("po_number is missing")
    if po.get("total") is None:
        errors.append("total is missing")

    items = po.get("line_items")
    if not isinstance(items, list) or not items:
        errors.append("line_items is missing or empty")
        items = []

    line_sum = 0.0
    for idx, item in enumerate(items, start=1):
        label = f"line {item.get('line_no', idx)}"
        qty, price, amount = item.get("quantity"), item.get("unit_price"), item.get("amount")
        if qty is None or price is None or amount is None:
            errors.append(f"{label}: quantity, unit_price and amount are all required")
            continue
        if not close(qty * price, amount):
            errors.append(
                f"{label}: quantity x unit_price = {qty * price:.2f}, "
                f"but amount is {amount:.2f}"
            )
        line_sum += amount
        conf = item.get("confidence")
        if conf is not None and conf < min_confidence:
            warnings.append(f"{label}: confidence {conf:.2f} below {min_confidence:.2f}")

    total, subtotal, vat = po.get("total"), po.get("subtotal"), po.get("vat_amount")
    if items and total is not None:
        # Lines may sum to the subtotal (VAT-exclusive) or the total (inclusive).
        if not (close(line_sum, total) or close(line_sum, subtotal)):
            errors.append(
                f"line amounts sum to {line_sum:.2f}, matching neither "
                f"subtotal ({subtotal}) nor total ({total})"
            )
    if subtotal is not None and vat is not None and total is not None:
        if not close(subtotal + vat, total):
            errors.append(
                f"subtotal + vat_amount = {subtotal + vat:.2f}, but total is {total:.2f}"
            )
    if po.get("vat_inclusive") and vat is not None and total:
        rate = po.get("vat_rate", 0.12)
        expected_vat = total - total / (1 + rate)
        if not close(vat, expected_vat, tol=0.05):
            warnings.append(
                f"vat_amount {vat:.2f} differs from {rate:.0%} VAT-inclusive "
                f"expectation {expected_vat:.2f}"
            )

    for field, conf in (po.get("confidence") or {}).items():
        if isinstance(conf, (int, float)) and conf < min_confidence:
            warnings.append(f"field {field}: confidence {conf:.2f} below {min_confidence:.2f}")
    for field in po.get("missing_fields") or []:
        warnings.append(f"missing field reported by extractor: {field}")
    for field in po.get("ambiguous_fields") or []:
        warnings.append(f"ambiguous field reported by extractor: {field}")

    return errors, warnings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help="path to extracted PO JSON ('-' for stdin)")
    parser.add_argument("--min-confidence", type=float, default=0.9)
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as failures")
    args = parser.parse_args(argv)

    raw = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    try:
        po = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON: {exc}")
        return 1

    errors, warnings = validate(po, min_confidence=args.min_confidence)
    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARNING: {message}")
    if errors or (args.strict and warnings):
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"OK: PO {po.get('po_number') or '(no number)'} is internally consistent "
          f"({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
