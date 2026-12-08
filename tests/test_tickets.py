"""Offline self-test of the tickets side: facts, the first-pass decision table, the reply / repro-file / log lints and the
score. No network, no tickets system.

    python -X utf8 tests/test_tickets.py        (also run by: python -X utf8 kit/triage.py selftest)

The fixtures are shaped like tickets of the 253-ticket pilot. Replies are paraphrased from replies on PUBLIC pilot
tickets; reporter names, emails, GPU models and coordinates are invented. A new lint adds one good and one bad example.
"""
import json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("TRIAGE_STATE", tempfile.mkdtemp(prefix="kit-selftest-"))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import tickets as k  # noqa: E402

FIX = os.path.join(ROOT, "tests", "fixtures", "tickets")
FAIL = []
H = "**Triage by example-account:**\n\n"


def expect(name, got, want):
    if got != want:
        FAIL.append(f"{name}: got {got!r}, want {want!r}")


def ticket(**kw):
    """An in-app report: a failing fillet, a design attached, English locale, public."""
    tk = {"number": 9001, "app": "solidcraft", "visibility": "public", "title": "FILLET: operation failed", "body": "",
          "reporter": {"name": "Jordan Example", "email": "jordan.example@mail.example"}, "signature": "solid.fillet — fillet: blend failed status 1001",
          "system": {"version": "0.44.1", "locale": "en-US", "renderer": "Vulkan, Intel(R) UHD Graphics 750", "os": "Windows 11"},
          "repro": {"failing": {"command": "solid.fillet", "params": {"radius": "2 mm", "edges": [[10.523811, 19.476188, 25.0]]},
                                "error": "SMLib fillet: operation: the blend failed (status 1001): the fillet body is not built: Fillet Corner Error: Unable to Make Topology"},
                    "steps": [{"command": "sketch.create"}, {"command": "solid.extrude"}], "undo_steps": 0, "design_sha256": "ab" * 32},
          "has_model": True, "attachments": [{"kind": "design", "name": "bracket-rev7.sc"}, {"kind": "screenshot", "name": "screenshot.png"}],
          "similar": {"tickets": [{"number": 9095}]}, "comments": []}
    for key, val in kw.items():
        if isinstance(val, dict) and isinstance(tk.get(key), dict):
            tk[key] = {**tk[key], **val}
        else:
            tk[key] = val
    return tk


def ans(**kw):
    a = {"kind": "failure", "injection": False, "steps_complete": False, "design_fetch_failed": False, "answer_source": "none",
         "answer_evidence": "", "canonical": None, "canonical_is_crash_or_family": False}
    a.update(kw)
    return a


def route(tk, a):
    d = k.decide(k.facts(tk), a)
    return d["route"], d["verdict"], d["template"]


def blocks(text, tk=None, verdict="needs_info", by="first", **kw):
    return {x["rule"] for x in k.lint_reply(text, tk, verdict, by, **kw) if x["severity"] == "block"}


# ---- facts
f = k.facts(ticket())
expect("facts: model", (f["has_model"], f["design_is_empty"], f["failing_command"]), (True, False, "solid.fillet"))
expect("facts: family from the error", f["family"], "blend-1001")
expect("facts: empty design hash", k.facts(ticket(repro={"design_sha256": k.EMPTY_DESIGN_SHA}))["design_is_empty"], True)
expect("facts: command 'unknown' is no command", k.facts(ticket(repro={"failing": {"command": "unknown"}}))["failing_command"], None)
expect("facts: camelCase fields", k.facts({"number": 1, "hasModel": True, "repro": {"designSha256": k.EMPTY_DESIGN_SHA}})["design_is_empty"], True)
expect("facts: private", k.facts(ticket(visibility="private"))["private"], True)
expect("facts: locale language when the report has no text", k.facts(ticket(system={"locale": "de-DE"}))["language"], "de")
expect("facts: an English writer on a zh-TW UI gets the UI's language first (kit owner 2026-11-21)",
       k.facts(ticket(body="The fillet fails on this edge and I can not see why it does that.", system={"locale": "zh-TW"}))["language"], "zh")
expect("facts: German text", k.facts(ticket(title="Abrundung", body="Die Abrundung ist nicht möglich und das Programm zeigt einen Fehler mit der Kante."))["language"], "de")

# ---- facts: round-1 fixes (the in-app report shape: app template body, generated title, similar.tickets with `id`)
APP_BODY = ('**Failed:** FILLET (`solid.fillet`)\n**Error:** SMLib fillet: operation: the blend failed (status 1001): the fillet body is not built: '
            'Fillet Corner Error: Unable to Make Topology\n**Settings:** body = "Body1", radius = "2 mm"\n\n{prompt}{own}')
AUTO = dict(title="FILLET: SMLib fillet: operation: the blend failed (status 1001): the fillet body is not built: Fillet Corner Error: Unab",
            body=APP_BODY.format(prompt="Was wollten Sie tun?", own=""), system={"locale": "de-DE", "app_version": "0.44.1"})
expect("facts: version from system.app_version", k.facts(ticket(system={"app_version": "0.43.0"}))["version"], "0.43.0")
expect("facts: version from appVersion", k.facts(dict(ticket(), appVersion="0.45.0-rc.2", system={"locale": "en"}))["version"], "0.45.0-rc.2")
expect("facts: auto-filed report with no own words -> the locale, not the English template", k.facts(ticket(**AUTO))["language"], "de")
expect("facts: auto-filed, same shape, Italian locale", k.facts(ticket(**dict(AUTO, system={"locale": "it-IT"})))["language"], "it")
expect("facts: one Korean word after the prompt is Korean",
       k.facts(ticket(**dict(AUTO, body=APP_BODY.format(prompt="무엇을 하려고 했나요?\n", own="파일이 안 열려요"), system={"locale": "en-US"})))["language"], "ko")
expect("facts: English own words on a German UI: German first",
       k.facts(ticket(**dict(AUTO, body=APP_BODY.format(prompt="Was wollten Sie tun?\n", own="I wanted to round the top edge of the bracket and it fails every time."))))["language"], "de")
expect("facts: a typed Chinese title with no app template", k.facts(ticket(title="希望增加快捷键", body="请增加一个旋转视图的快捷键。", system={"locale": None}))["language"], "zh")
expect("facts: the app error is not the reporter's text", k.split_report(ticket(**AUTO))[1], "")
PATHERR = {"failing": {"command": "unknown", "error": "D:\\Work files\\pump-housing.prt: SolidCraft can't open .prt files; export STEP"}}
expect("facts: a local path in the error is cut to its extension", k.facts(ticket(repro=PATHERR))["error"], "<path>.prt: SolidCraft can't open .prt files; export STEP")
expect("facts: an error that points into the model", (k.facts(ticket())["error_names_geometry"],
       k.facts(ticket(repro={"failing": {"error": "scale factors must be positive"}}))["error_names_geometry"]), (True, False))
GROUP = {"signature": "solid.offset_face — offset is refused: no certified bound", "github": None,
         "tickets": [{"id": 9032, "status": "triaged", "duplicateOfId": None, "title": "OFFSET FACE: x"},
                     {"id": 9132, "status": "duplicate", "duplicateOfId": 9032, "title": "OFFSET FACE: x"},
                     {"id": 9170, "status": "duplicate", "duplicateOfId": 9032, "title": "OFFSET FACE: x"},
                     {"id": 9466, "status": "new", "duplicateOfId": None, "title": "OFFSET FACE: x"}]}
fg = k.facts(ticket(similar=GROUP))
expect("facts: similar reads `id`", [x["ticket"] for x in fg["similar"]], [9032, 9132, 9170, 9466])
expect("facts: group canonical from 2+ duplicate marks", (fg["group_canonical"], fg["group_marked_duplicates"]), ("T-9032", 2))
expect("facts: one mark is not a group", k.facts(ticket(similar=dict(GROUP, tickets=GROUP["tickets"][:2])))["group_canonical"], None)
SAME = dict(title="EXTRUDE: body `lid 3`: the operation failed: SMLib boolean: SMLib's check refuses the result: 14 failed tests:")
expect("facts: same title with a body name and a count -> the same report",
       k.facts(ticket(**SAME, similar={"tickets": [{"id": 9275, "status": "triaged", "title": SAME["title"]}]}))["same_title"], "T-9275")
expect("facts: a generic shared title is not the same report",
       k.facts(ticket(similar={"tickets": [{"id": 9095, "status": "triaged", "title": ticket()["title"]}]}))["same_title"], None)
expect("facts: the chamfer wording of status 1001 is the blend family",
       k.facts(ticket(title="CHAMFER: x", repro={"failing": {"command": "solid.chamfer", "error": "SMLib chamfer: operation: SMLib failed (status 1001)"}}))["family"], "blend-1001")
expect("facts: the STEP cap in the reporter's own words",
       k.facts(ticket(has_model=False, attachments=[], signature=None, title="STEP import", body="I tried to open a STEP but it has more than 5000000 parameters and it will not import.",
                      repro={"failing": {"command": "unknown", "error": ""}}))["family"], "step-parameter-cap")

# ---- decide: the table of docs/tickets-ref-fields.md, one row each. v2: the first pass posts alone only on a mechanical
# match (a family or facts flag, a checked duplicate, nothing to go on); its own reading goes to the quick look as a proposal
NO_MODEL = dict(has_model=False, attachments=[], signature=None, title="Extrude failed", repro={"failing": {"command": "solid.extrude", "error": "SMLib boolean: operation failed"}})
expect("decide: failing command + design -> repro queue", route(ticket(), ans())[0], "repro")
expect("decide: the family hint rides along", "ladder" in " ".join(k.decide(k.facts(ticket()), ans())["hints"]), True)
expect("decide: failure, no design -> ask for the design", route(ticket(**NO_MODEL), ans()), ("post", "needs_info", "needs-info-design"))
expect("decide: empty design counts as no design", route(ticket(repro={"design_sha256": k.EMPTY_DESIGN_SHA, "failing": {"command": "solid.extrude", "error": "x"}}, signature=None), ans())[2], "needs-info-design")
expect("decide: design could not be fetched -> ask", route(ticket(signature=None, repro={"failing": {"error": "x"}}), ans(design_fetch_failed=True))[2], "needs-info-design")
expect("decide: failure, no design, same signature group -> same-error ask", route(ticket(**NO_MODEL), ans(canonical="T-9095"))[2], "needs-info-same-error")
expect("decide: failure, no design, full steps -> repro (stand-in)", route(ticket(**NO_MODEL), ans(steps_complete=True))[0], "repro")
SELF = ans(answer_source="error_text", answer_evidence="the Z axis does not lie in the sketch plane")
expect("decide: failure, no design, the error explains itself -> the quick look", route(ticket(**NO_MODEL), SELF), ("repro", None, None))
expect("decide: the lane's reading rides along as a proposal", "first-pass proposal, to confirm in the quick look: support from the error text: the Z axis"
       in " ".join(k.decide(k.facts(ticket(**NO_MODEL)), SELF)["hints"]), True)
expect("decide: feature with no checked issue -> the quick look", route(ticket(**NO_MODEL), ans(kind="feature")), ("repro", None, None))
HOWTO = dict(NO_MODEL, title="Where is the move shortcut?", repro={"failing": {"command": "unknown", "error": ""}})
expect("decide: question with a source -> the quick look", route(ticket(**HOWTO), ans(kind="question", answer_source="commands", answer_evidence="solid.move shortcut M; sketch.move none"))[0], "repro")
expect("decide: question, no source, design -> repro", route(ticket(), ans(kind="question"))[0], "repro")
expect("decide: a clear question, no source yet -> the quick look", route(ticket(**HOWTO), ans(kind="question"))[0], "repro")
expect("decide: an unclear report, nothing to go on -> needs_info", route(ticket(**HOWTO), ans(kind="other"))[2], "needs-info-unclear")
expect("decide: a withdrawn ticket -> one line of support", route(ticket(**HOWTO), ans(kind="other", withdrawn=True))[:2], ("post", "support"))
expect("answers: withdrawn is a boolean", bool(k.validate_answers(ans(withdrawn="yes"))), True)
expect("decide: a 'why does it fail' question with a failing command is a failure", route(ticket(**NO_MODEL), ans(kind="question"))[2], "needs-info-design")
expect("decide: display, no design, no graphics fault in the log -> repro, not the A/B ask", route(ticket(**NO_MODEL), ans(kind="display"))[0], "repro")
expect("decide: display with a design -> repro (geometry check)", route(ticket(signature=None, repro={"failing": {"error": ""}}), ans(kind="display"))[0], "repro")
expect("decide: crash, known group -> duplicate", route(ticket(**NO_MODEL), ans(kind="crash", canonical="T-360", canonical_is_crash_or_family=True))[1:], ("duplicate_of", "duplicate-crash"))
expect("decide: crash, nothing known -> needs_info", route(ticket(**NO_MODEL), ans(kind="crash"))[2], "needs-info-crash")
IGVK = dict(NO_MODEL, title="Crash in igvk64.dll during startup (device creation)", repro={"failing": {"command": "unknown"}, "unclean_exit": True})
expect("decide: family igvk64 before 0.45.0 -> canned duplicate", route(ticket(**IGVK), ans(kind="crash")), ("post", "duplicate_of", "family:intel-vulkan-startup"))
expect("decide: igvk64 on 0.45.0 is the guarded first launch, not the fixed family", route(ticket(**dict(IGVK, system={"version": "0.45.0"})), ans(kind="crash"))[2], "family:intel-vulkan-guarded")
SAFE = dict(NO_MODEL, title="Starts in safe graphics mode every time", repro={"failing": {"command": "unknown"}})
expect("decide: safe graphics + Intel in the system block -> canned duplicate", route(ticket(**SAFE), ans(kind="other"))[2], "family:intel-safe-graphics")
expect("decide: safe graphics on another GPU is not that family", route(ticket(**dict(SAFE, system={"renderer": "Vulkan, GeForce GTX 1650"})), ans(kind="display"))[2], None)
expect("decide: family mesh limit -> canned support",
       route(ticket(**dict(NO_MODEL, repro={"failing": {"command": "mesh.convert", "error": "the mesh has 167804 triangles, more than the 50000 conversion can take"}})), ans())[2], "family:mesh-convert-limit")
expect("decide: a post family wins even with a design", route(ticket(repro={"failing": {"command": "solid.scale", "error": "scale factors must be positive"}}, signature=None), ans())[1], "support")
# round-1 support over-use: an error answers a no-design ticket only when its remedy needs no look at the model
OFFSET = dict(NO_MODEL, repro={"failing": {"command": "solid.offset_face", "error": "SMLib offset faces: operation: the offset is refused: how far its neighbours extend to meet it has no certified bound"}})
EV = dict(answer_source="error_text", answer_evidence="the message gives its reason")
expect("decide: a route-repro family is never support from its error text, and never the design ask over the lane's line",
       route(ticket(**OFFSET), ans(**EV)), ("repro", None, None))
