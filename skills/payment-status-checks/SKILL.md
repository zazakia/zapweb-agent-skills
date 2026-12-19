---
name: payment-status-checks
description: Verify whether a bill, card, or loan payment is already paid before reminding the user that it is due. Use before any due-date reminder, briefing line, or week-ahead note that names an amount as due.
---

# Payment Status Checks

## When this applies

- Before any reminder, briefing line, or note that names a bill, card, or
  loan amount as due — even when no full financial plan is being built.

## Check status before reminding

- A calendar due date, a reminder, and a statement balance are prompts to
  check status. None of them proves a payment is still unpaid.
- Search recent payment confirmations first: connected mail, receipts,
  account records, and statements, for the payee, the amount, and the date.
- Match a confirmation to the bill by payee **and** amount before calling it
  paid. A similar amount for a different bill does not settle this one.
- Verify the amount and due date against the primary source (the bill,
  statement, or issuer notice). When sources disagree, name the conflict and
  phrase the amount and date as unverified.
- Report "paid but unposted" plainly when a receipt shows payment and the
  issuer still shows the amount due. Tell the user to check the issuer
  balance before paying again — double payment is the failure mode here.

## Phrase the reminder

- State a payment as due only when the check found no matching payment.
  Name the sources checked and the date through which they are current.
- Phrase conditionally when status stays unverified: say payment could not
  be verified, give the amount and due date, and name the fastest check the
  user can make.
- Send a correction promptly when later evidence changes a reminder already
  sent. Lead with the corrected status so nobody acts on the earlier note.
- Recheck on the due date itself when a payment may post after the first
  check; a status verified days earlier can go stale.
