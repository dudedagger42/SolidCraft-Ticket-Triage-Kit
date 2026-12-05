# Tickets reference: commands and the CLI

Looked up while running: the `solidcraft-cli` and `gh` commands, the minimizing tactics, the repro file, and the rows
keyed on a command. Procedure and time caps: [tickets-sonnet-repro.md](tickets-sonnet-repro.md). Error-keyed rows:
[tickets-ref-families.md](tickets-ref-families.md). UI rows: [tickets-ref-ui.md](tickets-ref-ui.md).

## Take the ticket, get the build

1. **Take** the oldest `LOG/queue/T-N.json` in your shard. `claim_ticket N as "L"` (skip if someone holds it).
`get_ticket N` → `state/tickets/T-N.json`. Save it in the [redacted shape](tickets-ref-fields.md#saved-ticket-redacted-shape), values copied verbatim: never retype, condense or start from another ticket's file (the kit refuses a file whose id, name and url disagree). `download_attachment` the design, log and screenshot into
`state/tickets/T-N/`. A design refused as too large: set `design_fetch_failed`, re-run `decide`, and follow it
(usually a stand-in, or the design ask). Never fetch it another way. Before the design ask, rebuild a stand-in from
the screenshot and the failing command's edge points (`facts.edge_points_plane`, the point spacing gives widths and
radii): a plate, a slot, a loft from it, then the blend. The gold rebuilt three no-design blends and lofts this way
in round 4 (stand-in, at most 5 runs).
2. **Build.** `kit/getbuild.ps1 ensure latest` and `ensure rc` (`getbuild.sh` elsewhere); test on the newer of the
two. RCs count as newest. Add `ensure <reporter's version>` when it is older: it shows a boundary.
**Source:** a SolidCraft clone with its tags (`git clone --filter=blob:none https://github.com/tangency-labs/solidcraft`,
`git fetch --tags`). Read it at a tag, never at a working tree: `git grep -n "<text>" <tag> -- crates/`,
`git show <tag>:<path>`.
**Eval rounds:** the run sheet names the eval build and the build the gold was made on (round 1-2: 0.45.0 and
0.45.0-rc.4). When the case passes on the eval build, run it on the gold's build too, before any verdict. Record
every build it failed on in `failed_on` (log and cand line). Fails on the gold's build, passes on the eval build:
`fixed_since`, with both runs in `fix_checked`; the scorer counts that as agreeing with a gold `reproduced`.

## GitHub searches (`gh`)

`gh search issues` takes `--state open` or `--state closed` and nothing else: **leave `--state` off** and it returns
open and closed issues both. A search that exits non-zero found nothing and proves nothing (lint TK23 blocks a logged
search that passed an invalid state). `gh issue list` is a different command; do not copy its flags.