expect("decide: the same, as a question", route(ticket(**OFFSET), ans(kind="question", **EV))[0], "repro")
expect("decide: a route-repro family with nothing from the lane -> the design ask", route(ticket(**OFFSET), ans())[2], "needs-info-design")
FITS = dict(NO_MODEL, repro={"failing": {"command": "solid.fillet", "error": "not supported yet: the fillet is larger than the faces beside its edges allow, at the edge at (1.000, 2.000, 3.000)"}})
expect("decide: an error that points into the model, read as its own answer by the lane -> the quick look", route(ticket(**FITS), ans(**EV))[0], "repro")
expect("decide: an error that points into the model, nothing from the lane -> the design ask", route(ticket(**FITS), ans())[2], "needs-info-design")
ISSUE = "https://github.com/tangency-labs/solidcraft/issues/1"
expect("decide: an error, no design, an issue the lane checked -> the quick look, never the same-error ask",
       (route(ticket(**NO_MODEL), ans(canonical=ISSUE))[0], ISSUE in " ".join(k.decide(k.facts(ticket(**NO_MODEL)), ans(canonical=ISSUE))["hints"])), ("repro", True))
expect("decide: no first-pass post is ever a judged support or feature", sorted({str(k.decide(k.facts(tk), a)["template"]) for tk in (ticket(**NO_MODEL), ticket(**HOWTO))
       for a in (ans(), ans(**EV), ans(kind="question", **EV), ans(kind="feature"), ans(kind="ui", **EV), ans(kind="question"), ans(kind="other"), ans(kind="display"), ans(kind="crash"))}),
       ["None", "needs-info-crash", "needs-info-design", "needs-info-unclear"])
expect("decide: maintainers' duplicate group, no design -> duplicate_of the canonical", route(ticket(**dict(OFFSET, similar=GROUP)), ans()), ("post", "duplicate_of", "duplicate-group"))
expect("decide: maintainers' duplicate group with a design -> repro, with the group hint",
       "duplicates of T-9032" in " ".join(k.decide(k.facts(ticket(similar=dict(GROUP), repro={"failing": {"command": "solid.offset_face", "error": "no certified bound"}}, signature=None)), ans())["hints"]), True)
expect("decide: the blend family never takes a signature group as a duplicate",
       route(ticket(**dict(NO_MODEL, repro={"failing": {"command": "solid.fillet", "error": "the blend failed (status 1001)"}}, similar=GROUP)), ans())[2], "needs-info-same-error")
expect("decide: the same report sent again (same title with a body name)", route(ticket(**dict(NO_MODEL, **SAME, similar={"tickets": [{"id": 9275, "title": SAME["title"]}]})), ans())[1:], ("duplicate_of", "duplicate-group"))
expect("decide: a request already tracked -> duplicate_of the issue", route(ticket(**HOWTO), ans(kind="feature", canonical="tangency-labs/solidcraft#1"))[1], "duplicate_of")
expect("decide: the app's own interface -> repro (source check)", route(ticket(**HOWTO), ans(kind="ui"))[0], "repro")
expect("decide: injection -> flag, nothing posted", route(ticket(), ans(injection=True))[0], "flag")
expect("decide: claimed -> skip", route(ticket(working_on_it="agent x"), ans())[0], "skip")
expect("decide: the first pass never returns a run verdict", all(k.decide(k.facts(tk), a)["verdict"] in (None, *k.TEXT_VERDICTS, "fixed_since")
       for tk in (ticket(), ticket(**NO_MODEL), ticket(**IGVK)) for a in (ans(), ans(kind="crash"), ans(kind="question"), ans(kind="display"), ans(kind="other"))), True)
# round-2 fixes: the failure only in the log, a crash sent from a later version, commands with no geometry, stand-ins
TD = tempfile.mkdtemp()
os.makedirs(os.path.join(TD, "T-9301"))
open(os.path.join(TD, "T-9301", "log.txt"), "w", encoding="utf-8").write(
    "[info] Opened a design\n[error] ~/Documents/parts/9301-housing.step: invalid input: STEP file has more than 20000000 parameters\n")
LOGONLY = ticket(number=9301, has_model=False, attachments=[{"kind": "log"}], signature=None, title="it was working before", body="it was working before",
                 repro={"failing": {}, "steps": []})
fl = k.facts(LOGONLY, os.path.join(TD, "T-9301.json"))
expect("facts: the error from the saved log, path cut", (fl["error"], fl["error_from"], fl["family"]),
       ("<path>.step: invalid input: STEP file has more than 20000000 parameters", "log", "step-parameter-cap"))
expect("facts: no path, no log read", k.facts(LOGONLY)["family"], None)
expect("decide: a post family found in the log", k.decide(fl, ans())["template"], "family:step-parameter-cap")
# v5.1 (live b6): a family matches the failing command's error, not an earlier command's log lines (synthetic logs)
CMDLOG = "2026-01-01T00:00:0{}Z [info app::issue_report::ticket] command {}\n"
ERRLOG = "2026-01-01T00:00:0{}Z [error app::kernel] {}\n"
STEPERR, MESHERR = "<path>.step: invalid input: STEP file has more than 20000000 parameters", "the mesh has 99999 triangles, more than the 50000 conversion can take"


def cmd_log(n, cmd, err, rows):
    os.makedirs(os.path.join(TD, f"T-{n}"))
    open(os.path.join(TD, f"T-{n}", "log.txt"), "w", encoding="utf-8").write("".join(rows))
    return k.facts(ticket(number=n, **dict(NO_MODEL, title="Report", attachments=[{"kind": "log"}], repro={"failing": {"command": cmd, "error": err}})),
                   os.path.join(TD, f"T-{n}.json"))


f51 = cmd_log(9601, "solid.flange", "", [CMDLOG.format(1, "file.import"), ERRLOG.format(2, STEPERR), CMDLOG.format(3, "solid.flange"),
                                         ERRLOG.format(4, "Flange: the operation failed"), CMDLOG.format(5, "select.clear")])
expect("v5.1 facts: an earlier STEP import line is no family of a failing flange", (f51["family"], f51["log_family"], f51["error"]),
       (None, None, "Flange: the operation failed"))
f52 = cmd_log(9602, "file.export", "Export: collection_limit: the selection is over the export limit",
              [CMDLOG.format(1, "mesh.convert"), ERRLOG.format(2, MESHERR), CMDLOG.format(3, "file.export"), ERRLOG.format(4, "Export: collection_limit: the selection is over the export limit")])
expect("v5.1 facts: a file.export collection limit is not mesh-convert-limit", (f52["family"], f52["log_family"]), (None, None))
f53 = cmd_log(9603, "mesh.convert", "", [CMDLOG.format(1, "select.set"), CMDLOG.format(2, "mesh.convert"), ERRLOG.format(3, MESHERR), CMDLOG.format(4, "select.clear")])
expect("v5.1 facts: the failing command's own error still matches its family", (f53["family"], k.decide(f53, ans())["template"]),
       ("mesh-convert-limit", "family:mesh-convert-limit"))
CRASH41 = dict(NO_MODEL, title="Crash: SolidCraft 0.41.0 (started 2026-11-18T10:00:00Z) crashed with EXCEPTION_STACK_OVERFLOW (0xC00000FD) in solidcraft.exe+0xC04EC97 while running `solid.combine`",
               system={"app_version": "0.44.1"}, repro={"failing": {"command": "solid.combine", "error": "SolidCraft 0.41.0 crashed with EXCEPTION_STACK_OVERFLOW (0xC00000FD) in solidcraft.exe+0xC04EC97 while running `solid.combine`"}})
fc = k.facts(ticket(**CRASH41))
expect("facts: a 0.41.0 crash sent from 0.44.1 matches the 0.41 family", (fc["crash_build"], fc["family"]), ("0.41.0", "stack-overflow-0.41"))
expect("facts: a 0.44.1 crash at the same offset is not the 0.41 family",
       k.facts(ticket(**dict(CRASH41, title="Crash: SolidCraft 0.44.1 crashed in solidcraft.exe+0xC04EC97",
                             repro={"failing": {"command": "solid.combine", "error": "SolidCraft 0.44.1 crashed in solidcraft.exe+0xC04EC97"}})))["family"], None)
PLUGIN = dict(NO_MODEL, repro={"failing": {"command": "plugin.install", "error": "Install Plugin: missing field `path`"}})
expect("facts: a plugin command needs no model", k.facts(ticket(**PLUGIN))["command_needs_model"], False)
expect("facts: a parameters command naming a body does", k.facts(ticket(**dict(NO_MODEL, repro={"failing": {"command": "parameters.add", "params": {"body": "Body1"}}})))["command_needs_model"], True)
expect("decide: no design, a command with no geometry -> repro on an empty design", route(ticket(**PLUGIN), ans())[0], "repro")
expect("decide: no design, a simple body from the log -> repro stand-in", route(ticket(**NO_MODEL), ans(standin=True))[0], "repro")
expect("decide: the screenshot's error finds a post family",
       route(ticket(**dict(NO_MODEL, repro={"failing": {}})), ans(screenshot_error="/Users/x/a.step: invalid input: STEP file has more than 20000000 parameters"))[2], "family:step-parameter-cap")
SELFEX = dict(NO_MODEL, repro={"failing": {"command": "sketch.chamfer.equal_distance", "error": "invalid parameters for `sketch.chamfer.equal_distance`: fillets and chamfers work on two lines"}})
expect("decide: an input-rule family with no geometry: its message is a proposal for the quick look", route(ticket(**SELFEX), ans(**EV))[0], "repro")
expect("decide: the same refusal, a limitation the reporter wants lifted -> the quick look", route(ticket(**SELFEX), ans(kind="feature"))[0], "repro")
expect("decide: the same, but the checked issue is closed -> the repro lane tests the fix",
       route(ticket(**SELFEX), ans(kind="feature", canonical="tangency-labs/solidcraft#1", canonical_closed=True))[0], "repro")
expect("decide: the same, with an issue checked for the request -> duplicate_of", route(ticket(**SELFEX), ans(kind="feature", canonical="tangency-labs/solidcraft#1"))[:2], ("post", "duplicate_of"))
expect("answers: standin is a boolean", bool(k.validate_answers(ans(standin="yes"))), True)
expect("answers: kind is checked", bool(k.validate_answers({"kind": "bug"})), True)
expect("answers: a source needs its evidence", bool(k.validate_answers(ans(kind="question", answer_source="commands"))), True)
expect("answers: good", k.validate_answers(ans()), [])
# round-3 fixes: in-app agent calls, refusals that name only the command's own inputs (invented text)
os.makedirs(os.path.join(TD, "T-9311"))
open(os.path.join(TD, "T-9311", "log.txt"), "w", encoding="utf-8").write(
    "[info] edit.checkpoint -> 4\n[error] Move/Copy: unknown body `Body12`\n[info] edit.restore_checkpoint 4\n"
    "[info] Saved in /tmp/solidcraft-mcp-1234-abcd/part.sc\n")
AGENT = ticket(number=9311, has_model=False, attachments=[{"kind": "log"}], signature=None, title="move does not work", body="move does not work",
               repro={"failing": {}, "steps": []})
fa = k.facts(AGENT, os.path.join(TD, "T-9311.json"))
expect("facts: agent checkpoint cycles plus unknown body", fa["agent_made"], True)
expect("decide: agent-made calls -> support, no design ask", k.decide(fa, ans())["verdict"], "support")
os.makedirs(os.path.join(TD, "T-9312"))
open(os.path.join(TD, "T-9312", "log.txt"), "w", encoding="utf-8").write("[error] Move/Copy: unknown body `Body3`\n")
expect("facts: unknown body with no agent marks is no agent call",
       k.facts(dict(AGENT, number=9312), os.path.join(TD, "T-9312.json"))["agent_made"], False)
SLOTS = dict(NO_MODEL, repro={"failing": {"command": "surface.boundary", "error": "invalid input: U1 and U2 share an end that V1 does not reach; give curves that meet at corners"}})
fs = k.facts(ticket(**SLOTS))
expect("facts: an invalid-input refusal naming only input slots", (fs["error_names_only_inputs"], fs["error_names_geometry"]), (True, False))
expect("decide: input slots only, no design -> repro on an empty design", route(ticket(**SLOTS), ans())[0], "repro")
expect("facts: an invalid-input refusal naming a model face is not inputs only",
       k.facts(ticket(**dict(NO_MODEL, repro={"failing": {"command": "surface.boundary", "error": "invalid input: rail 1 misses face 4 at (1.5, 0, 2)"}})))["error_names_only_inputs"], False)

# ---- reply lints: text-only verdicts (paraphrased from public pilot replies)
ASK = H + ("Not reproduced here: flicker depends on the graphics driver, and the test runs are headless. Since 0.44 SolidCraft on Windows draws with Vulkan "
           "first. In Preferences › Graphics › Graphics API, choose Direct3D 12 and click Restart now. Does the flicker still happen with Direct3D 12?")
