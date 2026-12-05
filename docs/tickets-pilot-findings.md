# Tickets pilot: what 253 Opus triages showed

Source: the pilot log (253 lines, six Opus lanes, 2026-11-19/20), its example notes, its
124 committed command files and the lanes' suggestion notes. Numbers come from `kit/tickets.py stats log.jsonl` and
from running the new lints over the pilot's own files. Ticket numbers below are public tickets only; private tickets
appear as counts.

All 253 were app `solidcraft`; 189 (75%) were private; all 253 were answered on the ticket. Total lane time 3,110 min.

## 1. Verdict mix and time

| Verdict | Tickets | Share | Mean min | Median | Max | Total min |
|---|---|---|---|---|---|---|
| reproduced | 84 | 33% | 18.5 | 16.5 | 55 | 1,553 |
| needs_info | 51 | 20% | 9.8 | 9 | 22 | 499 |
| support | 46 | 18% | 10.2 | 9 | 22 | 469 |
| duplicate_of | 43 | 17% | 7.5 | 6 | 25 | 323 |
| feature (2 logged as feature_request) | 19 | 8% | 8.2 | 8 | 14 | 156 |
| not_reproduced | 5 | 2% | 11.6 | 10 | 22 | 58 |
| fixed_since (not in the pilot's verdict list) | 5 | 2% | 10.4 | 10 | 20 | 52 |

- Reproductions are a third of the tickets and half of the time (1,553 of 3,110 min).
- A text verdict reached without any run was fast: duplicates 5.6 min, features 7.0, support 7.9, needs_info 9.3
  (67 tickets, read from the example notes). The same verdicts reached after a run (an `eval`, a stand-in, a replay)
  took 8.7 to 11.4 min (97 tickets).
- Minimal operations: of 83 reproductions with a count, 25 need 1 operation, 48 need 3 or fewer, 73 need 6 or fewer
  (median 3). Long histories cost time: 25.1 min mean when the design had 15 or more operations (17 tickets),
  17.2 min below that (60 tickets).

## 2. Text-only or a run: how to tell from the ticket

The pilot log has no `has_model` column, so the split below is read from the example notes (207 of 253 say whether a
design was attached). New log lines carry `has_model`, `failing_command`, `route` and `family`, so the next count is exact.

| Ticket shape | Tickets | What they became |
|---|---|---|
| Design attached | 114 | reproduced 57, support 22, duplicate 13, needs_info 12, feature 4, not_reproduced 4, fixed_since 2 |
| No design | 93 | needs_info 37, duplicate 18, support 17, reproduced 11 (stand-ins), feature 7, fixed_since 2, not_reproduced 1 |

Rules that follow, in the order the first pass applies them:

1. **A known family decides before anything else.** 23 tickets were the Intel `igvk64.dll` start-up crash or its
   safe-graphics-mode form (18 duplicate, 3 needs_info, 2 fixed_since: the same answer under three verdict names);
   9 were the old-NVIDIA-on-Vulkan drawing fault (all needs_info with the same Graphics API ask); 5 the 0.41.0 stack
   overflow; 3 the Convert Mesh 50,000-triangle limit; 2 the STEP parameter cap. These need no run. `kit/ticket-families.json`.
2. **`repro.failing.command` plus a real design means a run.** Half of the design tickets were reproduced, and the
   other half needed the design opened to reach support or duplicate. The first pass does not answer these.
3. **A design whose `repro.design_sha256` is the empty "Untitled" hash is no design** (11 tickets): nothing to replay.
4. **A failing command with no design is needs_info** (37 of 93), unless the report's own steps rebuild the case from
   an empty design, or its text gives every size. Stand-ins reproduced 11 no-design tickets; they stalled when the
   stand-in refused the reporter's own pick, so the budget is 5 runs.
5. **`repro.failing.command` "unknown" with `signature` null is a crash or a UI report.** Crash tickets have no
   signature, so `list_groups` misses them: search by the faulting module in the title. 45 of 253 log lines have no
   signature at all; 16 of those were duplicates and 18 needs_info.
6. **No failing command, a question in the text: support when a source answers it.** The sources that worked without a
   GPU: the error text itself, the `solidcraft-cli commands` dump (shortcut, tab, panel), the Preferences doc pages,
   the troubleshooting guide, and the screenshot (36 example notes cite what the screenshot shows).
7. **`system.locale`** set the reply language on about a quarter of the tickets (61 two-language replies: German 15,
   Italian 12, Portuguese 6, Spanish 6, Chinese 6, French 5, Polish 3, others 8).
8. **`system.version`** matters twice: a family row may hold only below a version (igvk64: below 0.45.0), and every run
   goes on the newest build, RCs included. 0.45.0 final shipped mid-pilot and forced follow-ups on at least 6 tickets.

## 3. Failure signatures and groups

By failing command (208 lines with a signature): solid.fillet 23, solid.extrude 14, solid.combine 9, solid.offset_face 8,
start-up crash 9, solid.shell 7, solid.chamfer 6, timeline.redefine 6, solid.loft 5, solid.split_body 5, UI 5.

By error class:

| Error class | Lines | Verdicts | Note |
|---|---|---|---|
| `blend failed (status 1001)` | 28 | reproduced 18, needs_info 6, support 5 | One group, many causes: `Fillet Corner Error` alone is 9. Never a duplicate on the signature alone |
| `SMLib's check refuses the result` | 27 | mostly reproduced | With "already fails it" / "as it was before this feature" (11 examples) the failing command is a bystander; imports are the usual source (solidcore#3336) |
| `invalid input:` / `invalid parameters for` | 17 | support and reproduced | The message states its reason; the work is checking it on the design and testing the remedy |
| `igvk64.dll` start-up crash | 8 by signature, 23 by text | duplicate 18 | Fixed by solidcraft#19176 in 0.45.0 |
| `no certified bound` (offset, shell) | 8 | duplicate 4, reproduced 2, needs_info 2 | solidcore#3307; splits by surface class (thread faces, blends on round edges) |
| old NVIDIA GPU on Vulkan draws wrong | 9 | needs_info 9 | No signature exists; a group key of GPU vendor + API + "draws wrong" would show the count |

The system's signature groups key on command + normalized error. Two lessons: the same kernel error under two commands
lands in two groups (offset vs shell), and one group holds unrelated causes. A duplicate needs the same minimal
operations, not the same signature.

## 4. Recurring slips, and the lint for each

33 of 253 examples (13%) record a correction, a follow-up comment or a named mistake; one lane counted 4 of its 9
replies in a day. The tickets system has no comment edit, so every slip cost a second comment.

| Slip | Seen on | Lint |
|---|---|---|
| A workaround written without running it | T-400 and 2 private tickets | TK13: a workaround needs `workaround_tested` in the log line, or the words "I couldn't test it" |
| A UI path or label from memory | T-403, T-445, T-483 and 3 private tickets | TK14: every "A › B" path must be in `kit/ticket-ui-paths.json`; otherwise "Search commands → label" |
| Report detail from `system` or `repro` on a public ticket | T-390 (an edge point), T-394 (the GPU model) | TK04 |
| "Ships in the next release" after the release had shipped | T-394, T-432 and 1 private ticket; 4 pilot replies carry the phrase | TK13 (`fix_checked`), R007; rule: re-run `getbuild ensure` before each post |
| A gendered address in Polish | T-666 and 1 private ticket | TK12 |
| A draft patched mid-way ("correction:" left in) | 1 private ticket | TK15 |
| A cause stated from inference | T-479 and 2 private tickets | Rule: list each claim and tick its run before posting (repro lane step 8) |
| "Duplicate" on the signature alone | raised in 4 suggestion notes (T-396 passed the check) | Rule: same minimal operations, or "same error as" |

Run over the 183 pilot replies that the examples hold in full, the new lints pass 96. The rest: no "Result:" line with
the exact error (50) or no "Minimal operations:" list (43) on a reproduction, an unlisted UI path (19), more than one
question (11), thanks (9), "in the next release" (4), a placeholder (4). The first two are format: the pilot let each
lane shape its reply, and the new template fixes one shape.

The same pass over the command files and the log:

- 3 of 124 command files are not UTF-8 (written in cp1252); 9 have no integer `of_ops`; 2 put a sentence in `fails_at`;
  20 use free text in `from`.
- 50 of the 88 files for private tickets carry list or object params with no "rebuild" mark. Some are generic
  rebuilds, some are the reporter's geometry; the file does not say which. TK20 now requires `"from": "rebuild"` for
  full params on a private ticket.
- 59 log lines have no `difficulty` (it started mid-pilot), 25 duplicate lines have no `duplicate_of`, 2 say
  `feature_request`, and `min_ops` was counted in timeline steps by some lanes and in features by others.

## 5. What made reproductions slow

1. **Long timelines.** One 40-step history took two greedy passes and about 21 CPU-minutes (T-390, 40 min). A second
   pass over the first pass's output still removed a step.
2. **Slow single runs.** A drawing check at about 3 min per run made the longest ticket (T-521, 55 min); a mesh
   combine was as slow.
3. **The minimal case was inside one command.** A 79-body Combine reduced to 6 of its own tools (T-418, 35 min);
   18 picked edges reduced to 2. Timeline cutting finds nothing there; the list parameter must be cut.
4. **Minimizer false "needed".** A dropped feature owned the picked face, so the replay failed differently and the
   feature looked needed (T-396).
5. **`solidcraft-cli script` refuses some designs** (solidcraft#886: nested components, reordered timelines), forcing
   feature-by-feature deletion in the file (5 examples).
6. **Rebuilding beat minimizing.** Where the failing faces came from one feature, a from-scratch case of 3 to 6
   primitives was faster than cutting 35 steps, and it is public-safe.
7. **A "passing" run that was not valid.** Every tool order passed until a probe cut showed the body stayed broken;
   without the probe a false workaround would have gone out.
8. **The newest build changed mid-run.** Error texts differ between builds, so a match on the full string reads a
   still-failing case as fixed; match the innermost error segment.
9. **Designs that could not be fetched.** 6 tickets had designs over the inline download cap (1.5 MB to 176 MB).
10. **Bystander failures.** The reported command was innocent in 11 "already fails" cases; finding the breaking
    feature needs a probe after each history step.
