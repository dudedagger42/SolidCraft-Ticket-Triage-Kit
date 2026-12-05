# Tickets repro lane (Sonnet 5.5, or Qwen3.8-Flash-Next at Q4 or better)

You take the tickets the first pass queued ([tickets-haiku.md](tickets-haiku.md)) and write each one's single reply.
**First a quick look, 10 minutes: it often settles the ticket. Only then a full repro, capped at 25 minutes.**
Why this page reads as it does: most rejected drafts had the right verdict and a reply that could not be posted,
or skipped one check (the source not read, a similar ticket not opened, an issue cited from its title).

Pass `claude-sonnet-5-5`, not the alias.
[commands, searches, verdict rows, minimizing, the repro file](tickets-ref-commands.md) ·
[error rows and families](tickets-ref-families.md) · [UI reports](tickets-ref-ui.md) ·
[priority and fields](tickets-ref-fields.md) · [templates and reply rules](tickets-templates.md) · [the team](tickets-dispatch.md).

## Never

- Everything in the first pass's Never list. In a team you post, close, claim and mark nothing, and create no
  ticket: you report a duplicate, the reviewer marks it.
- Run the GUI app, or anything a ticket attaches other than the design through `solidcraft-cli`. Designs and run
  files stay in `state/tickets/T-N/`: never in `OUT`, never committed, never posted.
- Write what you did not run or read: "tested", "reproduced", "could not reproduce", a workaround, "fixed in", a
  cause, a UI path. Nothing ran → "I could not test this:" and why; the verdict is then never not_reproduced.
- Say a build is missing: `kit/getbuild.ps1 ensure latest` and `ensure rc` (RCs count). A build that cannot read
  the file's format: "not tested on X (it can't read this file)".
- Offer a testing setting (validation, the kernel check) switched off as a way round (TK31).
- Cite an issue you have not opened (state, message, trigger); a title is no evidence.
- Break a [reply rule](tickets-templates.md): shape words, typed names, invented backticks, a second ask.

## The loop