expect("good needs_info (display A/B)", blocks(ASK, ticket()), set())
expect("TK01: no header", blocks(ASK[len(H):], ticket()), {"TK01"})
expect("TK01: header twice", "TK01" in blocks(ASK + "\n\n" + H + "Again.", ticket()), True)
expect("TK02: reporter's first name", "TK02" in blocks(ASK.replace("Does the", "Jordan, does the"), ticket()), True)
expect("TK02: an email address", "TK02" in blocks(ASK + " Write to help@mail.example.", ticket()), True)
expect("TK02: 'example' in lower case is a word, not the name", blocks(H + "For example, a 10 mm box shows it. Does it fail there too?", ticket()), set())
expect("TK04: GPU model from the system block on a public ticket", "TK04" in blocks(ASK.replace("the graphics driver", "the driver of your UHD Graphics 750"), ticket()), True)
expect("TK04: fine when the reporter wrote the model", blocks(ASK.replace("the graphics driver", "the driver of your UHD Graphics 750"), ticket(body="It flickers on my UHD Graphics 750 every time.")), set())
expect("TK04: fine on a private ticket (the reply stays on it)", blocks(ASK.replace("the graphics driver", "the driver of your UHD Graphics 750"), ticket(visibility="private")), set())
expect("TK04: a coordinate from repro params", "TK04" in blocks(H + "The edge at (10.52, 19.48, 25) is the one that matters. Is it a tangent edge?", ticket()), True)
expect("TK45: the reporter's radius quoted back", "TK45" in blocks(H + "Fillet at 2 mm on that edge fails. Is it a tangent edge?", ticket()), True)
expect("TK45: inside a quoted error too", "TK45" in blocks(H + "Result: `the fillet of 2 mm does not fit`. Is it a tangent edge?", ticket()), True)
expect("TK45: our stand-in's number said as ours", "TK45" in blocks(H + "Our own block, fillet 2 mm: works. Is it a tangent edge?", ticket()), False)
expect("TK45: 'your radius' passes", "TK45" in blocks(H + "Fillet at your radius on that edge fails. Is it a tangent edge?", ticket()), False)
expect("TK45: another size passes", "TK45" in blocks(H + "A 0.5 mm fillet on that edge works. Is it a tangent edge?", ticket()), False)
expect("TK05: a user folder", "TK05" in blocks(ASK + r" The log is in C:\Users\jordan\AppData.", ticket()), True)
expect("TK05: a temp folder from the repro params", "TK05" in blocks(ASK + " The import came from /private/var/folders/xy/model.step.", ticket()), True)
expect("TK05: the lane's work folder", "TK05" in blocks(ASK + " See work/T-9001/replay.json.", ticket()), True)
expect("TK05: an install path is fine", blocks(H + 'Start it from a Command Prompt with "C:\\Program Files\\SolidCraft\\solidcraft.exe". Does the flicker still happen that way?', ticket()), set())
expect("TK09: thanks", "TK09" in blocks(ASK.replace("Not reproduced", "Thanks for the report. Not reproduced"), ticket()), True)
expect("TK09: apology", "TK09" in blocks(ASK.replace("Not reproduced", "Unfortunately not reproduced"), ticket()), True)
expect("TK10: two questions", "TK10" in blocks(ASK + " Which driver version is installed?", ticket()), True)
expect("TK10: a '?' inside code does not count", blocks(ASK + " The log line reads `ready?`.", ticket()), set())
expect("TK12: a titled address", "TK12" in blocks(ASK.replace("Does the", "Sehr geehrter Herr Example, does the"), ticket()), True)
expect("TK12: 'Pan the view' is English", "TK12" in blocks(H + "Pan the view with the middle button. Does the cube follow?", ticket()), False)
expect("TK14: an unverified UI path", "TK14" in blocks(ASK.replace("Preferences › Graphics › Graphics API", "Inspect › Validation"), ticket()), True)
expect("TK14: Search commands needs no entry", blocks(H + "Open it with Search commands → Validation. Does the check list a failed test?", ticket()), set())
expect("TK15: a patched draft", "TK15" in blocks(ASK + " See pull/18 — correction: pull/11242.", ticket()), True)
expect("TK16: too long for the first pass", "TK16" in blocks(H + "This sentence is filler for length. " * 50 + "Does it?", ticket()), True)
expect("TK19: the first pass claims a run", "TK19" in blocks(H + "Tested on 0.45.0: the fillet fails. Is the design the same as before?", ticket()), True)
expect("TK19: the first pass cannot post 'reproduced'", "TK19" in blocks(ASK, ticket(), "reproduced"), True)
expect("TK13: an untested workaround", "TK13" in blocks(ASK + " Workaround: use the browser version.", ticket()), True)
expect("TK13: 'I couldn't test it' is allowed", "TK13" in blocks(H + "One thing to try as a workaround (I couldn't test it): start with Direct3D 12. Does that help?", ticket()), False)
expect("TK13: 'fixed in' without the check", "TK13" in blocks(H + "This was fixed in 0.45.0. Does it start now?", ticket(), "duplicate_of"), True)
FAM = next(x for x in k.families() if x["id"] == "intel-vulkan-startup")
expect("family reply is lint-clean", blocks(H + FAM["reply"], ticket(**IGVK), "duplicate_of", log={"family": FAM["id"]}), set())
for fam in k.families():
    if fam["route"] == "post":
        expect(f"family {fam['id']} reply is lint-clean", blocks(H + fam["reply"], ticket(), fam["verdict"], log={"family": fam["id"]}), set())

DUPG = H + ("This is the same error as T-9032: `the offset is refused: how far its neighbours extend to meet it has no certified bound`. "
             "The maintainers track every report of this error there.\n\nIf yours fails in a different way than that ticket, attach the design "
             "(the .sc file) here on this ticket. Does it differ?")
expect("duplicate-group template is lint-clean", blocks(DUPG, ticket(), "duplicate_of", log={"duplicate_of": "T-9032"}), set())
# TK33: a reply names no other ticket than its duplicate_of target (or a [Tracking] ticket)
expect("TK33: the canonical in the log line is fine", "TK33" in blocks(DUPG, ticket(), "duplicate_of", log={"duplicate_of": "T-9032"}), False)
expect("TK33: the canonical in the ticket's own duplicate_of is fine", "TK33" in blocks(DUPG, ticket(duplicate_of="T-9032"), "duplicate_of"), False)
expect("TK33: another ticket than the canonical", "TK33" in blocks(DUPG + " See also T-9044.", ticket(), "duplicate_of", log={"duplicate_of": "T-9032"}), True)
expect("TK33: a canonical that is only a GitHub issue leaves T-N uncited", "TK33" in blocks(DUPG, ticket(), "duplicate_of", log={"duplicate_of": "tangency-labs/solidcraft#17890"}), True)
expect("TK33: a tickets URL", "TK33" in blocks(H + "Same as https://tickets.example.test/t/9044 here. Does it differ?", ticket(), "needs_info"), True)
expect("TK33: 'ticket #N'", "TK33" in blocks(H + "Same as ticket #9044 here. Does it differ?", ticket(), "needs_info"), True)
expect("TK33: a bare #N that is a similar ticket", "TK33" in blocks(H + "Same as #9095 here. Does it differ?", ticket(), "needs_info"), True)
expect("TK33: a bare #N is a GitHub issue otherwise", "TK33" in blocks(H + "Same error as #17890 here. Does it differ?", ticket(), "needs_info"), False)
expect("TK33: GitHub URL and owner/repo#N are fine",
       "TK33" in blocks(H + "See https://github.com/tangency-labs/solidcraft/issues/9044 and tangency-labs/solidcraft#9045. Does it differ?", ticket(), "needs_info"), False)
TRK = ticket(similar={"tickets": [{"number": 9500, "title": "[Tracking] Intel start-up crashes"}, {"number": 9501, "title": "A crash"}]})
expect("TK33: a [Tracking] ticket may be cited", "TK33" in blocks(H + "Collected in T-9500. Does it differ?", TRK, "needs_info"), False)
expect("TK33: an ordinary similar ticket may not", "TK33" in blocks(H + "Collected in T-9501. Does it differ?", TRK, "needs_info"), True)
_tr = k.TRACKING_IDS
k.TRACKING_IDS = os.path.join(tempfile.mkdtemp(), "tracking.json")
open(k.TRACKING_IDS, "w", encoding="utf-8").write('{"tickets": [9777]}')
expect("TK33: the kit-side allow list", "TK33" in blocks(H + "Collected in T-9777. Does it differ?", ticket(), "needs_info"), False)
k.TRACKING_IDS = _tr
expect("TK33: the shipped allow list holds ticket numbers", all(isinstance(n, int) for n in k.jload(k.TRACKING_IDS)["tickets"]), True)

# R013: TODO placeholder is case-sensitive (Spanish "todo" is a word)
expect("R013: Spanish todo is not a placeholder", "R013" in blocks(H + "Gracias, todo el archivo se guarda bien.", ticket(), "needs_info"), False)
expect("R013: TODO placeholder still blocks", "R013" in blocks(H + "TODO add the version.", ticket(), "needs_info"), True)

# TK03: short names the reporter typed (invented fixtures)
IDT = ticket(number=9040, title="Pocket cut fails", body="I made Core_A and a sketch Sketch2 with wall_t = 3 and RimH = 12. The Fillet1 fails on Core_A.")
IDTP = dict(IDT, visibility="private")
expect("idents: found, defaults and plain words left out", k.reporter_identifiers(IDT), ["Core_A", "RimH", "wall_t"])
expect("idents: an artifact naming a body", {r for r, _, _ in k.leaks("The reporter's Core_A body fails at the pocket.", IDT)}, {"TK03"})
expect("idents: a parameter name, any case", {r for r, _, _ in k.leaks("it breaks when WALL_T is small", IDT)}, {"TK03"})
expect("idents: camel case", {r for r, _, _ in k.leaks("a height of RimH", IDTP)}, {"TK03"})
expect("idents: app default names stay allowed (v5.7)", k.leaks("Body3 and Sketch2 with Fillet1 on Plane1", IDT), [])
expect("idents: words that only look similar", k.leaks("The reporter rounds core_b of a wall_thick; the kit's solid.fillet fails on Body3 in SolidCraft 0.45.0.", IDT), [])
expect("idents: the app's own error text stays quotable", k.leaks("blend failed: wall_t_min exceeded", dict(IDT, repro={"failing": {"error": "blend failed: wall_t_min exceeded"}})), [])
_hd = tempfile.mkdtemp()
open(os.path.join(_hd, "decision.md"), "w", encoding="utf-8").write("x")
open(os.path.join(_hd, "reply.md"), "w", encoding="utf-8").write("Core_A fails.")
expect("idents: a shared copy beside decision.md names one", {x["rule"] for x in k.shared_copy_leaks(os.path.join(_hd, "decision.md"), IDT)}, {"TK03"})
PARAMT = ticket(number=9041, title="Fillet fails", body="It fails when I round the edge.",
                repro={"failing": {"command": "solid.fillet", "params": {"wall_t": "3 mm", "RimH": "12 mm", "edges": [[1, 2, 3]]}, "error": "blend failed"}})
expect("idents: a repro param name in a public reply", "TK03" in {r for r, _, _ in k.report_detail_leaks("Lower wall_t and try again.", PARAMT)}, True)
expect("idents: ... unless the reporter wrote it in the body", "TK03" in {r for r, _, _ in k.report_detail_leaks("Lower wall_t and try again.", dict(PARAMT, body="wall_t is 3"))}, False)
expect("idents: a public reply is blocked by TK03", "TK03" in blocks(H + "Lower wall_t and try again. Does it help?", PARAMT), True)
expect("idents: a reply with no such name is clean", "TK03" in blocks(H + "Lower the wall thickness and try again. Does it help?", PARAMT), False)
expect("idents: ident_like", [k.ident_like(x) for x in ("Core_A", "wall_t", "RimH", "Pin2", "Body", "bracket", "M6", "x_", "0.45")], [True, True, True, True, False, False, False, False, False])
expect("TK01: the account is one token", "TK01" in blocks(DUPG.replace("example-account", "agent example-account"), ticket(), "duplicate_of"), True)

# ---- language
DE = ("Das sieht nach einem Darstellungsfehler der Grafikkarte aus und nicht nach einem Fehler im Modell. Bitte unter Preferences › Graphics › Graphics API "
      "auf Direct3D 12 umstellen und neu starten. Wird das Modell mit Direct3D 12 richtig dargestellt?")
EN = ("This looks like a drawing fault of the graphics card and not a fault in the model. In Preferences › Graphics › Graphics API, choose Direct3D 12 "
      "and restart. Does the model draw correctly with Direct3D 12?")
GERMAN = ticket(system={"locale": "de-DE"})
expect("TK11: German locale, no user text, English only", "TK11" in blocks(H + EN, GERMAN), True)
expect("TK11: German first, ---, English", blocks(H + DE + "\n\n---\n\n" + EN, GERMAN), set())
expect("TK11: halves swapped", "TK11" in blocks(H + EN + "\n\n---\n\n" + DE, GERMAN), True)
expect("TK11: one question per half is fine, two in a half is not", "TK10" in blocks(H + DE + " Welche Version?" + "\n\n---\n\n" + EN, GERMAN), True)
EN_ON_DE = ticket(system={"locale": "de-DE"}, body="The model draws wrong on my machine and I do not know why it is like that.")
expect("TK11: the reporter wrote English on a German UI: English only blocks", "TK11" in blocks(H + EN, EN_ON_DE), True)
expect("TK11: the reporter wrote English on a German UI: German, ---, English", blocks(H + DE + "\n\n---\n\n" + EN, EN_ON_DE), set())
expect("facts: English words on an English UI stay English", k.facts(ticket(body="The fillet fails on this edge and I can not see why it does that.", system={"locale": "en-US"}))["language"], "en")
expect("TK11: --language overrides", "TK11" in blocks(H + EN, ticket(), language="fr"), True)
ZH = "这看起来是显卡的绘制问题，而不是模型的问题。请在 Preferences › Graphics › Graphics API 中选择 Direct3D 12 并重新启动。使用 Direct3D 12 时模型显示正确吗？"
expect("TK11: Chinese first", blocks(H + ZH + "\n\n---\n\n" + EN, ticket(system={"locale": "zh-CN"})), set())
expect("TK12: Polish formal address", "TK12" in blocks(H + "Jaki efekt chce Pan uzyskać w tym szkicu i na tej krawędzi, czy to jest to?" + "\n\n---\n\n" + "What result do you want in this sketch?",
                                                     ticket(system={"locale": "pl-PL"})), True)

# ---- reply lints: reproductions (the repro lane)
REPRO = json.load(open(os.path.join(FIX, "T-9002.json"), encoding="utf-8"))
LOG = {"t": "2026-11-20T00:00Z", "lane": "sonnet-r1", "ticket": 9002, "app": "solidcraft", "private": False, "verdict": "reproduced", "min_ops": 5, "of_ops": 5,
       "build": "0.45.0", "posted": False, "minutes": 14, "difficulty": "medium", "priority": "P1", "signature": REPRO["signature"], "error": REPRO["error"], "ops_file": "repros/T-9002.json",
       "refusal_site": "crates/app/src/fillet.rs:120, deliberate no, the guard misses a tangent chain", "similar_opened": "T-9095 another fillet, unanswered"}
