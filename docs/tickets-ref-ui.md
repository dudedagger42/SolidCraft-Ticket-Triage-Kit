# Tickets reference: UI reports

Looked up for a report about the app's own interface: a setting, a key, a label, a panel, a dialog, a message on a
path the CLI does not take. Nothing here needs a design. Procedure: [tickets-haiku.md](tickets-haiku.md),
[tickets-sonnet-repro.md](tickets-sonnet-repro.md).

## Where the answer is

| Report | Source | What decides it |
|---|---|---|
| A setting that should exist or should cover a case | the Preferences doc pages (`docs/design/preferences/pages/*.md` at the tested tag) | the setting's exact label, and whether it covers the reporter's mode (while a tool is active, in a sketch) |
| A key or a button | the newest build's `commands` dump: `shortcut`, `tab`, `panel` for that command in that mode | `shortcut: null` in that mode is "no shortcut", whatever a menu label shows |
| A start-up or graphics symptom | the troubleshooting guide (`docs/book/src/guide/troubleshooting.md`) | the guide's own line |
| A short title naming a missing thing | the screenshot | what the screenshot shows (a Preferences page, a panel), not what the title's word means elsewhere |
| A label or message "missing" or wrong | the source at the newest tag: `git grep -n "<label as shown>" <tag>` in the locale files gives the key, `git grep -n <key> <tag>` the code | the condition that decides whether it shows |

## First pass: look it up before you queue it

Look it up before you hand it off; the repro lane spends 25-45 minutes on what a doc line answers (round 6: 3 of 7 false hand-offs).
The Preferences doc pages for a setting that does what the reporter wants; the `commands` dump's `shortcut`,
`tab` and `panel` for a key or a button. A setting found → `answer_source: prefs_doc`, the label in
`answer_evidence`: your proposal. Then `gh search issues` with the setting's label: an open issue for the
case the setting does not cover (it hides the readout, but not while a tool is active) → `canonical` = the issue;
`decide` posts duplicate_of with the support template plus "Tracked in <issue> (open)", and `gh search prs` names
an open fix PR as "not merged yet". A key the dump binds to no command in that mode (`shortcut: null`) → kind
`feature` with the dump line ("in 0.45.0 Move/Copy Sketch Entities has no shortcut") and where to start it
(as on a pilot ticket). Only a UI report that neither answers goes to the source check.

Since v2 a line you found is a proposal: `decide` queues it for the quick look, which checks that the line covers the
reporter's exact case. Only the open issue you checked for the uncovered case is posted by the first pass (row 4c-0).

## Repro lane: rows keyed on a UI shape

| The shape | Do this first |
|---|---|
| A label, button or menu entry "missing" or wrong | `git grep -n "<label as shown, in the reporter's UI language>" <tag>` in the locale files gives the key; `git grep -n <key> <tag>` gives the code that shows it. Read the condition that decides whether it shows (its enabled or shown check) before answering |
| A key or shortcut "does nothing" | the `commands` dump's `shortcut` for that command in that mode is the binding; a label in a menu or a context menu is not. `shortcut: null` → feature (the shortcut), with where to start the command |
| "How do I turn off X" / a setting that should cover it | the Preferences doc page and the source's condition: does the setting cover the reporter's exact case (while a tool is active, in that mode)? Then `gh search issues` and `gh search prs` with the setting's label: an open issue for the uncovered case → duplicate_of it with the open PR named, priority `P1`; covered → support `n/a` |

## Repro lane: verdicts read from the source

| Runs or source show | Verdict |
|---|---|
| A message printed on an app-only path (save, open, start-up, a dialog: the log shows the GUI action before it) | find the message in the source at the newest tag and read its condition; `eval` shows the design meets it → reproduced (`Result:` the message, plus the `eval` line that meets the condition); does not meet it → not_reproduced; the source does not settle it → `needs-gui T-N` in progress.md |
| A wrong label, shortcut or button on a platform or path you cannot run (macOS, the GUI), and the source at the newest tag shows the code that makes it | reproduced from the source: log `"build": "source at <tag>"`, `min_ops` = the UI steps, no repros file; `Minimal operations:` the UI steps; `Result:` what the code shows, naming the function. Check upstream main too before calling it open |
| The app's own help text (`help.<command>` in the locale file, the command's tooltip) promises what the UI does not do, and the source at the newest tag shows why: no code reads the command's reply (a button that "shows" a graph nothing draws), or the dialog's picker excludes an input the command takes (a sketch the engine splits by, a pick mask of planes and faces) | reproduced from the source, `P1`, with the headless run that shows the engine side works (`Result:` the function and line). Not feature (the app promises it), not not_reproduced (the source settles it; headless is no gap here). Workaround only if a run passed at the reporter's scale (round 6: a split by the sketch made 1,900 slivers until loops were joined) |
| Needs a GPU or the desktop app | "Not reproduced here: this needs ..." + what `eval` shows + the one A/B ask (needs_info) |

`fixed_since` from the source (a UI report you cannot draw): name the fix PR with the compare check, and also the
open issue that tracks the symptom (search the words on screen, and `gh search prs` with them). A merged PR that
closed another issue leaves the tracker open: "fixed in 0.45.0 by #PR; #N is still open".

A UI or display report read only in the source keeps `P1`, never "cosmetic" `P2`. A missing shortcut is a feature, `P2`.

## UI paths a reply may name (lint TK14; `kit/ticket-ui-paths.json`, checked on 0.45.0)

- Preferences › Graphics
- Preferences › Graphics › Graphics API
- Preferences › Graphics › Start in safe graphics mode
- Preferences › Graphics › Curved surfaces
- Preferences › General › Largest file to open: STEP
- Preferences › Keyboard Shortcuts

Anything else is "Search commands → <label>".
