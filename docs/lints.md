# Lints

Every comment is checked before `post`, `fix` and `reply`. A **block** stops the post; a **warn** is shown to the reviewer.
Profiles: `first` (the first pass, which runs nothing), `repro` (ran it), `all`.

## Code lints (`kit/triage.py`, `lint_comment`)

| Id | Severity | What |
|---|---|---|
| S01 | block | A signature ('Triage by', 'Verified by') in the text: the kit adds the one header from the posting login |
| Q01 | block | More than one question (reproductions excepted) |
| T01/T02 | block | A postable verdict without a comment, or a comment on needs_repro / no_action |
| T03 | block | Over the length limit (first pass 900, reproduction 2400, reply 900) |
| G01 | block | Doubled word: a garbled edit |
| G02 | block | Unbalanced backticks, bold markers or parentheses |
| G03 | block | Does not end with a full sentence |
| G04 | warn | A sentence starts in lower case |
| V01 | block | Asks to retest on a version that is not the current release (live from gh release list) |
| P01 | block | A local path with a user or folder name |
| P02 | block | A name from state/private-names.txt (private or work files) |
| P03 | warn | Links an upload: make sure it is a public test file |
| M01 | block | @-mentions anyone but the reporter |
| M02 | block | Asks for a screenshot or recording when the thread already has one |
| N01 | warn | Links an issue that is not in the case, the thread or the answers |
| K01 | block | Kernel framing ('kernel work') when E9 says the step is not in the kernel |
| Z01 | block | Modelling failure with no file, and no zip request |
| Z02 | block | Zip request on a crash, GUI or usage report |
| D02/D05 | block | Duplicate comment does not link the issue, or does not say it is closed |
| X01 | block | Reproduction without a Root cause (confirmed|likely|unknown) line |
| X02 | block | Reproduction or non-reproduction without the build it ran on |
| X04 | block | The current release appears, but not as the build it ran on: it must come from an "on <version>" statement ("Tested on 0.44.1:", "Reproduced on 0.44.1", "On 0.45.0-rc.3 (newest):"; the current release or newer). A version in parentheses or after a negation in the same clause ("(I have no 0.44.1 build)", "could not test on 0.44.1") does not count |
| X03 | block | could_not_test without the exact 'I can only triage here; this still needs to be reproduced.' |
| L01 | block | Non-English report without the translation |
| L03 | block | A follow-up reply to someone who did not write English, without `reply --translation F --language L` |

## Answer checks (`validate`, before `decide`)

Every applicable checklist question answered with the right type; `app_check` for how-to and feature questions; a real reason in `attachment_not_runnable` (never 'cannot download'); `duplicate_of` only from the candidates or the cluster table, with the shared text; an exact-error candidate rejected with a reason.

## Pattern lints (`kit/rules.json`)

