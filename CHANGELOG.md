# Changelog

## 7.1.0 (2026-12-05)

v5's decision rules come back; v7's reply rules, lints and priority rules stay. Why: a dry comparison of v5 and
v7.0.0 on 20 graded tickets. v5 decided best (verdicts 75 %, duplicates 75 %, promote 100 %); v7.0.0 wrote the most
postable replies (80 %, v5 60 %) and set priority best (85 %, v5 80 %), but its verdicts fell to 60 %, duplicates to
60 % and promote to 89 %. Its misses: duplicate and promote swapped, deliberate refusals called features, wrong
duplicate targets, and failures it had confirmed from the source called needs_info or support. With n=20 and partial
blinding the gap is suggestive, so only rules with a general pattern behind a miss changed.

- **`decide` is back in the one-agent loop** (AGENTS.md step 3, RULES.md 1, repro page step 1). v7 ran `facts` only,
  so the route and the hints `decide` prints (a same-signature ticket to compare before a verdict, the UI callers to
  read for a refused parameter) never reached the agent. The six first-pass answers and `decide` are pasted before
  the verdict, and each hint is answered. The gate (`--by repro`) now blocks a decision with no `decide` output; a
  team repro lane pastes the queue file's hints as a `queue:` line instead.
- **Duplicate discipline from v5** (RULES.md 4, repro page questions 1 and 6, first-pass question 5): open the
  tickets in `similar_answered` as well as `similar_to_open` (v7 had dropped the answered ones); the target is the
  answered ticket, its issue beside it and never instead of it; a family's target is the canonical ticket in the
  family table. An issue filed from this very ticket is its promotion, never its canonical.
- **Family table:** the three Intel start-up families point at their v5 canonical ticket again (v7.0.0 had moved them
  to a newer report of the same crash).
- **Deliberate refusals are support, never feature** (RULES.md 1, repro page questions 3 and 4, the verdict row in
  tickets-ref-commands.md, TK42's message). v7.0.0 added "feature if the ask remains"; that is gone, and "not
  supported yet" is a feature only when no deliberate guard was found.
- **A source read is a result** (v5's question 5 sentence, back in the repro page and RULES.md 1): a source read
  that shows the app doing what the reporter saw is reproduced, not needs_info. TK44 accepts `source_path:
  <file>:<line>, <what the app sends>` beside `standin_follows_steps` for a reproduced verdict from a stand-in.
- Kept from 7.0.0 unchanged: every reply rule and lint (no reporter values, no unrun workarounds, the private-ticket
  rule, the fresh-context check, the action's last line), the priority table, layers, promote body rules.
- Tests: 7 new checks in tests/test_tickets.py (gate and `decide`, TK44 `source_path`, TK42, the family canonical).
  To keep the repro page under the one-page cap, two sentences there were shortened (the intro's time box, which the
  loop repeats, and the follow-up note, which AGENTS.md and the follow-up template carry).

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
