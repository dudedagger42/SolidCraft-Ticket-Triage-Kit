# Ticket reply templates

One shape per verdict. `decide` names the template; fill the `<slots>`, delete what does not apply, then lint.

## Every reply

- Starts with `**Triage by <account>:**`: the account that posts (`TICKETS_ACCOUNT`), never the lane. Once, at
  the top (TK01). Plain sentences: no headings, greeting, thanks, apology or name.
- **Answers what the reporter experienced first.** When their "crash" is a refusal (a message, the app stays
  open), the first sentence says so.
- **One ask at most** (TK10 counts every "?" and every "please send / try / tell"): the one whose answer decides
  the next step. Never for what the report, a comment or a picture answers, and never for a file that is already
  attached. A missing file is asked for on this ticket, never "in a new report" (TK41). A needs_info reply
  carries no tips.
- **Only what was run or read.** A tip nobody ran is cut, or, outside needs_info and when nothing could be run,
  marked "untested". Never offer what the reporter says they tried. Never promise work ("I will log it").
- **Nothing of the reporter's design:** no shape, size, purpose or position, and no name they typed for a body,
  part, sketch, parameter or file (TK03, TK35). App defaults (Body3, Fillet1) and our own stand-in's sizes are fine.
- **Backticks hold the program's exact text** from your run or the ticket, never your own sentence, never nested
  (TK38).
- **Other tickets:** name only the ticket this one duplicates, or a "[Tracking]" ticket (TK33). Another ticket's
  design is "the design on T-x", never "your design".
- **Issues:** `tangency-labs/solidcraft#N` or solidcore, never a bare `#N` (TK34), and only after you opened it.
- **UI:** a path only if it is in `kit/ticket-ui-paths.json`, otherwise "Search commands → <label>"; never a
  command id (TK39). "Newest" is the tag `gh release list` shows, RCs included (TK40).
