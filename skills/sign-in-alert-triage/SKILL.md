---
name: sign-in-alert-triage
description: Collect account sign-in and security alerts, cluster them into sessions by device, location, and time, and ask the account owner for one confirmation per session. Use when reviewing security mail or preparing a briefing with sign-in notices.
---

# Sign-In Alert Triage

## Collect every notice in the window

- Search connected mail for sign-in and security notices across the whole
  window being reported on, with broad terms (`sign in`, `new login`,
  `security alert`, `verification`) so a notice does not hide behind one
  wording.
- Read each notice in full and record the service, time, device, and
  location it states. A subject line or snippet is a lead back to the
  message, not the record of the sign-in.

## Cluster notices into sessions

- Group notices that share the same device, location, and close times into
  one session. One person signing in to three services on one phone is one
  session, not three alarms.
- Keep notices that differ in device, location, or time as separate
  sessions. When times are close but device or location conflicts, keep
  them separate and name the conflict.
- Say when a notice lacks device or location details instead of guessing
  which session it belongs to.
- Password changes, recovery-email additions, and passkey additions are
  higher severity than a plain sign-in; surface them first even inside a
  cluster.

## Present the sessions for confirmation

- List each session once: services, time, device, location.
- Ask the owner to confirm each session once, rather than service by service.
- For a session the owner does not recognize, name the next step: reset the
  password, revoke sessions, and turn on multi-factor authentication.
- State which accounts were checked and the window they cover, so a missing
  notice is visible.
- Once the owner confirms a session as theirs, do not flag it again.