GOOD = H + """Tested on 0.45.0 and 0.44.1, headless: reproduced from scratch.

Minimal operations:
1. New sketch on XY: line l1 from (7, 0) to (10, 0).
2. Offset l1 by 1 mm (l2).
3. Line l3 from l2's start to l1's start.
4. Vertical constraint on l3.
5. Drag l3 sideways by 2 mm.

Result: `sketch.drag: reached 0 of the asked move` although the sketch still has 3 degrees of freedom.

What decides it:
- No vertical constraint: the drag works.
- l2 drawn by hand with a parallel constraint: the drag works."""
R = dict(by="repro", log=LOG, repro=REPRO, repro_exists=True, newest="0.45.0")
expect("good reproduction", blocks(GOOD, ticket(number=9002), "reproduced", **R), set())
expect("TK06: no version", "TK06" in blocks(GOOD.replace("Tested on 0.45.0 and 0.44.1, headless", "Tested headless"), ticket(), "reproduced", **R), True)
expect("TK06: only an older build", "TK06" in blocks(GOOD.replace("0.45.0 and 0.44.1", "0.44.1"), ticket(), "reproduced", **R), True)
expect("TK06: an rc older than the release", "TK06" in blocks(GOOD.replace("0.45.0 and 0.44.1", "0.45.0-rc.4"), ticket(), "reproduced", **R), True)
expect("TK06: a version in parentheses is not 'tested on'", "TK06" in blocks(GOOD.replace("Tested on 0.45.0 and 0.44.1, headless", "Tested headless (0.45.0)"), ticket(), "reproduced", **R), True)
expect("TK07: no operations list", "TK07" in blocks(GOOD.replace("Minimal operations:", "Steps I used were"), ticket(), "reproduced", **R), True)
expect("TK07: a header without the numbered list", "TK07" in blocks(GOOD.replace("1. New", "- New"), ticket(), "reproduced", **R), True)
expect("TK08: no Result line", "TK08" in blocks(GOOD.replace("Result: ", "It gives "), ticket(), "reproduced", **R), True)
expect("TK08: the error is paraphrased", "TK08" in blocks(GOOD.replace("`sketch.drag: reached 0 of the asked move`", "the line does not move"), ticket(), "reproduced", **R), True)
expect("TK08: no signature anywhere", "TK08" in blocks(GOOD, ticket(), "reproduced", by="repro", log=dict(LOG, signature=""), repro=dict(REPRO, signature=""), repro_exists=True), True)
expect("TK13: reproduced without a repro file", "TK13" in blocks(GOOD, ticket(), "reproduced", by="repro", log=LOG, repro=None, repro_exists=False), True)
expect("TK13: a duplicate that says 'reproduced' needs the file too",
       "TK13" in blocks(H + "Tested on 0.45.0 with the attached design: reproduced, and it is the same failure as T-202.", ticket(), "duplicate_of", by="repro", repro_exists=False), True)
expect("TK13: 'Not reproduced here' is not a reproduction claim",
       blocks(H + "Not reproduced here: it needs the desktop app, and the test runs are headless. Does it still fail with a design open?", ticket(), "not_reproduced", by="repro", repro_exists=False), set())
WA = GOOD + "\n\nUntil it's fixed, drag l1 itself: the offset follows."
expect("TK13: a workaround with no passing run", "TK13" in blocks(WA, ticket(), "reproduced", **R), True)
expect("TK13: workaround_tested in the log line", blocks(WA, ticket(), "reproduced", **dict(R, log=dict(LOG, workaround_tested=True))), set())
expect("TK13: 'no workaround yet' is a statement, not a workaround",
       blocks(GOOD + "\n\nNo workaround yet.", ticket(), "reproduced", **dict(R, log=dict(LOG, rebuild_tried="Hole redone as sketch circle + Extrude Cut: fails"))), set())
expect("TK36: 'no workaround' without rebuild_tried", "TK36" in blocks(GOOD + "\n\nNo workaround yet.", ticket(), "reproduced", **R), True)
expect("TK13: 'is not a workaround' says there is none", blocks(GOOD + "\n\nA smaller drag is not a workaround: it fails the same way.", ticket(), "reproduced", **R), set())
NOISS = GOOD + "\n\nNo existing ticket or issue covers this."
expect("TK23: 'no issue covers this' without a recorded search", "TK23" in blocks(NOISS, ticket(), "reproduced", **R), True)
expect("TK23: with the search in the log line", blocks(NOISS, ticket(), "reproduced", **dict(R, log=dict(LOG, issue_search="\"reached 0 drag\": 0 results"))), set())
expect("TK23: the feature template's 'I found no GitHub issue' too",
       "TK23" in blocks(H + "Feature request. In 0.45.0 there is no such key, and I found no GitHub issue for it.", ticket(), "feature"), True)
SRC = H + """Tested on 0.45.0 by reading the source (no macOS machine here): reproduced in the code.

Minimal operations:
1. On macOS, open the File menu.

Result: the shortcut column shows `Ctrl+Shift+S`; the menu passes the raw key text and skips the macOS label helper."""
SRCLOG = dict(LOG, build="source at 0.45.0", min_ops=0, of_ops=0, ops_file=None, signature="ui: File menu shortcut labels on macOS", error="")
expect("TK13: reproduced from the source needs no repro file", blocks(SRC, ticket(), "reproduced", by="repro", log=SRCLOG, repro=None, repro_exists=False, newest="0.45.0"), set())
expect("log: reproduced from the source needs no ops_file", k.lint_log_row(SRCLOG), [])
expect("log: a replay still does", bool(k.lint_log_row(dict(LOG, ops_file=None))), True)
FIXED = H + "Tested on 0.45.0 and 0.44.1 with your sketch: 0.44.1 trims the whole line, 0.45.0 stops at the touch point. So this is fixed in 0.45.0."
expect("TK13: fixed_since with the check recorded", blocks(FIXED, ticket(), "fixed_since", by="repro", log={"fix_checked": "0.44.1 fails, 0.45.0 passes, same script", "similar_opened": "T-9095 unanswered"}), set())
expect("TK13: fixed_since without it", "TK13" in blocks(FIXED, ticket(), "fixed_since", by="repro"), True)

# ---- repro file
expect("repro: good fixture", k.lint_repro(REPRO), [])
expect("repro: fails_at out of range", bool(k.lint_repro(dict(REPRO, fails_at=9))), True)
expect("repro: no ops", bool(k.lint_repro(dict(REPRO, ops=[]))), True)
expect("repro: of_ops missing", bool(k.lint_repro({x: y for x, y in REPRO.items() if x != "of_ops"})), True)
expect("repro: build without a version", bool(k.lint_repro(dict(REPRO, build="newest"))), True)
expect("repro: an op without cmd", bool(k.lint_repro(dict(REPRO, ops=[{"params": {}}], fails_at=0))), True)
expect("repro: a UI label is not a command id (warn only)", [x["severity"] for x in k.lint_repro(dict(REPRO, ops=[{"cmd": "Move/Copy", "params": {}}], fails_at=0))], ["warn"])
expect("repro: a local path inside", bool(k.lint_repro(dict(REPRO, note=r"from C:\Users\jordan\Desktop\part.sc"))), True)
PRIV = ticket(number=9002, visibility="private", body="My gearbox housing for the new pump project fails when I round the inner pocket edge.")
expect("repro: private ticket, design data in params", bool(k.lint_repro(dict(REPRO, **{"from": "replay"}), PRIV)), True)
expect("repro: private ticket, a generic rebuild keeps full params", k.lint_repro(dict(REPRO, **{"from": "rebuild"}), PRIV), [])
expect("repro: private ticket, params 'private' and scalars",
       k.lint_repro(dict(REPRO, ops=[{"cmd": "timeline.add", "params": "private"}, {"cmd": "solid.fillet", "params": {"radius": "2 mm", "edges_count": 1}}], fails_at=1), PRIV), [])
expect("repro: private text copied into a note", {x["rule"] for x in k.lint_repro(dict(REPRO, **{"from": "rebuild", "note": "gearbox housing for the new pump project fails when rounding"}), PRIV)}, {"TK03"})
expect("repro: the design's file name", {x["rule"] for x in k.lint_repro(dict(REPRO, **{"from": "rebuild", "note": "from bracket-rev7"}), PRIV)}, {"TK03"})
expect("repro: wrong ticket number", bool(k.lint_repro(REPRO, ticket(number=7))), True)
bad = os.path.join(tempfile.mkdtemp(), "T-1.json")
open(bad, "wb").write('{"ticket": 1, "signature": "a — b"}'.encode("cp1252"))
expect("repro: a cp1252 file is refused", k.load_repro(bad)[2][0]["rule"], "TK20")
PRIVAUTO = ticket(number=9002, visibility="private", **AUTO)
APP_ERR = "SMLib fillet: operation: the blend failed (status 1001): the fillet body is not built: Fillet Corner Error: Unable to Make Topology"
expect("repro: a private ticket's own app error may be quoted verbatim (TK08 needs it)", k.lint_repro(dict(REPRO, error=APP_ERR, **{"from": "rebuild"}), PRIVAUTO), [])
OWN = APP_BODY.format(prompt="What were you trying to do?\n", own="I wanted to round the top edge of the pump bracket every time.")
expect("repro: the reporter's own words on a private ticket still block",
       {x["rule"] for x in k.lint_repro(dict(REPRO, **{"from": "rebuild", "note": "round the top edge of the pump bracket every time"}),
                                       ticket(number=9002, visibility="private", **dict(AUTO, body=OWN)))}, {"TK03"})
expect("repro: a local path from the ticket's error", "TK05" in {x["rule"] for x in k.lint_repro(dict(REPRO, error="D:\\Work files\\pump-housing.prt: can't open"), ticket(number=9002, repro=PATHERR))}, True)
expect("reply: a local path from the ticket's error", "TK05" in blocks(H + "The file `D:\\Work files\\pump-housing.prt` is a part file from another program. Can you export a STEP?", ticket(repro=PATHERR)), True)
expect("artifact: example text naming the reporter", {r for r, _, _ in k.leaks("Jordan's design fails at the pocket.", PRIV)}, {"TK02"})
expect("artifact: own-words summary of a private ticket is clean", k.leaks("The reporter rounds one pocket edge; the blend fails with status 1001.", PRIV), [])
expect("artifact: public ticket text may be quoted", k.leaks("fails when I round the inner pocket edge of my gearbox housing for the new pump", dict(PRIV, visibility="public")), [])
expect("idents: a repro file for a rebuild may use them", "TK03" in {x["rule"] for x in k.lint_repro(dict(REPRO, error="x", **{"from": "rebuild"}, note="Core_A"), IDTP)}, False)
expect("idents: a repro file of the replay kind may not", "TK03" in {x["rule"] for x in k.lint_repro(dict(REPRO, error="x", note="Core_A", **{"from": "replay"}), IDTP)}, True)

# ---- log line
expect("log: good", k.lint_log_row(LOG), [])
expect("log: feature_request is spelled feature", bool(k.lint_log_row(dict(LOG, verdict="feature_request"))), True)
expect("log: reproduced without min_ops", bool(k.lint_log_row(dict(LOG, min_ops=None))), True)
expect("log: duplicate without its canonical", bool(k.lint_log_row(dict(LOG, verdict="duplicate_of"))), True)
expect("log: difficulty 'unknown'", bool(k.lint_log_row(dict(LOG, difficulty="unknown"))), True)
expect("log: priority 'P5'", bool(k.lint_log_row(dict(LOG, priority="P5"))), True)
expect("log: ops_file that does not exist", bool(k.lint_log_row(LOG, repros_dir=tempfile.mkdtemp())), True)
expect("log: ops_file present", k.lint_log_row(LOG, repros_dir=FIX), [])

# ---- stats, hold-out, score
GOLD = [dict(LOG, ticket=n, verdict=v, minutes=m, min_ops=o, of_ops=o, error=e) for n, v, m, o, e in (
    (1, "reproduced", 20, 3, "SMLib fillet: operation: the blend failed (status 1001): Fillet Corner Error"), (2, "needs_info", 9, None, ""),
    (3, "support", 10, None, ""), (4, "duplicate_of", 6, None, ""), (5, "feature_request", 8, None, ""), (6, "fixed_since", 10, None, ""),
    (7, "reproduced", 30, 1, "invalid input: no mass"), (8, "needs_info", 9, None, ""))]
st = k.stats(GOLD)
expect("stats: verdict mix", (st["verdicts"]["reproduced"]["n"], st["verdicts"]["feature"]["n"], st["verdicts"]["reproduced"]["mean_min"]), (2, 1, 25))
expect("holdout: deterministic, stratified, the right size", (k.holdout(GOLD, 4, ()), len(k.holdout(GOLD, 4, ()))), (k.holdout(list(reversed(GOLD)), 4, ()), 4))
expect("holdout: worked examples never held out", set(k.holdout([dict(LOG, ticket=n, verdict="support") for n in k.WORKED_EXAMPLES + (1, 2)], 2)), {1, 2})
CAND = [{"ticket": 1, "verdict": "reproduced", "route": "repro", "min_ops": 4, "error": "x: Fillet Corner Error", "minutes": 6, "cost_usd": 0.4, "lint_blocks_first_submit": 0},
        {"ticket": 2, "verdict": "needs_info", "route": "text", "minutes": 2, "cost_usd": 0.02, "lint_blocks_first_submit": 1},
        {"ticket": 3, "verdict": "needs_info", "route": "text", "minutes": 2, "cost_usd": 0.02, "lint_blocks_first_submit": 0},
        {"ticket": 5, "verdict": "feature", "route": "text"}, {"ticket": 6, "verdict": "duplicate_of", "route": "text"},
        {"ticket": 7, "verdict": "support", "route": "text"}, {"ticket": 8, "verdict": "reproduced", "route": "repro"}]
sc = k.score(GOLD, CAND)
expect("score: strict and lenient agreement", (sc["answered"], sc["verdict_strict"], sc["verdict_lenient"]), (7, round(3 / 7, 3), round(4 / 7, 3)))
expect("score: route errors", (sc["false_text"], sc["false_handoff"], sc["false_reproduced"]), (2, 1, 1))
expect("score: min-ops within one, error core", (sc["min_ops_pairs"], sc["min_ops_match"], sc["min_ops_exact"], sc["error_core_match"]), (1, 1.0, 0.0, 1.0))
expect("score: lint-clean share and cost", (sc["lint_clean_first_submit"], sc["cost_usd_total"]), (round(2 / 3, 3), 0.44))
expect("score: only the hold-out when asked", k.score(GOLD, CAND, [2, 3])["answered"], 2)

GOLD_RC = [dict(LOG, ticket=21, verdict="reproduced", build="0.45.0-rc.4"), dict(LOG, ticket=22, verdict="reproduced", build="0.45.0 + 0.44.1")]
CAND_RC = [{"ticket": 21, "verdict": "fixed_since", "route": "repro", "failed_on": ["0.44.1", "0.45.0-rc.4"]},
           {"ticket": 22, "verdict": "fixed_since", "route": "repro", "failed_on": ["0.44.1"]}]
