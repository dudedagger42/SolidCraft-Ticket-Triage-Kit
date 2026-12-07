# Changelog

## 7.2.2 (2026-12-07)
- Fix: 7.2.1's type check read the wrong table column and never fired; it reads `ty` now, with a test.

## 7.2.1 (2026-12-07)
- From the first live sweep: `lint-groups` blocks a mechanical group whose members differ in type (bug, feature, question). The sweep page says how to save an inline `get_ticket` result (Write it verbatim, then `redact`) and that the table is read whole.

## 7.2.0 (2026-12-07)
- The first sweep (or one after a gap over 24 h) is a catch-up: every same-signature candidate fetched, cap 150. `lint-groups` blocks a hand-written saved ticket on a mechanical member.

Duplicates move out of per-ticket triage into a whole-queue sweep (the maintainer: run it every 6 hours with a Sonnet agent
that loads all the issues into context and groups them).

- **New page [docs/tickets-dup-sweep.md](docs/tickets-dup-sweep.md):** a Sonnet session every 6 hours (lock file
  `state/sweep/LOCK`) pages `search_tickets` for every open ticket, compacts the pages into one table, reads it whole
  with `list_groups` and the linked issues, and groups tickets by meaning. **Mechanical** groups (same signature,
  failing command and error, checked on each member's saved ticket) are marked onto the canonical (the promoted
  ticket, else the one we answered, else the oldest; the issue beside it), at most 40 per sweep, the rest queued.
  **Meaning** groups are never closed by the sweep: they go to `state/sweep/groups.json` as hints. A generic blend
  status (1001, 1006), a crash bucket, members on different issues and a closed canonical issue are never
  mechanical. It writes `state/sweep/<stamp>/report.md`.
- **New `kit/dupsweep.py`** (stdlib): `compact` (redacted one-line-per-ticket TSV: no handles, emails, paths or
  coordinates; in-app titles folded into their signature), `lint-groups` (schema, all three fields equal across a
  mechanical group and equal to the saved tickets, canonical rules, one group per ticket, members still open),
  `plan --cap 40` (the exact `mark_duplicate` calls with a reply that passes the ticket lints, TK11/TK27/TK33/TK37,
  and links the issue), `hints` (a ticket's group for per-ticket triage; a sweep over 12 hours old counts as none).
- **Per-ticket triage** (RULES.md 4, AGENTS.md, BATCHING.md, the first-pass and repro pages, the checklist and two
  examples): no duplicate search of its own (no `list_groups`, no duplicate `search_tickets`); it reads the sweep's
  group with `dupsweep.py hints`. No group → not a duplicate, unless its own run proves the same failure as a ticket
  the sweep missed: then it marks it and logs it in `state/sweep/missed.jsonl` for the next sweep. Everything else
  in 7.1 is unchanged; to keep the repro page under its one-page cap, "also when the error looks new" was cut from
  the issue-search line ("on every ticket" already says it).
- **No ticket notes:** the tickets MCP has no private note on a ticket (`add_note` is for pull requests, `comment` is
  seen by the reporter), so the sweep's group hints live only in `groups.json`, read through `hints`.
- Dry run 2026-12-07 (read-only): 2,889 open tickets in 29 pages; the compact table with the server groups and
  linked issue titles is 309k chars, about 77k tokens: one Sonnet context with room to reason. Split fallback:
  `compact --type b` and `--type fq`.
- Tests: new tests/test_dupsweep.py (compact, lint-groups, plan, hints, the docs).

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
