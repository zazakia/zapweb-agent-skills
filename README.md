# ZapWeb Agent Skills

Practical, reusable [Agent Skills](https://agentskills.io) and small developer
tools for business automation, maintained by [ZapWeb](https://zapweb.app).

These skills came out of real order-to-cash and back-office automation work:
extracting purchase orders with an LLM, checking whether a bill was actually
paid before reminding anyone, and triaging sign-in alerts without spamming the
account owner. Each skill is plain Markdown, so it works with any agent that
reads `SKILL.md` files (Claude Code, Qoder, Codex, Cursor, and others).

## Skills

| Skill | What it does |
| --- | --- |
| [`purchase-order-extraction`](skills/purchase-order-extraction/SKILL.md) | Extract a purchase order into strict JSON with per-field confidence, VAT and line-math checks, and an explicit list of missing or ambiguous fields. Never invents values. |
| [`payment-status-checks`](skills/payment-status-checks/SKILL.md) | Verify whether a bill, card, or loan payment is already paid — by matching receipts and confirmations — before sending any "due" reminder. |
| [`sign-in-alert-triage`](skills/sign-in-alert-triage/SKILL.md) | Collect account sign-in alerts, cluster them into sessions by device/location/time, and ask for one confirmation per session instead of one per email. |

## Tools

### `po_validator.py`

A dependency-free Python validator for the JSON produced by the
purchase-order-extraction skill. It checks required fields, line-item math
(`quantity × unit_price = amount`), subtotal/VAT/total consistency, and flags
low-confidence fields for human review.

```bash
python3 tools/po_validator.py examples/sample_po.json
python3 tools/po_validator.py --min-confidence 0.9 path/to/extracted_po.json
```

Exit code `0` means the document is internally consistent; `1` means at least
one error was found. Warnings (for example, a low-confidence field) are printed
but do not fail the run unless `--strict` is passed.

## Using the skills

Copy a skill folder into your agent's skills directory, for example:

```bash
cp -r skills/purchase-order-extraction ~/.agents/skills/
```

Or point your agent at this repository and let it load the `SKILL.md` files
directly.

## Development

```bash
python3 -m unittest discover -s tests -v
```

No third-party dependencies; Python 3.9+ only.

## License

[MIT](LICENSE)