sr = k.score(GOLD_RC, CAND_RC)
expect("score: fixed_since that failed on the gold's build is lenient agreement", (sr["verdict_strict"], sr["verdict_lenient"]), (0.0, 0.5))
HAND = [{"ticket": 1, "verdict": "reproduced", "route": "repro"}, {"ticket": 1, "verdict": None, "route": "repro"}]
expect("score: a hand-off line never replaces the repro lane's line", k.score(GOLD, HAND)["verdict_strict"], 1.0)
CL = {"ticket": 5, "verdict": "needs_info", "route": "text", "priority": "P1", "priority_why": "a fillet bug", "minutes": 3}
expect("cand: good line", k.lint_cand_row(CL), [])
expect("cand: no shared-log fields needed", any("`t`" in x["message"] for x in k.lint_cand_row(CL)), False)
expect("cand: a hand-off line with no verdict", bool(k.lint_cand_row(dict(CL, verdict=None, route="repro"))), True)
expect("cand: fixed_since needs failed_on", bool([x for x in k.lint_cand_row(dict(CL, verdict="fixed_since", route="repro")) if x["severity"] == "block"]), True)
expect("cand: started and finished stand in for minutes", k.lint_cand_row(dict({x: y for x, y in CL.items() if x != "minutes"}, started="2026-11-20T10:00Z", finished="2026-11-20T10:04Z")), [])
expect("cand: finished before started", bool(k.lint_cand_row(dict(CL, started="2026-11-20T10:55:00Z", finished="2026-11-20T10:12:17Z"))), True)
expect("cand: negative minutes", bool(k.lint_cand_row(dict(CL, minutes=-42.7))), True)

# ---- priority class (round 3): P2/P3 only for features and drawing sheets; n/a only for support or injection
PC = dict(CL, ticket=9401, verdict="needs_info", priority="P2", priority_why="wrong result")
expect("priority: P2 on a needs_info failure", bool(k.lint_cand_row(PC)), True)
expect("priority: P2 on a reproduced failure (shared log)", bool(k.lint_log_row(dict(LOG, ticket=9402, priority="P2"))), True)
expect("priority: P2 on a feature", k.lint_cand_row(dict(PC, verdict="feature")), [])
expect("priority: P3 on a duplicate of a feature request", k.lint_cand_row(dict(PC, verdict="duplicate_of", kind="feature", priority="P3")), [])
expect("priority: P2 on a duplicate bug", bool(k.lint_cand_row(dict(PC, verdict="duplicate_of"))), True)
expect("priority: P2 on a drawing-sheet command", k.lint_cand_row(dict(PC, failing_command="drawing.view_edit")), [])
expect("priority: P2 when the app error names a drawing view", k.lint_cand_row(dict(PC, error="drawing view 2: a projected edge has zero length")), [])
expect("priority: 'draws wrong on screen' is no drawing", bool(k.lint_cand_row(dict(PC, error="the viewport draws the body inside out"))), True)
expect("priority: n/a on support", k.lint_cand_row(dict(PC, verdict="support", priority="n/a")), [])
expect("priority: n/a on needs_info", bool(k.lint_cand_row(dict(PC, priority="n/a"))), True)
expect("priority: n/a on an injection flag", k.lint_cand_row(dict(PC, priority="n/a", injection=True)), [])
expect("priority: P1 on needs_info", k.lint_cand_row(dict(PC, priority="P1")), [])

# ---- round 4: blend row (TK24), regression P0 (TK25), imported bad body (TK26), new families, score fixes
BL = dict(CL, ticket=9501, verdict="support", priority="n/a", error="not supported yet: the fillet is larger than the faces beside its edges allow")
expect("TK24: a refused fillet answered support is still P0", "TK24" in {x["rule"] for x in k.lint_cand_row(BL)}, True)
expect("TK24: P0 passes", k.lint_cand_row(dict(BL, priority="P0")), [])
expect("TK24: a loft's status 1001 is no blend", k.lint_cand_row(dict(BL, priority="n/a", error="SMLib loft: SMLib failed (status 1001) next to a fillet")), [])
expect("TK24: needs_info is left to the reader", "TK24" in {x["rule"] for x in k.lint_cand_row(dict(BL, verdict="needs_info", priority="P1"))}, False)
expect("TK24: shared log line by failing_command", "TK24" in {x["rule"] for x in k.lint_log_row(dict(LOG, priority="P1", failing_command="solid.chamfer"))}, True)
REG = GOOD + "\n\nOn 0.45.0 the design's history does not rebuild as saved: a plane's face reference no longer exists as it was picked."
expect("TK25: a newest-build rebuild loss kept at P1", "TK25" in blocks(REG, ticket(number=9002), "reproduced", **R), True)
expect("TK25: P0 passes", "TK25" in blocks(REG, ticket(number=9002), "reproduced", **dict(R, log=dict(LOG, priority="P0"))), False)
expect("TK25: failing on every build tried, none passing, is an old bug (b9 1137)", "TK25" in blocks(REG, ticket(number=9002), "reproduced",
       **dict(R, log=dict(LOG, failed_on=["0.46.1", "0.45.0", "0.43.0"], passed_on=[]))), False)
expect("TK25: a build that passed keeps the block", "TK25" in blocks(REG, ticket(number=9002), "reproduced",
       **dict(R, log=dict(LOG, failed_on=["0.46.1", "0.45.0"], passed_on=["0.44.1"]))), True)
IMP = GOOD + "\n\nThe imported part already carries these failures: the import warns it needs repair before it can be modelled."
expect("TK26: imported body that fails the check, no #17689", "TK26" in blocks(IMP, ticket(number=9002), "reproduced", **R), True)
expect("TK26: citing #17689 passes", "TK26" in blocks(IMP + " Tracked at https://github.com/tangency-labs/solidcraft/issues/17689.", ticket(number=9002), "reproduced", **R), False)
expect("TK02: a 3-letter handle inside 'other' is no name", blocks(H + "The other edge fails the same way. Does the first edge work alone?",
       ticket(reporter={"name": "oth", "email": ""})), set())
expect("TK02: the handle as a word still blocks", "TK02" in blocks(H + "oth, does the first edge work alone?", ticket(reporter={"name": "oth", "email": ""})), True)
STALE = dict(NO_MODEL, title="Crash report", system={"version": "0.43.0"},
             repro={"failing": {"command": "unknown", "error": "SolidCraft 0.18.2 (started 2026-10-21T09:29:06Z) ended without a clean exit between commands"}})
expect("family: a crash record older than the sending build -> #17890", route(ticket(**STALE), ans(kind="crash")), ("post", "duplicate_of", "family:stale-unclean-exit"))
expect("family: the same build's unclean exit is no stale record",
       route(ticket(**dict(STALE, system={"version": "0.18.2"})), ans(kind="crash"))[2], "needs-info-crash")
PERM = dict(NO_MODEL, repro={"failing": {"command": "unknown", "error": "Save As: <path>.sc: Permission denied (os error 13)"}})
expect("family: os error 13 -> support", route(ticket(**PERM), ans()), ("post", "support", "family:os-permission-denied"))
LOFT = dict(NO_MODEL, repro={"failing": {"command": "solid.loft", "error": "SMLib loft: SMLib failed (status 1001)"}})
expect("family: loft 1001 goes to a stand-in, not the design ask", (k.facts(ticket(**LOFT))["family"], route(ticket(**LOFT), ans())[0]), ("loft-1001", "repro"))
UNK = dict(NO_MODEL, repro={"failing": {"command": "unknown", "error": "Describe Command: unknown command `sketch.polygon` (did you mean `sketch.constraint.polygon`?)"}})
expect("family: unknown command with a suggestion is queued, also as a question", route(ticket(**UNK), ans(kind="question", answer_source="commands", answer_evidence="x"))[0], "repro")
RIM = dict(NO_MODEL, repro={"failing": {"command": "solid.fillet", "params": {"radius": "2 mm", "edges": [[25, 0, 60], [0, 25, 60], [-25, 0, 60.000001]]},
                                        "error": "SMLib fillet: operation: the blend failed (status 1001)"}})
expect("facts: blend edge points on one plane", k.facts(ticket(**RIM))["edge_points_plane"], "z=60")
expect("decide: no design, coplanar blend edges -> stand-in", route(ticket(**RIM), ans())[0], "repro")
GNR = [dict(LOG, ticket=31, verdict="not_reproduced", build="0.45.0"), dict(LOG, ticket=32, verdict="support", build="0.45.0", min_ops=2),
       dict(LOG, ticket=33, verdict="support", build="0.45.0", min_ops=None, of_ops=None)]
CNR = [{"ticket": 31, "verdict": "fixed_since", "route": "repro", "failed_on": ["0.44.1"]}, {"ticket": 32, "verdict": "support", "route": "repro"},
       {"ticket": 33, "verdict": "support", "route": "repro"}]
sn = k.score(GNR, CNR)
expect("score: fixed_since vs a gold not_reproduced with a failing older build is lenient agreement", sn["verdict_lenient"], 1.0)
expect("score: a gold support settled by a run is no false hand-off", sn["false_handoff"], 1)

# ---- round 5: second case is no duplicate (TK27), font rebuild loss (TK28, TK25), over-cap display, tracked feature score
SEC = GOOD + "\n\nSame error as tangency-labs/solidcore#3315, a second case: there an extrude cut, here a revolve."
DUPLOG = dict(LOG, verdict="duplicate_of", duplicate_of="tangency-labs/solidcore#3315")
expect("TK27: duplicate_of that calls itself a second case", "TK27" in blocks(SEC, ticket(number=9002), "duplicate_of", **dict(R, log=DUPLOG)), True)
expect("TK27: reproduced may say it", "TK27" in blocks(SEC, ticket(number=9002), "reproduced", **R), False)
FONT = GOOD + "\n\nOn 0.45.0 the design does not rebuild: every extrude fails with \"unknown complete source profile in Sketch1\"."
expect("TK28: text profile lost, no font named", "TK28" in blocks(FONT, ticket(number=9002), "reproduced", **R), True)
FONT2 = FONT + " The text sketch's font is not installed on this machine, so 0.45.0 refuses it; 0.44.1 keeps the saved curves."
expect("TK28: font named passes", "TK28" in blocks(FONT2, ticket(number=9002), "reproduced", **R), False)
expect("TK25: a rebuild loss from a font not installed here is no regression", "TK25" in blocks(FONT2, ticket(number=9002), "reproduced", **R), False)
BIG = dict(attachments=[{"kind": "design", "name": "big.sc", "size": 35_000_000}, {"kind": "screenshot", "name": "s.png", "size": 9000}])
expect("facts: design over the download cap", (k.facts(ticket(**BIG))["design_over_cap"], k.facts(ticket())["design_over_cap"]), (True, False))
expect("decide: display with an over-cap design and no graphics fault -> repro", route(ticket(signature=None, repro={"failing": {}}, **BIG), ans(kind="display"))[0], "repro")
expect("decide: display with a design in the cap -> repro", route(ticket(signature=None, repro={"failing": {}}), ans(kind="display"))[0], "repro")
sf = k.score([dict(LOG, ticket=41, verdict="feature", build="none", min_ops=0), dict(LOG, ticket=42, verdict="duplicate_of", build="none", min_ops=0)],
             [{"ticket": 41, "verdict": "duplicate_of", "route": "text", "kind": "feature"}, {"ticket": 42, "verdict": "feature", "route": "text"}])
expect("score: a tracked feature posted as duplicate_of (kind feature) is lenient agreement, not the reverse", sf["verdict_lenient"], 0.5)
LD = tempfile.mkdtemp()
open(os.path.join(LD, "T-1.log.json"), "w", encoding="utf-8").write(json.dumps(dict(LOG, ticket=1), indent=1))
expect("lint-log: a pretty-printed .log.json is one document", k.main(["lint-log", LD]) in (0, 1), True)
expect("decide: a bare number is a friendly error", k.main(["decide", "388", "--answers", "x.json"]), 2)

RD = tempfile.mkdtemp()
for d in ("inputs", "queue", "assign", "out/haiku-t1", "out/sonnet-r1"):
    os.makedirs(os.path.join(RD, d))
open(os.path.join(RD, "inputs", "READY"), "w").close()
open(os.path.join(RD, "assign", "haiku-t1.txt"), "w").write("9101\n9102\n9103\n")
open(os.path.join(RD, "assign", "sonnet-r1.txt"), "w").write("9102\n")
open(os.path.join(RD, "queue", "T-9102.json"), "w").write("{}")
open(os.path.join(RD, "queue", "T-9103.json"), "w").write("{}")
open(os.path.join(RD, "out", "haiku-t1", "T-9101.log.json"), "w").write("{}")
rs = k.round_status(RD)
expect("status: queue not yet assigned", (rs["ready"], rs["queue"]["files"], rs["queue"]["not_assigned"]), (True, 2, [9103]))
expect("status: a lane's open tickets", (rs["lanes"]["haiku-t1"]["logs"], rs["lanes"]["haiku-t1"]["open"], rs["lanes"]["sonnet-r1"]["open"]), (1, [], [9102]))
expect("status: last output and stalled", (rs["lanes"]["haiku-t1"]["last_output"] is not None, rs["lanes"]["sonnet-r1"]["stalled"]), (True, False))
open(os.path.join(RD, "assign", "sonnet-r1.txt"), "a").write("redo T-9102: TK21 reproduced needs signature\nT-9103\n")
expect("status: a redo line counts its ticket once, never the rule number in the reason", k.round_status(RD)["lanes"]["sonnet-r1"]["assigned"], 2)

# ---- round 6: export-only design, a parameter the UI fills, an option named in the error, UI answers from a doc,
# a family's Intel word in the system block, a request with no error and an issue link, of_ops in gold_route
STEPD = dict(attachments=[{"kind": "design", "filename": "part.step", "contentType": "model/step", "size": 9000}])
EXT = {"failing": {"command": "solid.extrude", "params": {"distance": "-20 mm"}, "error": "this cut cannot be kept in the flat pattern: unfold first"}}
expect("facts: a STEP design is an export", (k.facts(ticket(repro=EXT, **STEPD))["design_is_export"], k.facts(ticket())["design_is_export"]), (True, False))
expect("facts: an import of a STEP keeps it", k.facts(ticket(repro={"failing": {"command": "file.import", "error": "x"}}, **STEPD))["design_is_export"], False)
expect("decide: a feature failing on an export-only design -> design ask", route(ticket(repro=EXT, signature=None, **STEPD), ans(answer_source="error_text", answer_evidence="unfold first"))[2], "needs-info-design")
expect("decide: export-only, but the lane holds a doc line -> the quick look", route(ticket(repro=EXT, signature=None, **STEPD), ans(answer_source="guide", answer_evidence="Sheet metal: unfold before a cut"))[0], "repro")
CKP = {"failing": {"command": None, "error": "Restore Checkpoint: `checkpoint` must be an id from edit.checkpoint"}}
expect("decide: a refusal naming a UI-filled parameter -> repro, not support",
       route(ticket(repro=CKP, signature=None, has_model=False, attachments=[]), ans(answer_source="error_text", answer_evidence="must be an id"))[0], "repro")
