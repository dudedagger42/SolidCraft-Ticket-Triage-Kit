# Evaluation

How this kit was tested, what the tests settled, and how to check a lane now.

## What was run (November 2026)

| Test | Size | What it showed |
|---|---|---|
| Opus pilot, six lanes | 253 tickets | The baseline. Verdicts: reproduced 33%, needs_info 20%, support 18%, duplicate 17%, feature 8%, not reproduced 2%, fixed since 2%. Reproductions were a third of the tickets and half the time (mean 18.5 min). Details: [docs/tickets-pilot-findings.md](../docs/tickets-pilot-findings.md). |
| Dry rounds r1-r7: Haiku first pass + Sonnet repro lane | 40 held-out pilot tickets per round | Rules and lints TK01-TK45 came from the misses. Method and bar: [docs/tickets-eval.md](../docs/tickets-eval.md). |
| Loop test: can an Opus reviewer catch the cheap lanes' wrong verdicts? | 79 tickets (r5 + r6) | No. Reading the lanes' evidence, the reviewer's blind verdict matched the adjudicated answer 67% of the time; the lanes alone 70%. It caught 9 of 24 known lane misses and wrongly flagged 8 of 55 right answers. What it missed needed a new run or a stand-in. |
| Live batches with Haiku/Sonnet lanes and an Opus reviewer | 60 tickets per batch | Batch 3: 7 wrong of 60 (88.3% right). Each rewrite of the pages had to fix at least twice what it broke on held-back corrections. |
| Opus alone, high effort | live backlog | Adopted. Accuracy over cost: a wrong triage costs more later in the PR that acts on it. |

**Settled by these tests:**

- One strong agent (Opus 5.5, high effort) does the whole ticket. A cheap first pass plus a reviewer did not beat it,
  because the misses needed evidence (a run, a stand-in, a source read) that reviewing a draft cannot add.
- Triage means the full set of actions ([RULES.md](../RULES.md)), not a comment-only pass.
- Every rule and lint in the kit traces to a miss in these rounds; the selftest holds one good and one bad example
  for each lint.

## Checking a lane now

- **Per ticket:** the gate (`kit/tickets.py gate`) and the lints must pass before posting; the
  [checklist](CHECKLIST.md) covers what no lint can see.
- **Per batch:** a fresh-context reader grades 5 random results right / minor / wrong against the checklist. Two or
  more wrong → stop and fix the rule before the next batch ([BATCHING.md](../BATCHING.md)).
- **A cheaper model:** run it dry (nothing posted) on 40 held-out tickets that a strong agent already triaged, and
  score it with `kit/tickets.py holdout` and `score`. Proposed bar: within 5 points of the reference, at least 85%
  verdict agreement, no false "reproduced", no privacy block.
