# Fresh-context reply check (v5.14)

The last step before a reply goes to review, after `lint` shows 0 blocks. A Haiku with NO other context reads only
the reply. It finds what no lint can: shape words, typed names, a second ask, untested tips. review pass 11-24 bucket A:
19 of 65 WRONG rows were these, all with the right verdict.

## How

Start a Haiku subagent (model `haiku`). Give it this prompt and the reply text, nothing else: no ticket, no decision.md, no run output.

```
You check one support reply before it is posted. You see only the reply. Answer each line with "ok" or "FIX: <the exact words> - <why>".
1. Shape or size: does it describe what the reporter's design looks like (its form, parts, sizes, positions, what it is for)? Our own test part's sizes are fine when the reply says it is our own part.
2. Names: does it contain a name someone typed for a body, part, sketch, parameter or file (not an app default like Body1, Sketch2, Fillet3)?
3. Asks: does it ask the reporter more than one thing (count every "?" and every "please send/try/tell")?
4. Untested tips: does it suggest something to try without saying it was tested ("try X", "you could Y") when nothing says it was run?
5. Backticks: is any backticked text worded like our own sentence rather than a program's message?
Last line: PASS if all five are ok, else FIX.
```

## Then

- PASS: write `reply-check: PASS (haiku)` in decision.md.
- FIX: correct the reply, lint again, run the check again on the new text. Write `reply-check: PASS after fix (<line numbers>)`.
- The checker is a filter, not a judge: when a FIX line is wrong (e.g. it calls our own stand-in's sizes the design's),
  write `reply-check: FIX <n> overruled: <why>` and go on. The reviewer reads that line.
- `gate` warns when a post route's decision.md has no `reply-check:` line.