| Id | Profile | Severity | What |
|---|---|---|---|
| R001 | all | block | Speaks for the project ('we ...'). Report facts; maintainers decide. |
| R002 | all | block | Thanks or filler. Every comment must move the issue forward. |
| R003 | first | block | The first pass runs nothing: a bug with steps or a file is needs_repro. |
| R004 | first | block | Claims an action the first pass does not perform. |
| R005 | all | block | Untested workaround. A workaround is allowed only from the repro profile with `workaround_tested` filled in. |
| R006 | all | block | Praises the report or an attachment. |
| R007 | all | block | Speaks for the maintainers or promises work. |
| R008 | all | block | 'Can't download' excuse: zip and tar both extract with the kit (repro/replay.py). Run it, or say exactly what the archive holds. |
| R009 | all | block | Mentions a .solidcraft file without telling the reporter to zip it (GitHub refuses a bare .solidcraft). |
| R010 | all | warn | 'Fixed in <version>' needs the fix's merge time checked against the release time, in source. |
| R011 | all | block | Asks for a file that is already attached in the thread. |
| R013 | all | block | Template fragment or placeholder left in the text. Re-read the whole comment as the reporter will. |
| R014 | all | warn | Filler or condescension. |
| R015 | all | block | Describes what a screenshot shows without having opened it. Open it (image_files) and list it in images_viewed, or say nothing about it. |
| R016 | all | block | Internal tooling named in a public comment. Say 'I found no existing request', not 'the case file shows'. |
| R017 | all | block | Restates the report. Start with the question or the answer. |
| R018 | all | block | 'The command list' is tooling, and cannot answer questions about buttons, options or settings. Say what you saw in the app, or that you did not check it. |
| R019 | all | block | View modes and visual styles are UI, not commands. Check docs/ui-features.md and the view toolbar first. |
| R020 | all | block | Translation written inside the comment. Put it in the `translation` field only (the kit appends it). |
| R022 | all | block | The Environment block already gives the version; ask only for what is missing. |
| R023 | all | block | The Environment block's Renderer line names the GPU; read it before asking. |
| R024 | all | block | Do not ask whether a split-off request should stay under its parent: link the parent and ask a real product question, or post nothing. |
| R025 | all | block | The Environment block already gives the OS. |
| R026 | all | block | A triager cannot file, log or track anything. Say what the app does or ask the question. |
| R027 | all | block | Says kernel work is paused (#3992, 'paused upstream'): the pause ended with 0.40. |
| R029 | all | block | Generic request for 'more information'. Ask for ONE named thing (the design zipped, the error text, the step that fails). |
| R030 | all | block | Priority and importance are internal. Labels and ranking belong to the maintainers. |
| R031 | all | block | Talks about itself instead of the issue. The header already says who posted. |
| R032 | all | block | Markdown heading in a comment. Plain sentences; a reproduction may use bold labels. |
| R033 | all | block | When you could not run it, say exactly: 'I can only triage here; this still needs to be reproduced.' |
| R034 | all | block | A signature line inside the text. The kit adds the one header ('Triage by <account>'); never write another. |
| R035 | all | block | Instructs the reporter as if a fix were known. Ask whether it still happens on the current release instead. |
| R036 | all | warn | A cause stated from a guess. Name the evidence (the error text, the file:function you read) or ask a pointed question. |
| R037 | all | block | 'Same as #N' is a duplicate claim. Use the duplicate verdict (same command AND same failure, live-checked), or say 'related: #N' and why. |
| R038 | all | warn | Emoji in a triage comment. |
| R039 | repro | block | A reproduction must name the build it ran on ('reproduced on 0.25.1'). |
| R040 | all | block | Says we lack a build or cannot get a version ('I have no 0.44.1 build', 'no build I have', 'can't test on X'). Install it (kit/getbuild.sh, kit\getbuild.ps1) and state the version tested. |
| R041 | all | block | Apology or complaint ('sorry', 'unfortunately'). State what was tested, on which version, and what it showed. |

## Ticket lints (`kit/tickets.py`, tickets.solidcraft.io)

Run with `triage.py tickets lint --reply F --ticket T-N.json --verdict V --by first|repro [--log-line L] [--repro R]
[--newest VERSION] [--language xx]`, `tickets lint-repro`, `tickets lint-log` and `tickets lint-artifact`. Tests: `tests/test_tickets.py`.

| Id | Severity | What |
|---|---|---|
| TK01 | block | The reply does not start with the one header line `**Triage by <account>:**`, or carries a second one |
| TK02 | block | The reporter's name, email or email name; any email address |
| TK03 | block | Private-ticket text (6 words in a row), or an attachment's file name, in anything that leaves the ticket: repro file, example, queue file, log line; (v5.10) a short name the reporter typed in their own words (`Core_A`, `wall_t`, `RimH`, `Pin2`: underscore, inner capital, or letters with digits) in an artifact that leaves the ticket, or a repro-param name a public reply names that the reporter did not write. The app's default names (Body3, Sketch2, Fillet1 ...), common words, our command and feature names and the app's own error words are allowed |
| TK04 | block | Public ticket: the GPU model from `system`, or a coordinate from `repro.failing.params`, that the reporter did not write in the title or body |
| TK05 | block | A local path: user folder, temp folder, the lane's work or state folder (replies and repro files) |
| TK06 | block | reproduced / fixed_since / a run not_reproduced without an "on <version>" statement, or tested only on a build older than `--newest` (RCs count) |
| TK07 | block | reproduced without a `Minimal operations:` line and a numbered list |
| TK08 | block | reproduced without a `Result:` line carrying the exact error of the repro file, or with no signature in the log line and repro file |
| TK09 | block/warn | Filler: thanks, praise, apology (block); "simply", "just", "obviously" (warn). Reuses R002, R006, R014, R041 |
| TK10 | block | More than one question in a language half ("?" inside code does not count) |
| TK11 | block | Reporter's language is not English (their own text, else `system.locale`) and the reply is not: that language, a line `---`, English. Warn: two halves for an English reporter |
| TK12 | block | A gendered or titled address (Herr, Frau, Sr., Sra., Mr., Madame; Pan/Pani in a Polish reply) |
| TK13 | block | An unverified claim: says reproduced with no `repros/T-N.json`; a workaround without `workaround_tested` (repro lane) or the words "I couldn't test it"; "fixed in/by" without `fix_checked` or a family row |
| TK14 | block | A UI path "A › B" that is not in `kit/ticket-ui-paths.json` |
| TK15 | block | "correction:" inside a reply (a draft patched mid-way) |
| TK16 | block | A language half over 1400 characters (first pass) or 2600 (repro) |
| TK19 | block | First pass posting reproduced / not_reproduced / a non-family fixed_since, or claiming a run ("Tested on", "I ran") |
| TK20 | block | `repros/T-N.json` schema: UTF-8 JSON; `ticket`, `build` with a version, `signature`, `error`, integer `of_ops`, non-empty `ops` of `{cmd, params}`, `fails_at` an index into `ops`; `from` one of replay, rebuild, stand-in, example; private ticket: scalar params or `"private"` unless `from` is rebuild or stand-in. Warn: a `cmd` that is not a command id |
| TK21 | block | Log line: verdict not in the list (feature_request is spelled feature); missing fields; reproduced without integer `min_ops` / `of_ops`, signature, `ops_file`, build; duplicate_of without its canonical; `ops_file` that does not exist; priority class (below) |
| TK21/TK22 | block | Priority class (round 3): `P2`/`P3` without verdict feature (or duplicate_of with `kind: "feature"`) or a drawing sheet (`failing_command` drawing.*, or the app's error names a drawing); `n/a` without verdict support or `injection: true` |
| TK23 | block | Reply says no ticket or GitHub issue covers it and the log line has no `issue_search` (query and result count), or says no other ticket shows it with no `ticket_search` (an empty `similar` is no search); or the logged search passed `--state all` (the search errored: leave `--state` off) |
| TK31 | block | Reply offers the kernel check (the `validation` setting) switched off: a testing setting is no workaround for a reporter |
| TK24 | block | Log or cand line: a fillet or chamfer (`failing_command`, else the error naming fillet/chamfer and no loft, shell or sweep) with verdict support, feature or reproduced and priority other than `P0` (blend row first) |
| TK25 | block | Repro reply says the design no longer rebuilds on the newest build ("does not rebuild") and the log line's priority is not `P0` (a regression is a hotfix), unless the reply names a font not installed or a missing linked file, or says the release documents the loss and the log line names the source in `documented_loss` |
| TK26 | block | Repro reply: the imported body already fails the check ("import ... already carries / fails the check / needs repair before"), verdict not duplicate_of, and no solidcraft#17689 |
| TK27 | block | Reply with verdict duplicate_of that calls itself a second case, or says the trigger or the operations differ: same error with another trigger is reproduced |
| TK28 | block | Repro reply quotes "unknown complete source profile" (a text sketch) and names no font: a font not installed on this machine, no regression. |
| TK29 | block | `lint-prep <file>`: a line of a round's `prep-notes.md` (or any file the lanes read) names a ticket beside a priority or a verdict. The gold goes to `gold-priority.jsonl` only (round 6: five priorities leaked) |
| TK33 | block | (v5.10) The reply names another ticket (`T-N`, a `/t/N` tickets URL, `ticket #N`, or a bare `#N` that is one of the ticket's `similar` tickets). Allowed: the ticket's own `duplicate_of` (log line `duplicate_of`/`canonical`, repro file, ticket), the canonical of the family named in the log line, a ticket titled "[Tracking] ..." in `similar`, a number in `kit/tracking-tickets.json`. GitHub URLs and `owner/repo#N` are fine (a bare `#N` is TK34) |
| TK34 | block | (v5.12) A bare `#N` outside code: a GitHub issue or PR is written `tangency-labs/solidcraft#N` (or solidcore, or a URL), a ticket `T-N`. Lanes wrote bare numbers in four replies that linted clean |
| TK35 | block | (v5.13) A body, solid or component named in quotes (body `X`, solid 'X') whose name is not an app default (Body1, Body1 (3), ...) or `…`: the reporter's own name, usually inside a quoted error. Write body `…` and 'your body'. |
| TK10 | block | (v5.14) Also counts asks: every sentence with a '?' or starting please send/try/tell or can/could/would you, in the English half, any verdict. More than one blocks. The old needs_info template's "Please send ... Can you attach it?" was two |
| TK35 | block | (v5.14) Also any name the reporter typed (repro steps' body/name/parameter values, and names the app quoted back in the ticket's title, body or failing error), in prose or inside backticks. Values (10 mm), planes (XY), thread sizes (M10) and app defaults (Body46 (4), Part 1, Corpo4) are not names. |
| TK37 | block | (v5.14) `--action`: the reopen line ("a reply here reopens it") only with close or duplicate, and a close or duplicate needs it. |
| TK38 | block/warn | (v5.14) An odd number of backticks in a paragraph (nested code). Each backticked span of 12+ characters with a space must occur in the ticket, the log line, the repro file or an `--evidence` file; block when `--evidence` or `--repro` is given, else warn. |
| TK39 | block | (v5.14) A command id (kit/command-ids.json, from `solidcraft-cli commands` 0.47.0) in prose: use the label or a UI path. Inside a quoted error it is fine. |
| TK40 | block | (v5.14) "X (newest)" or "the newest build X" where X is not the newest stable-or-RC tag (`--newest`, else `gh release list`, cached 30 min). |
| TK41 | block | (v5.14) "Create Issue…" or "Report an Issue": both file a new report. Ask for an upload on this ticket |
| TK45 | block | (v6.0.8) a size the reporter set in the failing command (radius, distance, thickness, angle) quoted back, code spans included. Write "your radius". A line that says "our"/"ours" (or a from-scratch reply's numbered steps) is our stand-in and passes. |
| gate | block | (v5.14) A post or repro decision.md needs a `reply-check:` line (docs/tickets-reply-check.md) |
| G01-G04, R007, R013, R029, R031, R032, R038, R040 | as above | The GitHub lints that fit tickets also run on ticket replies |
