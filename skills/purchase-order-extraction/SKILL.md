---
name: purchase-order-extraction
description: Extract a purchase order (PDF, photo, scan, or email) into strict JSON with per-field confidence scores, VAT and line-math checks, and explicit missing/ambiguous field lists. Use when a PO must be encoded into an ERP or accounting system and a human will approve it.
---

# Purchase Order Extraction

## Rules

- Transcribe values exactly as printed. Never invent, round, or "fix" a value.
- If a field is unreadable or absent, set it to `null` and list it under
  `missing_fields`. If two readings are plausible, pick the more likely one,
  lower its confidence, and explain the alternative in `ambiguous_fields`.
- Keep money as numbers (no currency symbols, no thousands separators).
- Dates in ISO format (`YYYY-MM-DD`) when the printed date is unambiguous;
  otherwise `null` plus an `ambiguous_fields` entry.

## Output shape

```json
{
  "po_number": "string or null",
  "po_date": "YYYY-MM-DD or null",
  "buyer": {"name": null, "address": null, "tin": null},
  "supplier": {"name": null, "address": null, "tin": null},
  "currency": "PHP",
  "vat_inclusive": true,
  "line_items": [
    {
      "line_no": 1,
      "item_code": null,
      "description": "string",
      "quantity": 0,
      "unit": null,
      "unit_price": 0,
      "amount": 0,
      "confidence": 0.0
    }
  ],
  "subtotal": null,
  "vat_amount": null,
  "total": null,
  "confidence": {"po_number": 0.0, "total": 0.0},
  "missing_fields": [],
  "ambiguous_fields": []
}
```

## Checks before returning

1. Line math: `quantity × unit_price` should equal `amount` per line
   (allow one centavo of rounding). Report mismatches; do not silently
   adjust either side.
2. Totals: line amounts should sum to the subtotal or total as printed.
3. VAT: if `vat_inclusive` and a VAT rate is printed or standard (12% in the
   Philippines), verify `vat_amount ≈ total − total / 1.12`. Flag, don't fix.
4. Duplicate pages: the same PO photographed twice must be reported once,
   keyed on PO number + page, not treated as two orders.
5. Confidence: score every key field 0–1. Anything below 0.9 goes to human
   review before encoding.

Validate the result with `tools/po_validator.py` in this repository when a
shell is available.