**Issue search, every ticket, before any verdict.** `gh search issues --repo tangency-labs/solidcraft "<3-6
  distinctive words of the innermost error>"`, the same in `tangency-labs/solidcore`, and for a message shown by the
  app (a dialog, a command search entry) its words too. One query must use the words the user sees on screen
  (button labels, the notice or menu text, not the source's identifiers), and one is two words only, before "no
  issue". Many issues are auto-titled "<COMMAND>: operation failed" and carry the error only in the body: also
  search a distinctive phrase with `--match body`, and read that command's "operation failed" issues. Run the
  searches on every reproduced ticket, also when the error text looks new. An issue is cited only after it was
  opened (state, message, trigger), never from its title. After a title hit, read its comments too (`gh issue view <n> --json comments`): the answer is often in
  the first comment. A generic SMLib status (`status 1001`, `status 1006`) never matches an issue alone: the
  same command is required. A session type or OS difference alone (X11 vs Wayland) does not break a GUI-symptom
  match. Read the open issues whose title or body names the same
  innermost error and the same trigger (the same command, the same kind of input: an imported body, a cut flush
  with an earlier cut's faces, a command started from command search). A match → `duplicate_of` the issue
  (`"duplicate_of": "tangency-labs/solidcraft#N"` in the log line and the cand line: round 6 left it null twice): your run is the check; minimize only as far as needed to show the
  trigger matches, and write "likely" when you inferred the trigger rather than ran the issue's own case. An open
  fix PR: name it, untested. Record the query, its result count and the issue chosen in the log line's
  `issue_search`. A search that errors is no search. "No existing ticket or issue covers this" only after a clean
  search (lint TK23).

First pass, for a request: `gh search issues --repo tangency-labs/solidcraft "<two keywords>"`, twice (the reporter's
goal in plain words; the words of the refusal), then `gh search prs` with the same words. An issue for the same
request, opened with `gh issue view` → `canonical`. A **closed** one may be fixed in the newest tag: the repro lane
checks the fix (`gh api compare/<merge sha>...<newest tag>`) and tests it. "I found no GitHub issue" only after a
clean, empty search, with the query and `0 results` in the log line's `issue_search`.

## Look before replaying (one run each, cheap)

- `solidcraft-cli eval design.sc`: read `timeline[].error` and `timeline[].warning` first. A lost reference or an
  earlier failing feature explains most "unknown body" reports.
- The design's sha against `repro.design_sha256`: if it differs, say in one line that the file differs from the snapshot.
- `repro.undo_steps` > 0 with no failing command: the design is the state after the undo; check the feature is in it.
- Failing command "unknown": the log names the UI action; map the label to its id with `solidcraft-cli commands`.
- **Duplicate first.** The queue hint names `same_title` or a maintainer-marked group (`group_canonical`):
  `get_ticket` that ticket and compare its `repro.design_sha256` and failing command with this one. Same design
  and same command → duplicate_of (the older ticket, or its canonical) with no minimizing. A group the maintainers
  mark as one → duplicate_of its canonical unless your run fails in another command or with another innermost
  error. A canonical with no `repros/T-x.json` and no tools to read it (dry rounds): write "same error as T-x" and
  follow the table below; never invent its operations.
- `solidcraft-cli script` refuses the design (model parameters, nested components: solidcraft#886): go straight to
  `eval` with `timeline.roll_to <feature id>` (volume and faces per step); it needs no script.
- The design's own history has failing features: replay with `--allow-errors`, or "N timeline features failed, so
  nothing was written" hides your command's real result. In the reply: "Your design's history already has <n>
  features that fail on <build>; I ran the command with them left as they are."
- Read `facts.language` before writing the reply (it can differ from the UI text in the report).
- Replays may run with `--param-check warn`: an unknown parameter key (a parameter of another command) is then
  named instead of silently ignored.
- A failing `sketch.*` command needs `sketch.edit <id>` first; with no id in the report, use the last sketch in
  the history and say so.
- `timeline.roll_to` is for reading volumes, not an undo for the next command: to run a command on an earlier
  state, `timeline.delete features:[id]` in the same run (or delete in a copy of the design).
- A drawing view's ids change every run: run create + save, read the ids with `drawing.check`, then
  `drawing.open` the saved design to edit a view. Read the view's starting scale before trying others.
- Test the reporter's own complaint first. A different failure met on the way goes in the reply as an extra
  finding; when the complaint itself could not be tested, say so in one line.

## Replay

Write `replay.json` from `repro.failing` and run `solidcraft-cli run replay.json --in design.sc` on
the newest build, then on the reporter's version. Match on the **innermost error segment** (the last
`: `-separated part), not the whole string: texts change between builds.

## Verdict rows (what the runs show)

The seven questions in [tickets-sonnet-repro.md](tickets-sonnet-repro.md) decide the verdict; these rows are the long
form, for the case a question does not settle. Source-read rows are in [tickets-ref-ui.md](tickets-ref-ui.md).

| Runs show | Verdict |
|---|---|
| Fails the same way on the newest build | reproduced → minimize |
| Same design and command as a `same_title` ticket, or a maintainer-marked group with the same innermost error | duplicate_of, with the check you made |
| An open issue (the issue search above) with the same innermost error and the same trigger | duplicate_of the issue, with your run as the check ("likely" when the trigger is inferred). A trigger you know differs (other operations, other face types, "I did not match the operations") is no duplicate: reproduced, "same error as #N, a second case" (lint TK27) |
| Fails on the reporter's version (or the gold's build), passes on the newest (same script, same design) | fixed_since; `fix_checked` = both results; `failed_on` |
| The same refusal on both, but the reporter's build prints an unclear or wrong message and the newest prints the true cause ("no face at ..." became "needs a solid body; mesh bodies can only ...") | fixed_since (the message), with the new message's remedy run; `failed_on` the reporter's build; priority `P1` |
| Passes on both, and the run took the same code path as the report | not_reproduced: say what you ran, ask the one thing that would close the gap |
| The app is right and its message gives the true cause: the message (an error, or an `eval` warning when nothing failed) states the reason, the design confirms it (a face normal, a count, a size, a cap such as "more than N pieces"), and the user can act on it. A geometric reason with a clean size threshold (thicken past the tightest bend) is support, never "until it is fixed" | support: give the remedy you ran (or the limit and how to stay under it); priority `n/a` unless it is a blend (`P0`, TK24) |
| A blend says "not supported yet" (a corner of this kind, larger than the faces allow) and you found what limits it (a sliver or ledge face at an edge's end, a neighbour feature touching the corner) with a run that reaches the reporter's exact result another way (the edges as separate features, Delete Face on the sliver first) | reproduced: the kernel's blend gap, the limiter in "What decides it", the tested workaround; "like" the solidcore issue of that family. Not feature, not support. `P0` |
| The refusal is right, but it says "not supported yet", or the reporter's exact result (that radius on those edges, that constraint between those entities) cannot be made today, only approximated (a smaller radius, another construction) | feature, with the approximation that ran as "what builds today"; priority `P0` for a blend (TK24), else `P2`/`P3`. Support only when the reporter's own goal is reached by another input or command. For a blend, first look for the limiter (the row above): `model.edges` / `model.faces` at both ends of each picked edge, each pick alone, the picks as separate features, the blend with the touching neighbour feature dropped. A reporter who says another CAD builds it is a reason to look harder, not proof |
| The message is not the true cause: it shows the app misread the input (a parsed value that differs from what was typed), its remedy is already in place or a tolerance is to blame, or a valid model is refused in a derived output (a drawing view, an export) | reproduced, with the workaround if a run passed with it. A passing parameter (another scale, another size) is a workaround, not proof of support |
| It fails, and the cause is one you had to dig out of the design: the message does not say it (`unknown body` from a body an earlier feature used up, a pattern replaying into it) | reproduced: the minimal operations, the cause in one line, and the workaround only if a run passed with it. Not support: the user could not have acted on the message |
| Same minimal operations as the queue file's canonical | duplicate_of, with the operations |
| Same error, other operations | reproduced: "same error as <issue link>, a second case" (another ticket is named only as the duplicate target, TK33) |
| Stand-in refused the reporter's own pick, or 5 stand-in guesses without the error | needs_info: ask for the design. Candidates derived from the geometry (below) are not guesses: run them first |

A headless pass is evidence only for the code path it ran. Before not_reproduced, check that your run went
through the command the log shows; the CLI does not take the app's save, open and dialog paths.
fixed_since on a design whose sha differs from `repro.design_sha256` is still fixed_since (both builds ran the
same file); say in one line that the attached file differs from the snapshot. A pass with no error to compare
is proved by the result: the body is closed, the face count and the volume change as the command should make
them; for solids also the 10 mm box-cut probe under Minimize.

## Minimize

Cheapest tactic first. Stop when the full repro reaches 25 minutes (or 40 runs) and report what you have ("not cut further:
k of n needed so far"); a history you could not cut at all has `min_ops` = `of_ops` and `"cut": false` in the log
line (`"cut": "params"` when only a list parameter was cut). With runs over a minute (converted meshes, big
imports) the 25 minutes are the cap, not the 40 runs. Runs over a minute each (per-edge loops, radius ladders on
big bodies) go in the background or in one script, never one shell call per variant against the shell's time limit.
0. **Silent loss or "does nothing"** (a volume, a feature or a face disappears without an error): `eval` with
   `timeline.roll_to` before and after each suspect feature and compare volumes. It is the first tactic there.
1. **Rebuild first** when the failing faces come from one feature (their names share an `F<id>:` prefix) or the
   kept set is 8 features or fewer: primitives (`solid.box`, `solid.cylinder`) + that feature + the failing
   command. It is faster than cutting a long history, and it is public-safe.
2. **Cut the timeline:** drop trailing features, then one feature or chunk at a time; keep a deletion when the same
   innermost error remains. Repeat until a full pass removes nothing. `solidcraft-cli script` refusing the design
   (nested components, solidcraft#886): delete features in a copy of the file, or `timeline.roll_to`. Do not drop a
   middle feature from `script` output: later features lose their references ("reference no longer exists"), which
   is not the bug. Use `timeline.roll_to` or delete in a copy of the design, or call a feature needed when a later
   one references its faces.
3. **Re-pick** before calling a feature needed: if the dropped feature made the picked face or edge, pick the
   equivalent face on the remaining body and retry. How: `model.faces` on the remaining body, take the face with
   the same normal (and surface type) whose centroid is nearest the old pick, and use its point. A feature that
   only moved, repaired or scaled the body is not needed once the re-pick works; one whose geometry the failing
   command meets (an earlier fillet the new one runs into) is.
4. **Cut list parameters** of the failing command (tools, edges, faces) by halves: a 79-tool Combine was 6 tools;
   18 edges were 2. "Same failure" is the same innermost error: a drop that changes the error keeps that item, and
   the change goes in "What decides it". The result is 1-minimal for that error; say so.
5. **Flip one parameter at a time** on what is left (operation, taper, symmetric, tangent chain, radius ladder at
   0.25x, 0.5x, 0.75x, 1.5x, up as well as down). The pass/fail pairs are the "What decides it" list and the source
   of any workaround.
6. **Probe validity:** after any "passing" variant, cut a 10 mm box from the body (`solid.box` with `operation: cut`
   and `targets: [<body>]`; a body inside a component needs the target named). A body that passes its feature
   and fails the probe is still broken; that variant is not a workaround. For "already fails it" / "as it was
   before this feature" errors, the same probe after each history step finds the feature that breaks the body.

## The repro file, the reply, the record

7. **Write `LOG/repros/T-N.json`** (UTF-8, `\n` line ends):

```json
{"ticket": N, "build": "0.45.0", "signature": "<ticket's signature, or '<command> — <normalized error>'>",
 "error": "<exact line from the run>", "of_ops": 15, "from": "replay | rebuild | stand-in",
 "ops": [{"cmd": "solid.box", "params": {...}}, ...], "fails_at": 3}
```

- `ops` is exactly the list you ran and saw fail, in order. `fails_at` is the index of the failing op.
- Count features plus the failing command; a sketch belongs to the feature that uses it. User parameters
  (`parameters.add`) are not operations. `min_ops` = `len(ops)`
  counted that way; `of_ops` = the same count for the reporter's design.
- **Private ticket** (or a public ticket whose design is private): a `replay` file keeps command ids and scalar
  params only (counts, booleans, sizes) and writes `"params": "private"` otherwise. Its `ops` list the design's
  features in order as command ids (`"params": "private"`), then the failing command with its scalar params; a run
  of same-type features may be one entry with `"repeat": n` (`min_ops` counts each). The `error` field is the
  app's output and is quoted verbatim (paths cut), as the reply's `Result:` line must be. A `rebuild` or `stand-in` in
  generic numbers may keep full params. Never the design, its name, or the reporter's coordinates.
- Check: `python -X utf8 kit/tickets.py lint-repro LOG/repros/T-N.json --ticket state/tickets/T-N.json`.
8. **Reply.** Write `state/tickets/T-N.reply.md` from [tickets-templates.md](tickets-templates.md). Then list every
factual claim in it and tick the run, the `commands` line or the doc line that proves it; cut what has no tick.
In the log line set `workaround_tested: true` only if a run passed with the workaround at the reporter's full
scale, and `fix_checked` only with both runs (or `gh api compare/<merge sha>...<newest tag>` showing the fix inside
the tag).
9. **Re-check the build**: run `getbuild ensure latest` and `ensure rc` again. If the newest build changed since
you took the ticket, re-run `ops` on it and update the reply.
10. **Lint**: `python -X utf8 kit/tickets.py lint --reply state/tickets/T-N.reply.md --ticket state/tickets/T-N.json
 --verdict <v> --by repro --log-line state/tickets/T-N.log.json --repro LOG/repros/T-N.json --newest <version>
 --action comment|close|duplicate --evidence <run outputs>`.
 Fix every block. Read the reply once, top to bottom. `comment` it once. `release_ticket N`.
11. **Record** (run `lint-log` on the line before any cand line is appended): one line in `LOG/log/L.jsonl` (the first pass's fields, plus `"route": "repro"`, `min_ops`, `of_ops`,
 `fails_at`, `ops_file`, `build`, `difficulty`, `priority`, `workaround_tested`, `fix_checked`, `failed_on`, `cut`, `group_canonical`); delete
 `LOG/queue/T-N.json`; commit your own files by name.

A run that shows a regression changes the class to `P0` (a hotfix): the design rebuilt on the reporter's build and
does not on the newest (a lost reference, a missing body), or the command passes there and fails here. Say in the
reply which build still built it (lint TK25). A rebuild loss caused by this machine is no regression: a text sketch
whose font is not installed here ("unknown complete source profile" on every extrude of it, lint TK28), a linked
file that is missing. Name the cause, run the reporter's case on their build, and keep the class's priority.

Priority: re-judge it after the run and write your own `priority_why`; "queue priority kept" or "per decide" is no
reason. A behaviour removed on purpose (a maintainer's decision in the issue) is support, `n/a`, with the issue linked.
A request about an integration (an MCP client, a third-party harness, an export to another program's add-in) is
`P3`, not `P2`: the P2 core list is modelling (round 6).
Keep the queue file's `priority` unless a run changes the class (no run, no change: a UI or display report
read only in the source keeps `P1`, never "cosmetic" `P2`). The lint allows `P2`/`P3` only for a feature or a drawing
sheet and `n/a` only for support. A run can show (a "wrong result" that is really a crash
is `P0`; a blend failure is `P0`; a support verdict where nothing is broken is `n/a`; a missing feature is `P2`/`P3`;
a wrong body is `P1`, not "lost work"), and then write the new one with `priority_why`. Table: [Priority](tickets-ref-fields.md#priority-lints-tk21-tk22-tk24-tk25-tk28).

Difficulty, for whoever fixes it: `easy` about 2 h, one crate, cause clear; `medium` 4-5 h; `hard` about 12 h, kernel
or several areas; `difficult` multi-day. `n/a` for support, feature, needs_info.

## Rows keyed on a command or a design shape

| The shape | Do this first |
|---|---|
| Offset or shell refused on an imported body, on whatever face | offset 3 or more unrelated faces, then `body.repair`: all fail and repair lists failed tests → the body is already invalid (the `already fails it` row), not the offset |
| A Combine whose single tools each pass | `body.repair` (or the 10 mm probe) after each single-tool combine: the step that leaves an invalid body is the cause, and a "passing" tool is no workaround |
| A cut, split or sketch plane whose position the report does not give | the candidates are where faces already lie (coplanar is the usual failure): `model.faces` plane positions; on a converted mesh, the heights shared by many facets (parse the STL). Run those before any uniform sweep, and say in the reply which position you assumed |
| Imported body that already fails the check (the import warns it "needs repair", `body.repair` on the import alone lists the failed tests) | tangency-labs/solidcraft#17689 (open): duplicate_of it, with your run as the check, whatever command the reporter ran on it. "No issue covers this" here is lint TK26 |
| Fillet with `edges: []` on a body named like an STL | a mesh body (`eval`: `measured_by: mesh`): Convert Mesh first |
| "Draws wrong" with a design | `eval`: closed, face count, volume. Clean geometry + a clean `SOLIDCRAFT_GPU=cpu solidcraft-cli snapshot` = a drawing fault; never use the CPU snapshot as proof of how edges look |
| "Can't drag" in a sketch | `sketch.edit` → `sketch.solve` → `sketch.drag {entity, from, to}`, read `reached`; delete one constraint at a time. The constraint that pins it is not the verdict: when `sketch.solve` leaves `dof` > 0 and a dimension at the dragged position solves (the move is allowed), a drag that stays put is reproduced (rebuild it from scratch), not support. Support only when `dof` is 0 or the dimension is refused too |
| A feature "does nothing" | compare volumes at `timeline.roll_to` before and after it |
| Stitch (or a sew/knit) refused | `eval` each input body's `closed` and its warnings first: a closed body has no open edge to sew to, and an open one's boundary edges must lie on the other's. A closed input → support (close the open body, then Combine Join), not a tolerance ladder and not "same as" a tolerance issue |
| The only design is a STEP/STL export of a part whose failing feature has history (sheet metal, a sketch on a face) | no stand-in ladder: say what the message means, then the design ask (needs_info). The first pass now posts this itself (`design_is_export`) |
| A linked GitHub issue is closed | replay the ticket's own design on the release that holds the fix before saying "fixed" |
| Delete Face: "only planar neighbours can extend to close the gap" | the face came from a feature in the timeline → suppress or delete that feature (run it). An imported body, or curved neighbours all round → reach the goal another way: fill a hole with a Join of a primitive (a cylinder of the hole's size), then `body.repair` / the probe. A run that reaches the goal → support with it, `n/a`; the open request for curved neighbours linked. "No workaround" only after the fill was tried |