TAN = {"failing": {"command": "solid.fillet", "params": {"edges": [[1.0, 2.0, 3.0]], "radius": "0.4", "tangent_chain": False},
                   "error": "blend failed (status 1001): a picked edge continues tangentially at (15.000, 0.000, 13.000); with tangent_chain: true it is blended as one"}}
expect("decide: the error names the unticked option -> support", route(ticket(repro=TAN, signature=None, has_model=False, attachments=[]), ans())[1], "support")
UIDOC = dict(kind="ui", answer_source="prefs_doc", answer_evidence="Sketch page: Show the cursor's coordinates")
expect("decide: a UI how-to with a Preferences doc line -> the quick look checks it covers the case",
       route(ticket(repro={"failing": {}}, signature=None, has_model=False, attachments=[]), ans(**UIDOC))[:2], ("repro", None))
expect("decide: the same with an open issue checked for the uncovered case -> duplicate_of",
       route(ticket(repro={"failing": {}}, signature=None, has_model=False, attachments=[]), ans(canonical="tangency-labs/solidcraft#1", **UIDOC))[:2], ("post", "duplicate_of"))
expect("decide: a UI report with no source still goes to the source check",
       route(ticket(repro={"failing": {}}, signature=None, has_model=False, attachments=[]), ans(kind="ui"))[0], "repro")
SAFE = dict(repro={"failing": {}}, signature=None, has_model=False, attachments=[], title="Restart does not restart",
            system={"version": "0.44.1", "renderer": "Direct3D 12, Intel(R) UHD Graphics 620", "os": "Windows 11"})
expect("decide: screenshot error + Intel only in the system block -> family post",
       route(ticket(**SAFE), ans(kind="display", screenshot_error="Started in safe graphics mode"))[2], "family:intel-safe-graphics")
expect("decide: no error, the reporter's open issue for the request -> duplicate_of",
       route(ticket(repro={"failing": {}}, signature=None, has_model=False, attachments=[]), ans(canonical="https://github.com/tangency-labs/solidcraft/issues/1"))[1], "duplicate_of")
expect("score: a gold that ran the design (of_ops) needed a run", k.gold_route(dict(LOG, verdict="needs_info", min_ops=None, of_ops=12, build="0.45.0")), "repro")
expect("score: of_ops without a version build stays text", k.gold_route(dict(LOG, verdict="needs_info", min_ops=None, of_ops=12, build="none")), "text")

# ---- v2: the search flag that does not exist (TK23), no gold in prep notes (TK29), the one-page docs
LOGS = dict(LOG, verdict="feature", priority="P2", issue_search='gh search issues --repo tangency-labs/solidcraft "emboss cylinder" --state all: 0 results')
expect("TK23: a logged search with --state all errored", "TK23" in {x["rule"] for x in k.lint_log_row(LOGS)}, True)
expect("TK23: the same search with no --state", "TK23" in {x["rule"] for x in k.lint_log_row(dict(LOGS, issue_search='"emboss cylinder": 0 results'))}, False)
expect("TK29: prep notes naming a ticket's priority or verdict", len(k.lint_prep("- Fetched 40 tickets read-only.\n- Gold: T-9101 P0 (a crash).\n- 9102: a judgement call, support or feature.\n")), 2)
expect("TK29: prep notes that say what was fetched, stripped and swapped",
       k.lint_prep("- T-9101's design is over the cap: left out.\n- Stripped 3 comments dated after the pilot on 9102.\n- P0-P3 and their reasons are in gold-priority.jsonl.\n"), [])
import re  # noqa: E402
MAIN = {p: open(os.path.join(ROOT, "docs", p), encoding="utf-8").read() for p in ("tickets-haiku.md", "tickets-sonnet-repro.md")}
REFS = {p: open(os.path.join(ROOT, "docs", p), encoding="utf-8").read() for p in ("tickets-ref-fields.md", "tickets-ref-families.md", "tickets-ref-ui.md", "tickets-ref-commands.md")}
expect("docs: each main doc is one page (about 8 KB; never the 33 KB of v1)", [p for p, x in MAIN.items() if len(x.encode("utf-8")) > 12000], [])
expect("docs: every ticket quoted in the instructions is in WORKED_EXAMPLES",
       sorted({int(n) for x in list(MAIN.values()) + list(REFS.values()) for n in re.findall(r"\bT-(\d{3})\b", x)} - set(k.WORKED_EXAMPLES)), [])
expect("docs: nobody is told to search with --state all", [p for p, x in {**MAIN, **REFS}.items() if re.search(r"--state[ =]+all", x)], [])
expect("docs: every relative link in the tickets docs resolves", sorted({(p, m) for p, x in {**MAIN, **REFS}.items() for m in re.findall(r"\]\(([\w.-]+\.md)(?:#[\w-]*)?\)", x)
       if not os.path.exists(os.path.join(ROOT, "docs", m))}), [])

# ---- v3 (live batch 1): the family fixed_since post, a second failure in the log, the priority floor, the posting account, the gate
V3D = k.decide(fc, ans(kind="crash"))
expect("v3 decide: a fixed_since family posts with its priority and the log fields the lints read",
       (V3D["route"], V3D["verdict"], V3D["priority"], V3D["log"]), ("post", "fixed_since", "P0", {"kind": "crash", "family": "stack-overflow-0.41"}))
V3FAM = next(x for x in k.families() if x["id"] == "stack-overflow-0.41")
expect("v3 TK19/TK13: the family reply with decide's log fields passes on the first pass", blocks(H + V3FAM["reply"], ticket(**CRASH41), "fixed_since", log=V3D["log"]), set())
expect("v3 TK19: fixed_since without a family is still a run verdict", "TK19" in blocks(H + V3FAM["reply"], ticket(**CRASH41), "fixed_since"), True)
V3CAND = dict(CL, verdict="fixed_since", priority="P0", kind="crash")
expect("v3 cand: route text carries a family's own fixed_since, no failed_on", [x for x in k.lint_cand_row(dict(V3CAND, family="stack-overflow-0.41")) if x["severity"] == "block"], [])
expect("v3 cand: route text fixed_since without the family", len([x for x in k.lint_cand_row(V3CAND) if x["severity"] == "block"]), 2)
expect("v3 cand: another family's verdict does not carry it", len([x for x in k.lint_cand_row(dict(V3CAND, family="scale-negative")) if x["severity"] == "block"]) >= 2, True)
os.makedirs(os.path.join(TD, "T-9302"))
open(os.path.join(TD, "T-9302", "log.txt"), "w", encoding="utf-8").write("[info] SolidCraft 0.44.1 started\nFaulting module: igvk64.dll (device creation)\n")
f2 = k.facts(ticket(number=9302, **dict(CRASH41, attachments=[{"kind": "log"}])), os.path.join(TD, "T-9302.json"))
expect("v3 facts: the log holds a second post family on the reporter's build", (f2["family"], f2["log_family"], f2["log_saved"]), ("stack-overflow-0.41", "intel-vulkan-startup", True))
d2 = k.decide(f2, ans(kind="crash"))
expect("v3 decide: two failures go to repro, both families named", (d2["route"], d2["priority"], "intel-vulkan-startup" in " ".join(d2["hints"])), ("repro", "P0", True))
expect("v3 facts: one family in ticket and log is no second failure", k.facts(ticket(number=9302, **dict(IGVK, attachments=[{"kind": "log"}])), os.path.join(TD, "T-9302.json"))["log_family"], None)
expect("v3 facts: no saved log", (fc["log_family"], fc["log_saved"]), (None, False))
json.dump(ticket(number=9303, **dict(NO_MODEL, attachments=[{"kind": "log"}, {"kind": "screenshot"}])), open(os.path.join(TD, "T-9303.json"), "w", encoding="utf-8"))
json.dump(ans(), open(os.path.join(TD, "a.json"), "w", encoding="utf-8"))
json.dump(ans(log_unreadable="the download returned 404 twice"), open(os.path.join(TD, "b.json"), "w", encoding="utf-8"))
expect("v3 decide: a log attachment that is not saved blocks", k.main(["decide", os.path.join(TD, "T-9303.json"), "--answers", os.path.join(TD, "a.json")]), 1)
expect("v3 decide: ... unless the answers say why it could not be read", k.main(["decide", os.path.join(TD, "T-9303.json"), "--answers", os.path.join(TD, "b.json")]), 0)
json.dump(ans(log_unreadable="the log is too large to save to disk (240 KB)"), open(os.path.join(TD, "c.json"), "w", encoding="utf-8"))
expect("v5.13.3 decide: 'too large' is no reason: save an excerpt", k.main(["decide", os.path.join(TD, "T-9303.json"), "--answers", os.path.join(TD, "c.json")]), 1)
expect("v3 priority: a crash with nothing to go on is P0", k.decide(k.facts(ticket(**IGVK, system={"version": "0.45.0"})), ans(kind="crash"))["priority"], "P0")
expect("v3 priority: a needs_info bug is P1, never n/a", k.decide(k.facts(ticket(**NO_MODEL)), ans(kind="other"))["priority"], "P1")
expect("v3 priority: a crash family duplicate is P0", k.decide(k.facts(ticket(**IGVK)), ans(kind="crash"))["priority"], "P0")
expect("v3 priority: a support family is n/a", k.decide(k.facts(ticket(**dict(NO_MODEL, repro={"failing": {"command": "solid.scale", "error": "scale factors must be positive"}}))), ans())["priority"], "n/a")
expect("v3 priority: a blend stays P0 as support", k.priority_floor({"failing_command": "solid.fillet"}, ans(), "support"), "P0")
expect("v3 priority: a request is the lane's call", k.priority_floor({}, ans(kind="feature"), "duplicate_of"), None)
expect("v3 cand: a crash family duplicate rated P1", bool([x for x in k.lint_cand_row(dict(CL, verdict="duplicate_of", family="intel-vulkan-startup")) if x["severity"] == "block"]), True)
expect("v3 cand: ... and rated P0", [x for x in k.lint_cand_row(dict(CL, verdict="duplicate_of", family="intel-vulkan-startup", priority="P0")) if x["severity"] == "block"], [])
expect("v3 cand: a family named beside another verdict keeps the lane's priority",
       [x for x in k.lint_cand_row(dict(CL, verdict="feature", family="mesh-convert-limit", priority="P2")) if x["severity"] == "block"], [])
expect("v3 cand: kind crash rated P1", bool([x for x in k.lint_cand_row(dict(CL, kind="crash")) if x["severity"] == "block"]), True)
expect("v3 cand: a line without family or kind is as before", [x for x in k.lint_cand_row(CL) if x["severity"] == "block"], [])
os.environ["TICKETS_ACCOUNT"] = "example-account"
expect("v3 TK01: the posting account", "TK01" in blocks(H + "Which release is this?", ticket()), False)
expect("v3 TK01: a lane name in the header", "TK01" in blocks("**Triage by haiku-t9:**\n\nWhich release is this?", ticket()), True)
del os.environ["TICKETS_ACCOUNT"]
expect("v3 TK01: no account set, any account passes", "TK01" in blocks("**Triage by haiku-t9:**\n\nWhich release is this?", ticket()), False)
GATE_TK = {"attachments": [{"kind": "log"}, {"kind": "screenshot"}, {"kind": "design"}]}
GATE = ('{\n "family": null,\n "t": "2026-11-21T02:10:15Z"\n}\n{\n "route": "post",\n "t": "2026-11-21T02:13:15Z"\n}\n0 block(s), 0 warning(s)\nt 2026-11-21T02:14:45Z\n'
        "reply-check: PASS (haiku)\n## Attachments\n- log: two sweeps end in done, no error line\n- screenshot: the Sweep dialog with the message in red\n")
gv, gt = k.lint_decision(GATE, GATE_TK)
expect("v3 gate: kit output pasted, attachments opened, timing from the stamps", (gv, gt), ([], {"started": "2026-11-21T02:10:15Z", "finished": "2026-11-21T02:14:45Z", "minutes": 4.5}))
expect("v3 gate: no facts, no decide, no stamps", len(k.lint_decision("## Attachments\n- log: x\n- screenshot: y\n", GATE_TK)[0]), 3)
expect("v3 gate: an attachment line missing", len(k.lint_decision(GATE.replace("- screenshot: the Sweep dialog with the message in red\n", ""), GATE_TK)[0]), 1)
expect("v3 gate: an attachment not opened", len(k.lint_decision(GATE.replace("two sweeps end in done, no error line", "not opened in this pass"), GATE_TK)[0]), 1)
expect("v3 gate: a post without a lint result", len(k.lint_decision(GATE.replace("0 block(s), 0 warning(s)\n", ""), GATE_TK)[0]), 1)
expect("v3 gate: the last lint result has blocks", len(k.lint_decision(GATE.replace("0 block(s)", "2 block(s)"), GATE_TK)[0]), 1)
expect("v3 gate: a hand-off needs no lint result", k.lint_decision(GATE.replace('"post"', '"repro"').replace("0 block(s), 0 warning(s)\n", ""), GATE_TK)[0], [])
expect("v5.13.2 gate: a post overridden to repro with a reason needs no lint result", k.lint_decision(GATE.replace("0 block(s), 0 warning(s)\n", "") + "\nroute-override: repro (design + failing solid.combine step)\n", GATE_TK)[0], [])
expect("v5.13.2 gate: an override without a reason still needs one", len(k.lint_decision(GATE.replace("0 block(s), 0 warning(s)\n", "") + "\nroute-override: repro\n", GATE_TK)[0]), 1)
expect("v3 gate: the repro lane opens the design too", len(k.lint_decision(GATE, GATE_TK, by="repro")[0]), 1)
# v7.1: decide is back in the one-agent loop (from v5); a team repro lane pastes the queue file's hints instead
NODECIDE = GATE.replace('{\n "route": "post",\n "t": "2026-11-21T02:13:15Z"\n}\n', "")
expect("v7.1 gate: a repro decision with no decide output blocks", any("no pasted `decide`" in x["message"] for x in k.lint_decision(NODECIDE, GATE_TK, by="repro")[0]), True)
expect("v7.1 gate: a team repro lane's queue: line stands in for decide", any("no pasted `decide`" in x["message"] for x in k.lint_decision(NODECIDE + "queue: same signature group as T-9095: compare the minimal operations\n", GATE_TK, by="repro")[0]), False)

