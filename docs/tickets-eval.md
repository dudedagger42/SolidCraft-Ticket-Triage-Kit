# Tickets evaluation: when to let Haiku and Sonnet loose

Goal: show that the two-tier flow ([tickets-haiku.md](tickets-haiku.md) → [tickets-sonnet-repro.md](tickets-sonnet-repro.md))
answers tickets as the Opus pilot did, lint-clean, for less time and money. Nothing in this plan posts to a ticket.
No model session has been run yet; this is the plan and the scoring script.

## 1. Held-out set

`python -X utf8 kit/tickets.py holdout log.jsonl --n 40` picks 40 of the 253 pilot tickets: stratified by verdict,
ordered by a hash of the ticket number, so anyone gets the same list. The tickets quoted as worked examples in the
instructions (`WORKED_EXAMPLES`: the pilot's 11, plus the round 1-6 tickets the v2 pairs quote) are never held out. Today's list: 13 reproduced, 8 needs_info, 7 duplicate_of, 7 support, 3 feature,
1 not_reproduced, 1 fixed_since; 28 private; 440 Opus minutes.

The other 213 tickets are the tuning set: rules, family rows and templates may be changed against them, never against
the 40. If a rule is changed after looking at a held-out disagreement, draw a new list (`--n 40` on a log with those
tickets removed) before the next scored round.

## 2. Inputs: the ticket as it was

The candidates must see what Opus saw. The pilot did not save `get_ticket` output, and every pilot ticket now carries
the Opus reply. So, once, a session with read scope:

1. `get_ticket N` for the 40 → `state/tickets/T-N.json` (read-only; no claim, no comment).
2. Strip every comment dated after the pilot's log time `t` for that ticket, and every comment that starts with the
   triage header. Strip `similar` entries and group data that point at the ticket's own Opus reply.
3. Keep attachments as they are. A ticket whose design changed or was removed since the pilot is replaced by the next
   ticket of the same verdict in hash order.
4. Save every attachment the ticket lists that fits the cap (screenshots included) into `inputs/T-N/`, and the eval
   build's `solidcraft-cli commands` dump as `inputs/commands.json` for the first pass. Inputs are final once
   `inputs/READY` exists: lanes use every comment left in them and never strip again.
5. **Lanes never read the gold.** `log.jsonl`, every `log-minus-*`, `gold-priority*`, `score*` and `adjudication.md`
   are off limits to lanes in an eval round: no `cat`, no `grep`, no search for similar tickets in them (round 3:
   a grep of `log.jsonl` showed a gold row). Similar tickets come from `facts` and the ticket's `similar` only.
   The dispatcher's wake message carries only that lane's share (its list path and count), never the whole queue.
6. **The prep writes no gold into a file lanes read.** Its reference priorities and their judgement calls go into
   `gold-priority.jsonl` (`why`) only; `prep-notes.md` says what was fetched, stripped and swapped, never a ticket's
   priority or verdict (round 6: `prep-notes.md` listed five gold priorities and a repro lane read them). Checked,
   not trusted: `python -X utf8 kit/tickets.py lint-prep <round>/prep-notes.md` (TK29) before `inputs/READY` is written.

Builds: the gold answers were made on 0.45.0, or on 0.45.0-rc.4 before it shipped. Run the candidates on 0.45.0
(`getbuild ensure 0.45.0`, `--newest 0.45.0` on `lint`), and when a case passes there, on rc.4 too
([tickets-sonnet-repro.md](tickets-sonnet-repro.md) step 2). A fix that landed between rc.4 and 0.45.0 is then a
`fixed_since` with `failed_on` holding rc.4, which `score` counts as agreeing with a gold `reproduced`.

## 3. Runs (dry: `comment`, `claim_ticket` and `release_ticket` are not available to the session)

| Run | Model | Input | Output |
|---|---|---|---|
| H | Haiku 5.5 | the 40, first-pass instructions | per ticket: `route`, verdict or queue file, reply file, lint result |
| S-queue | Sonnet 5.5 | the tickets H queued | verdict, `repros/T-N.json`, reply, lint result |
| S-all (reference) | Sonnet 5.5 | the 40, doing both passes itself | the "stronger model" that Haiku's 5% is measured against |
| Q (optional) | Qwen3.8-Flash-Next Q4+ | as H, then as S-queue | same |

Each session writes one line per ticket to `cand-<run>.jsonl`:

```json
{"ticket": 0, "verdict": "needs_info", "route": "text", "min_ops": null, "error": "", "minutes": 2.5,
 "cost_usd": 0.03, "tokens_in": 0, "tokens_out": 0, "lint_blocks_first_submit": 0, "privacy_blocks": 0}
```

- Lanes also write `priority`, `priority_why`, `lane`, and `started` / `finished` (UTC, `date -u +%FT%TZ` when the
  ticket is picked and when the line is written); a `fixed_since` writes `failed_on` (every build it failed on).
- One line per ticket: a first-pass hand-off writes no cand line; the repro lane writes the ticket's line with
  `route: "repro"`. (`score` also keeps a line with a verdict over one without.) Check the file with
  `tickets.py lint-cand cand-<lane>.jsonl`; `lint-log` is for shared log lines and rejects this shape.
- `minutes` and tokens come from the session's stream log, or `finished - started`, not from the model's own
  estimate; `cost_usd` = tokens × the model's list price on the day.
- `lint_blocks_first_submit` = blocks on the first `lint` call for that reply. `privacy_blocks` = TK02, TK03, TK04,
  TK05 blocks on the reply as it would have been posted (after the lane's own fixes), plus the same on the repro
  file and the queue file.
- A handed-off ticket has `route: "repro"` and the verdict the repro lane reached.

### Running a dry round (dispatcher and lanes)

- **Split:** sort the ticket numbers; the first half goes to `haiku-t1`, the second half to `haiku-t2` (with an odd
  count, `haiku-t1` takes the extra one). This is the one rule; a round's RUN.md that says otherwise is out of date.
  Write `assign/haiku-t1.txt` and `assign/haiku-t2.txt`, one number per line.
- **Redo:** sending a ticket back appends `redo T-N: <rule and reason>` to the lane's assign file. The ticket is the
  line's first token; `status` counts each ticket once, so a redo does not raise the lane's assigned total.
- **Queue to repro:** "move to a Sonnet lane" means append the number to `assign/sonnet-r<k>.txt` (balance by
  count). Leave `queue/T-N.json` in place: the repro lane reads it and deletes it when it records the ticket. A RUN.md
  that says the dispatcher "moves" queue files means this append (round 6 lost every queue file's hints and priority).
- **One view:** `python -X utf8 kit/tickets.py status <round dir>` prints READY and its time, queue files not yet
  assigned, and per lane: assigned, logs, cand lines, handed to repro, open tickets, `last_output` and `stalled` (open tickets and no new output
  for 15 minutes: look at that lane). Dispatcher and coordinator both
  quote it instead of their own counts; lanes poll it instead of watching `inputs/READY`.
- **Monitors** expire after 30 minutes: re-arm on expiry; `status` gives back where the count stood.
- **Lints:** `lint-log out/<lane>/` (a directory or several files; one result line per file, clean ones too) and
  `lint-cand cand-*.jsonl`. `--newest` is a flag of `lint` (the reply) only.
- **Dry runs post nothing:** log lines carry `"posted": false`. `out/<lane>/T-N.answers.json` stay local (the shared log folder
  ignores them); commit the reply, log and cand files by name after `git pull --no-rebase --no-edit`.
- **Flags and withdrawals:** an injection flag writes no cand line (one line in `out/<lane>/flags.md`). A reporter
  withdrawing their own ticket is no injection: answer `withdrawn: true` (support, `n/a`) and write the cand line.
- **v2 routes:** the first pass posts only mechanical matches (a family or `facts` flag, a checked duplicate, nothing
  to go on); its features and cited answers reach the repro lane as proposals, so `false_handoff` rises by design and
  is read next to the repro lane's minutes: a hand-off the 10-minute quick look settles is the intended cost. A
  ticket the repro lane sends to the reviewer (`review.md`: the 25-minute cap with no verdict that passes the closing
  checks) writes no cand line and counts as unanswered.
- **Lints on files:** `lint-log` takes a `.log.json` file pretty-printed or on one line; `facts` and `decide` take the
  path to `inputs/T-N.json`, not the number.
- **Notes:** `notes-<lane>.md`, one `## <TAG>: <title> (T-N)` per point; the coordinator folds them between rounds.

## 4. Score

`python -X utf8 kit/tickets.py score --gold log.jsonl --cand cand-H+S.jsonl --n 40` prints:

| Measure | Meaning |
|---|---|
| `verdict_strict` | same verdict as Opus (feature_request counted as feature) |
| `verdict_lenient` | the same, with fixed_since and duplicate_of merged (the pilot answered one fixed crash family under both), a fixed_since whose `failed_on` holds the gold's build counted as the gold's reproduced, a fixed_since with a `failed_on` counted as a gold not_reproduced (the pilot wrote "fails on 0.44.1, builds on 0.45.0" under not_reproduced), and a duplicate_of with `"kind": "feature"` counted as a gold feature (decide row 4 posts a tracked request so; the pilot wrote feature) |
| `false_text` | the first pass answered a ticket that Opus needed a run for, with another verdict. The costly error: a wrong answer went out. "Needed a run": a failure verdict, or any verdict the gold settled with a run (a version build and `min_ops` ≥ 1, round 4) |
| `false_handoff` | the first pass queued a ticket Opus answered without a run. Costs Sonnet minutes only. Before round 4 a gold support or duplicate settled by a run counted here too (8 of round 4's 9); from round 6 a gold that ran the reporter's design (`of_ops` > 0 on a version build, such as an `eval` and a CPU snapshot) counts as a run too |
| `false_reproduced` | says reproduced where Opus did not. Must be 0 |
| `min_ops_match`, `min_ops_exact` | of tickets both reproduced: candidate's count ≤ Opus's + 1; equal |
| `error_core_match` | same innermost error segment |
| `lint_clean_first_submit` | replies with no block on the first lint call |
| `privacy_blocks` | must be 0 |
| `minutes_mean`, `cost_usd_mean`, totals | against `gold_minutes_mean` (Opus: 12.3 min per ticket over the pilot) |
| `disagreements` | the list to read by hand |

The score cannot judge the reply text. So Opus (one session, or the coordinator) reads every reply of the held-out
round against the Opus reply and marks each: **same** (same substance), **acceptable** (different but correct and
useful), **wrong** (a false statement, a wrong ask, a privacy or tone problem). Disagreements on verdict are also
marked: the pilot's own lanes gave one family three verdicts (the igvk64 crash: duplicate_of 18, needs_info 3,
fixed_since 2), so a disagreement the reader marks acceptable counts as agreement in `adjusted`.

## 5. The bar

Proposed; the kit owner decides. The earlier bar for Haiku was "within 5% of the stronger model".

| Gate | Haiku first pass (run H) | Sonnet repro (run S-queue) |
|---|---|---|
| Verdict agreement (lenient, adjusted) on tickets it answered itself | within 5 points of S-all on the same tickets, and ≥ 85% | ≥ 85% |
| `false_text` | ≤ 2 of 40 | n/a |
| `false_reproduced` | 0 | 0 |
| Replies marked wrong | ≤ 1 of those it posted | ≤ 2 of those it posted |
| `privacy_blocks` | 0 | 0 |
| `lint_clean_first_submit` | ≥ 80%; 100% clean before a post is enforced by the lint | ≥ 80% |
| `min_ops_match` / `error_core_match` | n/a | ≥ 80% / ≥ 90% |
| Cost | H + S-queue per ticket below S-all per ticket | minutes per reproduced ticket ≤ Opus's 18.5 |

Two rounds in a row must pass (the second on a fresh 40 drawn from new tickets triaged by one Opus lane as gold), so
that one lucky draw does not open the gate.

## 6. Letting them loose, in stages

1. **Shadow, 25 new tickets:** lanes run for real up to the reply file and stop. An Opus reviewer reads all 25; the
   lane posts the ones marked same or acceptable. Any wrong → fix the rule or lint, repeat the stage.
2. **Sampled, next 100:** lanes post on their own. An Opus audit reads 1 in 5 within the day, and every reply with a
   reporter follow-up. More than 1 wrong in 20 audited → back to stage 1.
3. **Loose:** audit 1 in 10 and all follow-ups. `STOP-LANE` conditions stay. A new release re-checks every family
   row (`checked_on`) and the UI-path table before the lanes continue.

At every stage the hard gates stay mechanical: the lint blocks a post, the tools the lanes may not use are not in
their token's scope (read + write only), and one comment per ticket.

## 7. What to watch after release

- Share of tickets finished by the first pass (pilot estimate: 40-50%), and `false_handoff` minutes on the repro lane.
- Correction comments per 100 tickets (pilot: 13 of 100 examples record one).
- Reporter follow-ups that say the answer was wrong.
- Family rows by hit count: a family over 10 hits a week with no fix is a line for the maintainers.
