# Batching

The live setup that settled the pilot: **one Opus agent (high effort) works tickets in batches.** Beside it, the
duplicate sweep (one Sonnet session every 6 hours, [docs/tickets-dup-sweep.md](docs/tickets-dup-sweep.md)) groups
the whole open queue; batches read its groups.

## When to start a batch

- Wait until **at least 10-15 tickets** are waiting (status `new`, unclaimed, no comment from us). A batch keeps
  the prompt cache warm: the kit pages are read once and reused for every ticket, so many small runs cost more than
  one larger one.
- Below 10, wait. If tickets have waited more than a day, run the batch anyway.
- Keep the session's context around 200k tokens. When it fills, compact or start a fresh session, and re-read
  [AGENTS.md](AGENTS.md) and [RULES.md](RULES.md) first.

## Order inside a batch

1. Release or finish anything still claimed by you from an earlier, interrupted run (check the log for tickets with
   no final write).
2. App `solidcraft` first, then the others (`list_apps`). Oldest first, unless your user asks otherwise.
3. Second queue when `new` is empty: tickets already `triaged` by someone else with no GitHub link and no comment
   from us. They still need the repro, the reply and the promote.
4. **Group before you work.** Sort the batch by the duplicate sweep's groups (`python -X utf8 kit/dupsweep.py hints
   state/tickets/T-N.json`; [docs/tickets-dup-sweep.md](docs/tickets-dup-sweep.md)) and by failing command. Work the
   canonical or the clearest ticket of a group first; the rest are often duplicates or second cases of it. The
   sweep marks the mechanical duplicates itself; the batch runs no duplicate search of its own.
5. One ticket at a time, start to finish: claim, quick look, repro, fields, duplicate/promote/close, reply, release,
   log line. Never leave a ticket half-written at the end of a batch.

## Parallel workers

- Split so two workers never touch one ticket: by ticket number (worker n takes `N % k == n-1`), and claim before
  work anyway.
- One build per machine at a time is enough; reproductions are CPU-bound. Never two runs on one GPU.
- One log file per worker (`log/<lane>.jsonl`), so writes never conflict.

## The batch report

At the end of every batch, one table for your user, one row per ticket:

| Ticket | Outcome | Promoted issue | Duplicate of |
|---|---|---|---|
| T-9001 | reproduced on 0.54.0 from scratch: fillet r2 on a box edge, status 1001; kernel | tangency-labs/solidcore#… | - |
| T-9002 | support: deliberate refusal explained; closed done | - | - |

Then the counts (reproduced, promoted, duplicate, closed, waiting on the reporter, left for an owner), anything
blocked (a promote waiting on a stand-in, a design over the download cap), injection flags, and kit ideas.

## Quality checks

- After each batch, a fresh-context reader grades 5 random results right / minor / wrong. Two or more wrong of five
  → stop and tell your user before the next batch.
- Re-run every committed `repros/T-N.json` on each new release: the ones that now pass are fixed-and-released
  closes.
