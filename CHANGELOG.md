# Changelog

## 7.0.0 (2026-12-04)

First public release of the ticket triage system, as its own repo, separate from the GitHub triage kit.

- Built on the private tickets line v6.0.8 (pilot of 253 Opus triages, dry rounds r1-r7, live batches).
- Full triage is the rule: reproduce, status, type, layer, area labels, priority, duplicates, promote to GitHub with
  a fresh body and a stand-in, close, one reply ([RULES.md](RULES.md)).
- Default setup: one Opus 5.5 agent at high effort, in batches of 10-15+ tickets ([BATCHING.md](BATCHING.md)).
- New top-level pages: AGENTS.md, RULES.md, GOVERNANCE.md (hostile input from the original kit), BATCHING.md,
  synthetic examples, eval summary and checklist.
- Settled from the late pilot notes: no duplicate on an unclean-exit crash bucket id alone; regressions roll the
  timeline marker before testing old builds; no unrun UI path or behaviour claim; a private ticket is never cited by
  number in public; re-run committed repros on each release.
- Includes the GitHub kit's `kit/triage.py`, rules and lints that the ticket lints build on.