- **Language** (`facts.language`: the reporter's own non-English words, else the UI locale; TK11). Not English →
  that language first, a line with only `---`, then the same in English, no second header. In the first half the
  UI labels are the ones in SolidCraft's `assets/locales/<lang>.json`, and the template's own words are
  translated too (Minimal operations, Result, What decides it, Workaround). Quoted program text stays verbatim.
  Neutral address (TK12).

## How a reply ends

The lint takes `--action` and checks the last line (TK37). The reopen line goes on a close or a duplicate mark and
nowhere else.

| Action | When | Last line |
|---|---|---|
| close | support with a complete answer: a tested fix, or a deliberate refusal explained; the reporter withdrew or confirmed | "I've marked this as answered; a reply here reopens it." |
| close | fixed in a released build, both runs named | "I've marked this as fixed in <version>; a reply here reopens it." |
| duplicate | duplicate_of a ticket | "I'm marking this as a duplicate; a reply here reopens it." |
| close | duplicate_of a GitHub issue with no ticket for it, same trigger shown by your run: comment + close done, the issue cited | "I'm marking this as a duplicate of tangency-labs/solidcraft#N; a reply here reopens it." |
| comment | reproduced (a new issue to file, or a second case), needs_info, feature with no matching issue, not_reproduced, a fix only a nightly has | no reopen line, no "closing as" |

In a team the lane writes the line and the reviewer takes the action.

## Follow-up (the reporter replied to our comment)

Before you draft and again before you hand in, re-read the live ticket: a triager has the last comment → skip it.
Read our earlier comments: never ask again what they asked, never repeat what they said.

```
**Triage by <account>:**

<The newest reporter comment answered first, in one or two sentences: the answer to their question, or what their news settles.>

<The new evidence only: what you ran or read since. "Tested on <newest> with the design you added: <result>." Nothing new ran: leave this out.>

<The ending: the close line, or the one ask, or where it is tracked.>
```

- **Close** when the comment ends it: the reporter confirms the fix or the workaround, takes the report back, or
  asked something the answer now settles; or the fix is in a released build.
- **Leave open** when the bug stands (say where it is tracked), when you ask one thing, or when they say the
  workaround does not work: run it their way before you answer.
- A new failure in the comment gets its own answer here; the verdict and priority are judged again from it.
- The first pass writes this only without a run claim; anything to run goes to repro.

## First pass (Haiku): text only, nothing was run

The first pass posts `support` only from a family row, a `facts` flag or a withdrawal, and `feature` only as the
duplicate_of a checked issue. The repro lane writes every other support and feature reply.

### needs-info-design (a command failed inside the model, and there is no usable design)

Only when `decide` names it. Never for a refusal that names its own cause, a report with no error, or a complete report.

```
**Triage by <account>:**

<Command label> fails with `<exact error>`. This kind of failure depends on the model's geometry, and the report has no design attached<, only an empty one>.

Can you upload the design (the .sc file) here on this ticket, saved right before the <Command label>?
```

No failing command (a UI report): "saved while it shows the problem". A file that would not open, import or
convert (`facts.error_file`): say what the message means, then ask for that file and how it was made or saved.

### needs-info-same-error (same signature group, or a stand-in that matches only the message)

```
**Triage by <account>:**

This is the same error as <the group's canonical T-x | issue link, state>: `<exact error>`. That error has more than one cause, and telling them apart needs the operations that lead to it.

<the design ask from needs-info-design, one question>
```

Never "duplicate" here: the same error is not the same failure until the operations match.

### duplicate-group (no design; the same report sent again, or a signature maintainers track as one)

```
**Triage by <account>:**

This is the same <error | report> as <T-x><, tracked in <issue link> (<state>)>: `<exact error>`. <"The maintainers track every report of this error there." | "It has the same title, body and counts as that ticket.">

Follow <T-x> for the fix. If yours fails in a different way, upload the design (the .sc file) on this ticket. I'm marking this as a duplicate; a reply here reopens it.
```

Never "fixed" or "workaround" here. The canonical is the one `decide` names.

### needs-info-display (only when the log shows a graphics fault: a fallback, a lost device, a software renderer)

```
**Triage by <account>:**

The log shows <the graphics fault, its line quoted>, so <flicker / the shaded drawing> depends on the graphics driver here. <One sentence of what is known, from the guide or a family row.>

In Preferences › Graphics › Graphics API, choose <Direct3D 12 on Windows | OpenGL on Linux> and click Restart now. Does <the model draw correctly / the flicker stop> with it?
```

Name the GPU as a class ("an older NVIDIA card") on a public ticket, unless the reporter wrote the model (TK04).
A renderer the reporter already tried is not offered again.

### needs-info-crash (a crash in mid-session with no design, no steps, no description, no known group)

```
**Triage by <account>:**

The crash report carries no steps and no design<: `<module+phase from the title>`>.

<The running command is known: Could you attach the design and say what was selected? | else: What were the last two or three actions before it closed?>
```

"No other ticket shows this crash" only after a logged `search_tickets` (TK23).

### needs-info-unclear (nothing to run, no verified source)

```
**Triage by <account>:**

<One sentence: what the report does show (the screenshot's state, the log's last command).>

<ONE named ask: the design, the exact error text, the step that goes wrong, or (nothing failed) what is wrong in the result.>
```

Read the screenshot first: a short body is usually answered by it (panel title, active tab, ticked option).

### duplicate-crash, and every `family:<id>` row

The row's `reply` from `kit/ticket-families.json`, as it is: every issue and PR it names, its duplicate and
reopen lines, no "probably" added. Translate it for the first half. Shape:

```
**Triage by <account>:**

This is <most likely> the same <crash / failure> as <T-x> (<issue link>). <One or two sentences: what happens and why.>

<Fix status: "Fixed by <PR link>, which is in <version>." only from the family row.> Not reproduced here: this needs <hardware>.

<One confirming question.>
```

### support (a how-to, or an error that states its own reason)

```
**Triage by <account>:**

<The answer first: what the message / option means, in one or two sentences, with its source in plain words ("the message gives the limit", "your screenshot shows <option> unticked", "in <version>, <command> has no shortcut").>

<What to do: one or two concrete steps, UI paths from the table.>

<The close line when the answer is complete.>
```

### feature (also the duplicate_of a tracked request)

```
**Triage by <account>:**

Feature request. In <newest version> <what does not exist, and the source in plain words>. <"I found no GitHub issue for it." | "Tracked in <issue link> (<open/closed>).">

<What works today, if a source shows it: one to three lines.>
```

## Repro lane (Sonnet): something was run

### reproduced

```
**Triage by <account>:**

Tested on <newest>< and <reporter's version>>, headless, <with your attached design | from scratch>: reproduced<, same on both>.

Minimal operations:
1. <operation, with the parameters that matter>
2. <...>
3. <the failing operation> → fails.

Result: `<exact error, verbatim from the run>`. <What is not needed: "Fillet2 and the holes are not needed.">

What decides it:
- <one change> → works.
- <another change> → fails the same way.

<"Same failure as <T-x>, tracked in <issue link> (<state>): the same operations." | "Same error as <issue link>, a second case: here it also needs <what differs>." | "No existing ticket or issue covers this.">
<Workaround, only if a run passed with it: "Workaround until it is fixed: <steps>." | "No workaround yet.">
```

- "No existing ..." only after a clean issue search in the log line's `issue_search` (TK23). A likely match:
  "Likely the same as <issue link> (<state>): <why>" and the verdict duplicate_of.
- Private design: feature names, operation types and the error only; no sizes, points or coordinates from it. A
  from-scratch rebuild gives its own numbers.
- The `Result:` error is the app's output, quoted verbatim, local paths cut to `<path>.ext`. No error text (a
  wrong result): the measured outcome (`reached: 0`, volume before and after).
- "What decides it" gives the developer the cause and the reporter the workaround: include it whenever one contrast exists.
- A reorder that fixes the feature and breaks a later one: say both, and what needs reselecting.

### fixed_since

```
**Triage by <account>:**

Tested on <newest> and <reporter's version> with <your design | the same steps>: <old version> <fails / does the wrong thing>, <newest> <does the right thing>. So this is fixed in <newest><: <PR link>, when one is pinned>.

<A released build: the fixed close line. Only a nightly has it: say which, no close line.>
```

### not_reproduced (only when something was run)

```
**Triage by <account>:**

Tested on <newest>, headless, <with your attached design | with these steps>: <what was run> → <what happened: no error, volume, faces>. <The reporter's version too, when installed.>

<ONE ask that would close the gap: the exact step, the option used, a design saved at the failing state.>
```

Nothing could be run (GUI-only, hardware-only) and the code does not settle it: this is needs_info. Start with "I
could not test this: it needs <the desktop app | that GPU>, and the test runs are headless.", then what you read,
marked as read, and one ask. A source read that settles it is support or `reproduced` from the source.

### support / needs_info / duplicate_of after a run

Same shapes as the first pass, opened with "Tested on <newest> ...: <the check, its numbers>". A duplicate after a run:

```
Tested on <newest> with your attached design: the <command> fails the same way.

Minimal operations:
1. ...

Result: `<exact error>`.

This is the same failure as <T-x>, tracked in <issue link> (<state>): its test case is the same <n> operations. I'm marking this as a duplicate; a reply here reopens it.
```

Support for a deliberate refusal: what the guard protects, in the user's words, then what to do instead.