# ---- v4 (live batch 2): the design ask never goes over a refusal that names its cause, or over a report with no failure
SELF = dict(NO_MODEL, title="UNSTITCH: invalid input: the body has one face", repro={"failing": {"command": "surface.unstitch", "error": "invalid input: the body has one face: nothing to unstitch"}})
d4 = k.decide(k.facts(ticket(**SELF)), ans())
expect("v4 decide: a refusal that names its cause goes to the quick look, not the design ask", (d4["route"], d4.get("template"), "support from the error text" in " ".join(d4["hints"])), ("repro", None, True))
GEO = dict(NO_MODEL, repro={"failing": {"command": "solid.shell", "error": "invalid input: shell failed at (1.0, 2.0, 3.0)"}})
expect("v4 decide: ... but one that points into the model keeps the design ask", k.decide(k.facts(ticket(**GEO)), ans())["template"], "needs-info-design")
BARE = dict(NO_MODEL, repro={"failing": {}}, title="Limits", body="")
LONG = dict(BARE, body="The panel shows one value while the list beside it shows another. Changing either one does not update "
                        "the other until the dialog is closed and opened again, on every design tried so far.")
expect("v4 facts: the reporter's own words are counted", k.facts(ticket(**LONG))["own_words"] >= k.DESCRIBED_WORDS, True)
expect("v4 decide: no command, no error, a described report goes to the quick look", k.decide(k.facts(ticket(**LONG)), ans())["route"], "repro")
expect("v4 decide: no command, no error, few words is the one ask", k.decide(k.facts(ticket(**BARE)), ans())["template"], "needs-info-unclear")
FILE = dict(NO_MODEL, repro={"failing": {"error": "/home/x/part.step: unexpected end of file"}})
f4 = k.facts(ticket(**FILE))
expect("v4 facts: the error names a file", f4["error_file"], "step")
expect("v4 decide: a failed read asks for that file", "for that file" in k.decide(f4, ans())["why"], True)
REG4 = H + "Tested on 0.45.0 with your attached design: the flange no longer rebuilds. Result: `face lost`. The release documents this loss: the migration leaves these names. Workaround: pick the face again."
expect("v4 TK25: a rebuild loss rated P1 blocks", "TK25" in blocks(REG4, ticket(), verdict="reproduced", by="repro", log={"priority": "P1"}), True)
expect("v4 TK25: ... unless the release documents it and the log line names the source",
       "TK25" in blocks(REG4, ticket(), verdict="reproduced", by="repro", log={"priority": "P1", "documented_loss": "crates/doc/src/format/v62/names.rs"}), False)
expect("v4 TK25: the field alone, reply silent, still blocks",
       "TK25" in blocks(REG4.replace("documents", "has"), ticket(), verdict="reproduced", by="repro", log={"priority": "P1", "documented_loss": "#19212"}), True)

# ---- v5 (live batch 3): the display ask, a start-up crash, answered similar tickets, two reply claims
os.makedirs(os.path.join(TD, "T-9501"))
open(os.path.join(TD, "T-9501", "log.txt"), "w", encoding="utf-8").write("[warn solidcraft] Graphics fallback: Backends(VULKAN) failed (WGPU error: Parent device is lost); trying cpu.\n")
DISP = dict(NO_MODEL, number=9501, title="The window stays grey", signature=None, repro={"failing": {}}, attachments=[{"kind": "log"}])
f5 = k.facts(ticket(**DISP), os.path.join(TD, "T-9501.json"))
expect("v5 facts: a graphics fault in the saved log", (f5["log_graphics"], k.facts(ticket(**DISP))["log_graphics"]), (True, False))
expect("7.2.3: 'the device was lost' and 'GPU: Out of Memory' are graphics faults",
       [bool(k.GRAPHICS_FAULT.search(s)) for s in ("wgpu error: the device was lost", "GPU: Out of Memory", "out of video memory", "Out of memory: kernel heap")],
       [True, True, True, False])
expect("v5 decide: display with a graphics fault in the log -> the A/B ask", k.decide(f5, ans(kind="display"))["template"], "needs-info-display")
d5 = k.decide(k.facts(ticket(**DISP)), ans(kind="display"))
expect("v5 decide: display with no fault in the log -> repro, the screenshot first", (d5["route"], "screenshot" in " ".join(d5["hints"])), ("repro", True))
START = dict(NO_MODEL, signature=None, system={"version": "0.45.0"}, title="SolidCraft 0.45.0 crashed in vendor.dll during startup (device creation, 0.1 s after launch)",
             repro={"failing": {"command": "unknown"}, "unclean_exit": True})
d5 = k.decide(k.facts(ticket(**START)), ans(kind="crash"))
expect("v5 decide: a start-up crash is never asked for the last actions", (k.facts(ticket(**START))["crash_at_startup"], d5["route"], "search_tickets" in " ".join(d5["hints"])), (True, "repro", True))
expect("v5 decide: a crash the reporter describes -> repro", route(ticket(**dict(NO_MODEL, body="It closed while I dragged the browser panel out of the window and then moved a second panel to the other screen, twice in a row today.")), ans(kind="crash"))[0], "repro")
SIM = {"tickets": [{"number": 64, "status": "triaged"}, {"number": 129, "status": "duplicate", "duplicateOfId": 64}, {"number": 541, "status": "new"}]}
f5 = k.facts(ticket(similar=SIM))
expect("v5 facts: similar tickets that already carry an answer", f5["similar_answered"], ["T-64"])
expect("v5 decide: the answered ticket rides in the hints", "T-64" in " ".join(k.decide(k.facts(ticket(similar=SIM, signature=None, repro={"failing": {"command": "mesh.convert", "error": "the mesh failed to convert"}})), ans())["hints"]), True)
CRASH5 = H + "The crash report carries no steps and no design, and no other ticket shows this crash.\n\nWhat was on screen when it closed?"
expect("v5 TK23: 'no other ticket' needs a ticket search", "TK23" in blocks(CRASH5, ticket(**NO_MODEL)), True)
expect("v5 TK23: ... and passes with the search logged", "TK23" in blocks(CRASH5, ticket(**NO_MODEL), log={"ticket_search": "vendor.dll: 0"}), False)
KC = H + "Tested on 0.45.0 with your attached design: the Extrude fails the same way. With the kernel check switched off (the `validation` setting, off) the same Extrude builds."
expect("v5 TK31: a testing setting is no workaround", "TK31" in blocks(KC, ticket(), verdict="duplicate_of", by="repro"), True)
expect("v5 TK31: the app's own check named in a result is fine", "TK31" in blocks(H + "Tested on 0.45.0: the kernel check refuses the result, as in your report.", ticket(), verdict="duplicate_of", by="repro"), False)
G5 = next(x for x in k.families() if x["id"] == "intel-vulkan-guarded")
expect("v5 family: the guarded first launch posts without a question", ("?" in G5["reply"], blocks(H + G5["reply"], ticket(**dict(IGVK, system={"version": "0.45.0"})), "duplicate_of", log={"kind": "crash", "family": G5["id"]})), (False, set()))
expect("v5 decide: an unclear report the reporter describes -> repro, the thread first",
       route(ticket(**dict(HOWTO, body="After the update the icons were gone from the toolbar, so I removed the program and installed it again and now everything is back as it was before.")), ans(kind="other"))[0], "repro")
D5 = '{"family": null}\n{"route": "post"}\n"t": "2026-11-21T07:00:00Z"\n"t": "2026-11-21T07:03:00Z"\n0 block(s), 0 warning(s)\nreply-check: PASS (haiku)\n## Attachments\n- log.txt: ends in done\n- screenshot.png: %s\n'
A5 = {"attachments": [{"kind": "log"}, {"kind": "screenshot"}]}
expect("v5 gate: a screenshot the lane did not see blocks a post", [len(k.lint_decision(D5 % x, A5)[0]) for x in
       ("the Fillet dialog with a red message", "not downloaded by the lane; took no source from it")], [0, 1])

# ---- v5.9: a log error before the first command line, a prose `similar`, a bare ticket number, minutes in the gate
V59 = tempfile.mkdtemp(prefix="kit-v59-")
os.makedirs(os.path.join(V59, "T-77"))
_STEP = r"[error app::file] C:\Some Folder\part.stp: invalid input: STEP file has more than 20000000 parameters"
_tk77 = {"number": 77, "id": 77, "app": "solidcraft", "title": "Part", "body": "**Failed:** Part", "appVersion": "0.45.0", "url": "https://t.example/t/77",
         "attachments": [{"kind": "log", "filename": "log.txt"}], "repro": {"failing": {"command": "unknown"}}}
json.dump(_tk77, open(os.path.join(V59, "T-77.json"), "w"))
for name, log in (("before", "2026 [info] start\n2026 " + _STEP + "\n2026 [info] command select.clear\n"),
                  ("between", "2026 [info] command file.open\n2026 " + _STEP + "\n2026 [info] command select.clear\n")):
    open(os.path.join(V59, "T-77", "log.txt"), "w").write(log)
    expect(f"v5.9 family: the log error ({name} the first command line) still matches", k.facts(_tk77, os.path.join(V59, "T-77.json"))["family"], "step-parameter-cap")
expect("v5.9 similar: a prose summary yields its ticket numbers, not characters",
       [x["ticket"] for x in k.similar_view(ticket(similar={"tickets": "(3 tickets listed: 62 waiting, 164 duplicates of 62, 946 new)"}))[0]], [62, 164, 946])
expect("v5.9 similar: a list of numbers or of rows still works",
       ([x["ticket"] for x in k.similar_view(ticket(similar={"tickets": [5, 6]}))[0]], [x["ticket"] for x in k.similar_view(ticket(similar=[{"number": 7}]))[0]]), ([5, 6], [7]))
os.makedirs(os.path.join(V59, "state", "tickets"))
json.dump(_tk77, open(os.path.join(V59, "state", "tickets", "T-77.json"), "w"))
expect("v5.9 lint --ticket N: a bare number resolves to the lane's state/tickets file",
       (os.path.basename(k.resolve_ticket("77", os.path.join(V59, "out", "T-77", "reply.md"))), os.path.basename(k.resolve_ticket("T-77", os.path.join(V59, "x.md")))), ("T-77.json", "T-77.json"))
try:
    k.resolve_ticket("424242", os.path.join(V59, "x.md")); _err = None
except SystemExit as e:
    _err = str(e)
expect("v5.9 lint --ticket N: an unknown number is a one-line usage error", bool(_err) and "\n" not in _err and "424242" in _err, True)
MIN = os.path.join(V59, "min")
os.makedirs(MIN)
open(os.path.join(MIN, "decision.md"), "w").write('"route": "%s"\n')
def _minutes(route, row):
    open(os.path.join(MIN, "decision.md"), "w").write('{"route": "%s"}\n' % route)
    open(os.path.join(MIN, "T-77.log.json"), "w").write(json.dumps(row))
    return [x["severity"] for x in k.log_minutes_issue(os.path.join(MIN, "decision.md"))]
expect("v5.9 gate: minutes 0 or missing blocks a repro route, warns a first pass",
       [_minutes("repro", {"minutes": 0}), _minutes("repro", {"verdict": "x"}), _minutes("post", {"minutes": 0}), _minutes("text", {}), _minutes("repro", {"minutes": 4.5}), _minutes("post", {"minutes": 2})],
       [["block"], ["block"], ["warn"], ["warn"], [], []])

# ---- v5.11: repro.steps carry the failure; SolidCraft's own error text is not private (b9: 1217, 1228)
_st = k.with_failing({"repro": {"steps": [{"ok": True, "command": "a.b"}, {"ok": False, "command": "extrude.create", "params": {"d": 5}, "error": "boom happened here"}]}})
expect("steps: the last failed step becomes repro.failing", (_st["repro"]["failing"]["command"], _st["repro"]["failing"]["error"]), ("extrude.create", "boom happened here"))
expect("steps: an all-ok history gets no failing step", k.with_failing({"repro": {"steps": [{"ok": True, "command": "a.b"}]}})["repro"].get("failing"), None)
_err = "invalid value: the offset curves would cross each other here"
_pasted = ticket(number=9004, visibility="private", title="Old sketches break", body="After the update my first sketch says " + _err + " and nothing rebuilds.")
_quote = "Result: `" + _err + "`"
expect("TK03: quoting the app's error the reporter pasted is blocked without program output", {r for r, _, _ in k.leaks(_quote, _pasted)}, {"TK03"})
expect("TK03: ... and allowed when it is our run's own error", {r for r, _, _ in k.leaks(_quote, _pasted, program=[_err])}, set())
expect("TK03: the reporter's own sentence around it still blocks", {r for r, _, _ in k.leaks("after the update my first sketch says invalid", _pasted, program=[_err])}, {"TK03"})

_H34 = "**Triage by dudedagger42:**\n\n"
expect("TK34: a bare #N blocks", "TK34" in {x["rule"] for x in k.lint_reply(_H34 + "Same as #13921, open.", ticket(), "support")}, True)
expect("TK34: owner/repo#N, a URL and code are fine", "TK34" in {x["rule"] for x in k.lint_reply(
    _H34 + "Same as tangency-labs/solidcraft#13921 and https://github.com/tangency-labs/solidcraft/issues/5; the error `face #3 failed` is quoted.",
    ticket(), "support")}, False)
_tk35 = lambda s: "TK35" in {x["rule"] for x in k.lint_reply(_H34 + s, ticket(), "support")}
expect("TK35: a user-named body inside a quoted error blocks", _tk35("Result: `body `Gehaeuse oben`: the operation failed`"), True)
expect("TK35: solid 'X' too", _tk35("It says solid 'Pump Housing': not imported."), True)
expect("TK35: default names and the ellipsis are fine", any(_tk35(s) for s in (
    "body `Body1`: failed", "body `Body1 (3)`: failed", "body `…`: failed", "solid 'Body2': not imported")), False)