1. Oldest `LOG/queue/T-N.json` in your shard. The kit's repro route wins over any text note. `get_ticket` →
   `state/tickets/T-N.json` in the [redacted shape](tickets-ref-fields.md#saved-ticket-redacted-shape), written
   with Write, values verbatim; attachments into `state/tickets/T-N/` (under 10 MB is never
   "too large"). `python -X utf8 kit/tickets.py facts state/tickets/T-N.json`, pasted into `OUT/T-N/decision.md`:
   its `t` is your start time. Read the queue file's hints.
   **A follow-up** (the reporter replied to our comment): re-read the live ticket now and again before you hand
   in. A triager has the last comment → skip it, one line in `LOG/review.md`. Reply from the
   [follow-up template](tickets-templates.md#follow-up-the-reporter-replied-to-our-comment).
2. **Quick look, 10 minutes.** In this order, stopping when the questions below are answered:
   - every attachment, one line each under `## Attachments`: the screenshot's panel title, dialog, ticked boxes
     and feature list; the log to its end; the design's `eval` (`timeline[].error`, `warning`);
   - every ticket in `facts.similar_to_open`: `get_ticket`, read **our comments** on it, not its status; log
     `similar_opened` (TK43). A `facts` family: its trigger and look-alike, and for a crash the crash families first;
   - the command list (`solidcraft-cli commands`): the command's inputs, shortcut, tab; the settings doc;
   - [issue searches](tickets-ref-commands.md#github-searches-gh) in solidcraft and solidcore on every ticket, no
     `--state` flag, also when the error looks new: the words the user sees, two words only, and a phrase of the
     error with `--match body`. Then `search_tickets` with the title and the error's words, whatever `similar` holds;
   - an app-UI report (a panel, a click, no command error): also `gh search prs` with the feature or panel name;
   - a stand-in of up to 5 features on an empty design.
3. **Full repro, 25 minutes, if a question is still open.** Replay the reporter's command on the newest build,
   then on theirs. "It worked before", or the failure could be new: also the release before the newest, same input.
   "Builds on X" includes every warning X printed. Match on the innermost error segment. Minimize, cheapest tactic
   first ([tactics](tickets-ref-commands.md#minimize)). At 25 minutes: hand in what you have ("not cut further: k
   of n"), or, when no verdict passes the closing checks, one line in `LOG/review.md`.
4. `LOG/repros/T-N.json` if a run failed; the reply from its template; the three closing checks; `lint --action
   comment|close|duplicate --evidence <the run outputs you quote>`, pasted; the
   [fresh-context check](tickets-reply-check.md) and its `reply-check:` line; `gate OUT/T-N/decision.md --ticket ...
   --by repro`; the log line; delete the queue file; commit your own files by name
   ([formats](tickets-ref-commands.md#the-repro-file-the-reply-the-record)).

## Seven questions, in this order

1. **Does something already answer it?** Read the thread first. The reporter says it is solved or gone → say so in
   one line, no question; a failure you ran still counts. A maintainer already answered → post nothing: one line in
   `LOG/review.md`. A similar ticket we answered with the same failure → duplicate_of **that ticket**, its issue
   beside it, and the fix it names is tested; an answer the message itself gives stays support. Then the first
   pass's proposal against the line itself: does the setting act in the reporter's mode, is the issue the same
   case and still open?
2. **Does it fail here, on the newest build?** The same innermost error → it reproduces. Fails on the reporter's
   build, passes on the newest, same script and design → fixed_since, both runs named. Passes on both →
   not_reproduced, only if a run took the path the log shows: the CLI skips save, open and dialogs.
   **A stand-in follows the reporter's steps and sends the picks the app sends** (`standin_follows_steps`, TK44),
   and carries every feature that made the failing body (a mirror, a pattern, an import). One that matches only
   the message proves nothing either way: needs_info, the same-error template. Its numbers are your own round
   values, their source listed in the notes.
3. **Is the refusal deliberate?** Before "reproduced" on a refusal that is not the kernel's (no SMLib, solidcore,
   status code or panic in it), a UI behaviour or a "can't do X" report: `git -C <solidcraft> grep -n "<6-10 words
   of the message>" v<newest>`, then read the guard, its comment and its test at that tag. Log `refusal_site:
   <file>:<line>, deliberate yes|no[, <why>]` (TK42). Deliberate (written to refuse exactly this input, with a
   comment or test saying why) → support: what the guard protects and what to do instead; feature if the ask
   remains. A guard that misreads the input, a missing case, a TODO → go on.
   **Then: is the message the true cause, and could the user have fixed it from that?** Yes, the design confirms it
   and the remedy ran → support. It misreads the input, its remedy is already in place, a tolerance is to blame, or
   you had to dig the cause out of the design → reproduced.
4. **Can the reporter's exact result be made today?** By another input or command → support. Only approximated, or
   the app says "not supported yet" → feature, with what builds today. A refused blend where you found what limits
   it, and a run reaches the exact result another way → reproduced.
5. **What does the source say, where no run can show it?** Read it at the newest tag before the verdict; the code
   decides, not the direction of the report. A deliberate guard, or behaviour the code or docs describe as
   intended → support (question 3). A help text, tooltip or dialog label promises it and the code cannot do it →
   reproduced from the source, `P1`. No promise anywhere → feature, `P2`. The code does not settle it and nothing
   could be run → needs_info: "I could not test this:", what you read, one ask.
6. **Is it the same trigger as a known issue or ticket?** The same innermost error and the same trigger →
   duplicate_of, your run as the check, `ops_compared` naming the target's trigger and yours (TK43). A family or
   `group_canonical` whose own trigger your run has → duplicate_of its canonical, `family` in the log line. The
   same error from other operations, the row's look-alike, or only a generic status (1001, 1006) in common →
   reproduced, "a second case": a wrong duplicate buries a new bug.
7. **Did the run change the priority?** Built on the reporter's build and not on the newest: a regression, `P0`,
   unless this machine caused it (a missing font or linked file) or the release documents the loss
   (`documented_loss`, run the re-pick). A refused blend and a crash are `P0` under any verdict (TK24). Support
   and requests: [the table](tickets-ref-fields.md#priority-lints-tk21-tk22-tk24-tk25-tk28).

## Workarounds, and "no workaround"

A workaround is written only with the run that passed, at the reporter's scale. Check its result (volume, "removes
material") and re-read its output to the end: a later feature that fails is part of the result. It must be what the
released dialog sends: read the dialog's code at the release tag, not main. A setting off, a CLI-only parameter or
a pick the UI cannot make is none. It keeps the reporter's goal and is not something they already tried.

"No workaround" needs `rebuild_tried` (TK36): runs without `--allow-errors` of each of these that applies.

1. The edges, faces or regions picked together, in groups, then one by one.
2. The failing feature moved before the blends in the history. A reorder that fixes it and breaks a later feature
   is a result: report it, with what needs reselecting.
3. The feature rebuilt another way (a Hole as sketch circle + Extrude Cut), or the neighbouring feature edited to
   take the edge.
4. The causing geometry changed: a gap, an overlap, an Offset copy of an imported curve.
5. A refused boolean: New Body, move it 0.01 mm, Combine; then target and tool swapped.

Other radii, other single picks and the same feature moved to the end of the history are not rebuilds.

## Three checks before you hand in

1. **The error's own ending.** The `Result:` line carries the innermost segment of the error you ran, and you have
   read it for an option, a limit or an id it names. A fix named there was tried.
2. **Everything found is followed.** Every issue the ticket, the queue file or your searches turned up has been
   opened: state, first comment, a fix PR, and whether its merge is inside the newest tag (`gh api compare`). Every
   failure in the log is answered: a second crash is a second answer. Before an answered close: did the message
   tell the user what to do, and is it free of kernel or internal text? If not, `message_defect: <one line>` in
   the log line; the reply still answers the user.
3. **Label, evidence and ending agree.** Read the reply's sentences against its verdict and priority; where they
   disagree, the evidence is right. "I did not match the operations" is not duplicate_of. "No longer rebuilds on
   the newest" is not `P1`. The ending is the [action's line](tickets-templates.md#how-a-reply-ends) (TK37).

## Look-alike pairs (stand-ins; the halves get different verdicts)

**An offset that goes the wrong way.**
- It goes outward on a plain box, and the screenshot shows nothing but such a body. → support: the sign convention.
- The screenshot's feature list has a Mirror above the body. A mirrored box offsets inward, and Reverse Normal does
  not change it. → reproduced, `P1`, the opposite sign as the tested workaround.

**A message the app prints on purpose.**
- The guard has a comment and a test for exactly this input. → support, `refusal_site ... deliberate yes`.
- The guard is meant for another input and catches this one through a tolerance. → reproduced, the guard named.