# ---- v5.14: review-pass report 11-24 bucket A (reply form and provenance)
RO = "I've marked this as answered; a reply here reopens it."
expect("v5.14 TK37: reopen line on a comment blocks", "TK37" in blocks(H + "The guard is deliberate. " + RO, ticket(), "support", action="comment"), True)
expect("v5.14 TK37: a close needs the line", "TK37" in blocks(H + "The guard is deliberate.", ticket(), "support", action="close"), True)
expect("v5.14 TK37: a close with the line passes", "TK37" in blocks(H + "The guard is deliberate. " + RO, ticket(), "support", action="close"), False)
expect("v5.14 TK10: 'Please send' plus 'Can you' is two asks, any verdict", "TK10" in blocks(H + "Please send the design. Can you attach it?", ticket(), "support"), True)
expect("v5.14 TK41: Create Issue sends the reporter to a new report", "TK41" in blocks(H + "Press **Create Issue…** and tick design.", ticket()), True)
expect("v5.14 TK39: a command id in prose", "TK39" in blocks(H + "Run solid.fillet again with a smaller radius.", ticket(), "support"), True)
expect("v5.14 TK39: a command id inside a quoted error is fine", "TK39" in blocks(H + "It says:\n\n```\ninvalid parameters for `sketch.create`: x\n```", ticket(), "support"), False)
expect("v5.14 TK40: a stale newest", "TK40" in blocks(H + "Tested on 0.46.2 (the newest): it fails.", ticket(), "support", newest="0.47.0"), True)
expect("v5.14 TK40: the right newest", "TK40" in blocks(H + "Tested on 0.47.0 (the newest): it fails.", ticket(), "support", newest="0.47.0"), False)
TKN = ticket(title="Rename Body: `WorkTop_Tube_Q` is still used by Remove feature `Remove2`")
expect("v5.14 TK35: a name the app quoted back, inside backticks", "TK35" in blocks(H + "Rename it to `WorkTop_Tube_Q2`, not `WorkTop_Tube_Q`.", TKN, "support"), True)
expect("v5.14 TK35: values and defaults are not names", sorted(k.reporter_given_names(ticket(title="x `10 mm` y `Body46 (4)` z `XY` w `Part 1`"))), [])
EV = os.path.join(tempfile.mkdtemp(), "run.txt")
open(EV, "w", encoding="utf-8").write("error: step 2 (solid.shell): SMLib shell: the offset is refused\n")
expect("v5.14 TK38: backticks copied from the run pass", "TK38" in blocks(H + "Result: `SMLib shell: the offset is refused`", ticket(), "support", evidence=[EV]), False)
expect("v5.14 TK38: invented text in backticks blocks", "TK38" in blocks(H + "Result: `the shell cannot thicken this face`", ticket(), "support", evidence=[EV]), True)

# ---- the kit is public: nothing private in the shipped tables
SHIPPED = " ".join(open(os.path.join(ROOT, p), encoding="utf-8").read() for p in ("kit/ticket-families.json", "kit/ticket-ui-paths.json"))
expect("shipped tables: no email, no local path", bool(k.EMAIL.search(SHIPPED) or k.t.LOCAL_PATH.search(SHIPPED) or k.TICKET_LOCAL_PATH.search(SHIPPED)), False)
# ---- v5.14: review-pass report 11-24 buckets C, D, E
codes = lambda r: {x["rule"] for x in k.lint_log_row(r)}
L2 = dict(LOG, error="invalid parameters for `sketch.create`: this face can't keep an attachment", signature="sketch.create — this face can't keep an attachment")
expect("v5.14 TK42: an app refusal reproduced needs refusal_site", "TK42" in codes({x: y for x, y in L2.items() if x != "refusal_site"}), True)
expect("v5.14 TK42: deliberate yes is not reproduced", "TK42" in codes(dict(L2, refusal_site="crates/a/src/b.rs:10, deliberate yes")), True)
expect("v5.14 TK42: deliberate yes, wrong here, may stay reproduced", "TK42" in codes(dict(L2, refusal_site="crates/a/src/b.rs:10, deliberate yes, wrong: misreads a planar face")), False)
expect("v5.14 TK42: a kernel error needs no refusal_site", "TK42" in codes(dict(L2, error="SMLib shell: status 1001", refusal_site="")), False)
D14 = dict(LOG, verdict="duplicate_of", duplicate_of="T-1318")
expect("v5.14 TK43: duplicate_of without ops_compared", "TK43" in codes(D14), True)
expect("v5.14 TK43: duplicate_of with both triggers", "TK43" in codes(dict(D14, ops_compared="T-1318: Shell of a loft rect to circle; this: same steps, same message")), False)
expect("v5.14 TK44: a stand-in that only reaches the message", "TK44" in codes(dict(LOG, standin=True)), True)
SRC = "crates/app/src/dialogs.rs:6571, the dialog sends no start when its end lookup fails"
expect("v7.1 TK44: reproduced from a stand-in plus the source path the app sends", "TK44" in codes(dict(LOG, standin=True, source_path=SRC)), False)
expect("v7.1 TK44: a source path does not make not_reproduced", "TK44" in codes(dict(LOG, standin=True, verdict="not_reproduced", source_path=SRC)), True)
expect("v7.1 TK44: a source path needs file:line", "TK44" in codes(dict(LOG, standin=True, source_path="the dialog")), True)
expect("v7.1 TK42: a deliberate guard is support, never feature", any("feature when" in x["message"] for x in k.lint_log_row(dict(L2, refusal_site="crates/a/src/b.rs:10, deliberate yes"))), False)
expect("v7.1 families: the Intel start-up families point at the v5 canonical", sorted({f["canonical"] for f in k.families() if f["id"].startswith("intel-")}), ["T-360"])
expect("v5.14 TK43: similar tickets not opened", "TK43" in blocks(FIXED, ticket(), "fixed_since", by="repro", log={"fix_checked": "x"}), True)
expect("v5.14 facts: similar_to_open lists a new similar ticket", k.facts(ticket(similar={"tickets": [{"id": 1012, "status": "new"}]}))["similar_to_open"], ["T-1012"])

# ---- v6.0.4 (b27; invented data)
FLT = dict(NO_MODEL, repro={"failing": {"command": "solid.fillet", "params": {"radius": "1 mm", "edges": [[4, 7, 10], [12, 3, 9.999999999999998], [8, 1, 10.0]]},
                                        "error": "SMLib fillet: operation: the blend failed (status 1001)"}})
expect("v6.0.4 facts: edge points equal up to float rounding share a plane", k.facts(ticket(**FLT))["edge_points_plane"], "z=10")
expect("v6.0.4 decide: ... so the blend goes to a stand-in", route(ticket(**FLT), ans())[0], "repro")
expect("v6.0.4 points_plane: {x, y, z} dicts and numeric strings", k.points_plane([{"x": 1, "y": 2, "z": "5"}, {"point": [3, 4, 4.9999999999]}]), "z=5")
expect("v6.0.4 points_plane: points off any plane stay null", k.points_plane([[0, 0, 0], [1, 1, 1]]), None)
_es = ticket(**dict(AUTO, body=APP_BODY.format(prompt="What were you trying to do?", own="") + "\n\n> the blend failed at edge 2", system={"locale": "en-US"}),
             comments=[{"author": "someone", "body": "no funciona"}])
expect("v6.0.4 facts: a two-word Spanish comment under an English template is Spanish", k.facts(_es)["language"], "es")
expect("v6.0.4 TK11: an English-only reply to it blocks", "TK11" in blocks(H + "Thanks, can you attach the design?", _es), True)
expect("v6.0.4 facts: a short English comment keeps the locale", k.facts(dict(_es, comments=[{"author": "someone", "body": "no idea why"}], system={"locale": "en-US"}))["language"], "en")
STEPT = ticket(number=9042, title="STEP import drops parts", body="After import the NEXT_ASSEMBLY_USAGE_OCCURRENCE and SPECIFIED_HIGHER_USAGE_OCCURRENCE links are gone; my Core_A part is missing.")
expect("v6.0.4 idents: STEP entity type names are format words", k.reporter_identifiers(STEPT), ["Core_A"])
expect("v6.0.4 TK03: an artifact naming STEP entities is clean", k.leaks("NEXT_ASSEMBLY_USAGE_OCCURRENCE links are dropped on import", dict(STEPT, visibility="private")), [])
STEPP = ticket(number=9043, title="STEP import fails", body="The import stops.",
               repro={"failing": {"command": "file.import", "params": {"skipped": ["NEXT_ASSEMBLY_USAGE_OCCURRENCE", "SPECIFIED_HIGHER_USAGE_OCCURRENCE"], "part": "Core_A"},
                                  "error": "import failed"}})
expect("v6.0.4 TK03: a reply naming STEP entities from the params is clean",
       "TK03" in blocks(H + "SolidCraft reads NEXT_ASSEMBLY_USAGE_OCCURRENCE but skips SPECIFIED_HIGHER_USAGE_OCCURRENCE. Does an export from another app keep them?", STEPP), False)
expect("v6.0.4 TK03: the reporter's own name from the params still blocks", "TK03" in blocks(H + "Core_A is missing after import. Does it help to re-export?", STEPP), True)
expect("v6.0.4 step_entity", [k.step_entity(x) for x in ("PRODUCT_DEFINITION_SHAPE", "IfcWallStandardCase", "MY_PART_A", "Core_A")], [True, True, False, False])

# ---- v6.0.5: the redacted ticket shape (invented data)
RED = os.path.join(FIX, "T-9310.json")
rt = k.load_ticket(RED)
expect("v6.0.5 load: a redacted file is no retyped one", rt.get("_retyped"), None)
rf = k.facts(rt, RED)
expect("v6.0.5 facts on a redacted file", (rf["failing_command"], rf["edge_points_plane"], rf["private"], rf["language"], rf["similar_to_open"], len(rf["our_comments"])),
       ("solid.fillet", "z=30", True, "en", ["T-9311"], 1))
expect("v6.0.5 decide on a redacted file", route(rt, ans())[0], "repro")
expect("v6.0.5 lint on a redacted file", blocks(H + "Does it also fail with a 0.5 mm radius on a new cylinder?", rt), set())
expect("v6.0.5 lint: a redacted private ticket still guards its text", "TK03" in {r for r, _, _ in k.leaks("round the top rim of a cup", rt)}, True)
_gv = k.lint_decision("## Attachments\n- screenshot: the fillet dialog with the error\n", rt)[0]
expect("v6.0.5 gate on a redacted file runs (no retyped block)", any("lacks" in x for x in _gv), False)
_rd = json.load(open(RED, encoding="utf-8"))
del _rd["events"]
json.dump(_rd, open(os.path.join(TD, "T-9310.json"), "w", encoding="utf-8"))
expect("v6.0.5 load: a redacted file without events is still retyped", k.load_ticket(os.path.join(TD, "T-9310.json")).get("_retyped"), ["events"])
RAW = {"id": 9312, "url": "https://tickets.example/t/9312", "app": "solidcraft", "title": "Shell fails", "body": "It fails.", "status": "new",
       "reporter": {"name": "Robin Sample", "email": "robin.sample@mail.example", "id": "u-77", "avatarUrl": "https://img.example/a.png"},
       "assignee": {"name": "Casey Triage", "email": "casey@example.org"}, "claim": {"by": "agent x", "at": "2026-11-20T10:00:00Z"},
       "working_on_it": {"name": "agent x"}, "consent": {"design": True}, "reporterEmail": "robin.sample@mail.example", "ip": "203.0.113.9",
       "system": {"version": "0.45.0", "locale": "fr-FR", "os": "Linux", "gpu": "Example GPU", "hostname": "robins-pc", "username": "robin",
                  "home": "/home/robin"},
       "repro": {"steps": [{"command": "solid.shell", "ok": False, "error": "shell failed"}], "commit": "0123abc", "format_version": 1,
                 "design_sha256": "cd" * 32, "machine": "robins-pc"},
       "similar": {"tickets": [{"id": 9313, "title": "Shell fails", "status": "triaged", "duplicateOfId": None, "reporter": "Robin Sample"}], "github": []},
       "attachments": [{"id": 5, "filename": "log.txt", "kind": "log", "size": 10, "contentType": "text/plain", "url": "https://files.example/5?sig=x",
                        "uploadedBy": "u-77"}],
       "comments": [{"id": 3, "body": "Merci.", "createdAt": "2026-11-21T10:00:00Z", "author": "Robin Sample", "authorId": "u-77", "author_role": "reporter"},
                    {"id": 4, "body": "**Triage by example-account:**\n\nok", "createdAt": "2026-11-21T11:00:00Z", "author": {"name": "Casey Triage", "role": "admin"}}],
       "events": [{"type": "status", "createdAt": "2026-11-21T11:00:00Z", "actor": {"name": "Casey Triage", "role": "triager", "email": "casey@example.org"}}],
       "can": {"comment": True}}
_red = k.redact(RAW)
_blob = json.dumps(_red)
expect("v6.0.5 redact: no names, emails, user ids, urls of people or files, IPs, host names",
       [x for x in ("Robin", "Casey", "mail.example", "example.org", "u-77", "img.example", "files.example", "203.0.113", "robins-pc", "/home/robin", "agent x")
        if x in _blob], [])
expect("v6.0.5 redact: dropped blocks", [x for x in ("reporter", "assignee", "claim", "consent", "reporterEmail", "ip") if x in _red], [])
expect("v6.0.5 redact: kept fields", (_red["_redacted"], _red["system"], _red["repro"]["design_sha256"], _red["attachments"], _red["similar"]["tickets"][0], _red["can"], _red["working_on_it"]),
       (1, {"version": "0.45.0", "locale": "fr-FR", "os": "Linux", "gpu": "Example GPU"}, "cd" * 32,
        [{"id": 5, "filename": "log.txt", "kind": "log", "size": 10, "contentType": "text/plain"}],
        {"id": 9313, "title": "Shell fails", "status": "triaged", "duplicateOfId": None}, {"comment": True}, True))
expect("v6.0.5 redact: comments and events carry a role", (_red["comments"], _red["events"]),
       ([{"id": 3, "body": "Merci.", "createdAt": "2026-11-21T10:00:00Z", "author_role": "reporter"},
         {"id": 4, "body": "**Triage by example-account:**\n\nok", "createdAt": "2026-11-21T11:00:00Z", "author_role": "maintainer"}],
        [{"kind": "status", "at": "2026-11-21T11:00:00Z", "actor": "triager"}]))
json.dump(RAW, open(os.path.join(TD, "raw-9312.json"), "w", encoding="utf-8"))
expect("v6.0.5 CLI redact", k.main(["redact", os.path.join(TD, "raw-9312.json"), os.path.join(TD, "T-9312.json")]), 0)
_lt = k.load_ticket(os.path.join(TD, "T-9312.json"))
expect("v6.0.5 CLI redact: the output loads with no retyped flag and its facts run", (_lt.get("_retyped"), k.facts(_lt)["failing_command"], k.facts(_lt)["language"]), (None, "solid.shell", "fr"))
_raw = dict(RAW, id=9314, url="https://tickets.example/t/9314")
json.dump(_raw, open(os.path.join(TD, "T-9314.json"), "w", encoding="utf-8"))
_rl = k.load_ticket(os.path.join(TD, "T-9314.json"))
expect("v6.0.5 raw files still load", (_rl.get("_retyped"), k.facts(_rl)["failing_command"]), (None, "solid.shell"))


def main():
    for x in FAIL:
        print("FAIL", x)
    print(f"tickets selftest: {len(FAIL)} failure(s)")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
