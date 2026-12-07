"""Offline self-test of the duplicate sweep (kit/dupsweep.py): compact, lint-groups, plan, hints. No network.

    python -X utf8 tests/test_dupsweep.py

All tickets, handles and errors here are invented.
"""
import json, os, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("TRIAGE_STATE", tempfile.mkdtemp(prefix="kit-selftest-"))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import dupsweep as d  # noqa: E402

FAIL = []


def expect(name, got, want):
    if got != want:
        FAIL.append(f"{name}: got {got!r}, want {want!r}")


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


TD = tempfile.mkdtemp(prefix="dupsweep-")
PAGES = os.path.join(TD, "pages"); os.makedirs(PAGES)
TK = os.path.join(TD, "tickets"); os.makedirs(TK)
SIG = "solid.offset_face — offset faces: offset is refused at face: its neighbours have no certified bound"
ERR = "SMLib offset faces: operation: the offset is refused at face 5: its neighbours have no certified bound"
BLEND = "solid.fillet — fillet: blend failed status 1001: failed"


def row(n, **kw):
    r = {"id": n, "app": "solidcraft", "title": "OFFSET FACE: " + ERR, "status": "triaged", "priority": "normal", "type": "bug",
         "layer": "kernel", "layer_confirmed": True, "visibility": "public", "has_model": True, "signature": SIG, "labels": [],
         "assignee": None, "working_on_it": None, "reporter": "pat-example", "comments": 0, "updated_at": "2026-12-06T10:00:00Z", "github": None}
    r.update(kw)
    return r


ROWS = [row(101, github="https://github.com/tangency-labs/solidcore/issues/77", comments=2), row(102), row(103),
        row(104, working_on_it={"by": "someone"}), row(105, visibility="private"),
        row(110, signature=None, title="Hole has no thread option, pat-example asks (mail pat@mail.example) C:\\Users\\pat\\Desktop\\part.sc", type="feature"),
        row(111, signature=None, title="Please add threads to the Hole dialog", type="feature"),
        row(120, signature=BLEND, title="FILLET: blend failed at (1.5, 2.0, 3.0)"), row(121, signature=BLEND, title="FILLET: blend failed")]
dump(os.path.join(PAGES, "o0000.json"), {"total": 9, "offset": 0, "next_offset": 5, "tickets": ROWS[:5]})
# the client's wrapper shape, and a repeated row (a ticket that arrived while paging): the newer copy wins
dump(os.path.join(PAGES, "o0005.json"), [{"type": "text", "text": json.dumps({"total": 9, "offset": 5, "tickets": ROWS[5:] + [row(103, comments=1, updated_at="2026-12-06T11:00:00Z")]})}])
dump(os.path.join(TD, "groups-raw.json"), {"groups": [{"signature": SIG, "count": 5, "canonical_id": 101, "ticket_ids": [101, 102, 103, 104, 105],
                                                       "github": "https://github.com/tangency-labs/solidcore/issues/77"}]})
ISS = os.path.join(TD, "issues-core.json")
dump(ISS, [{"number": 77, "title": "Offset face refused with no certified bound", "state": "OPEN", "url": "https://github.com/tangency-labs/solidcore/issues/77"},
           {"number": 78, "title": "unrelated", "state": "CLOSED", "url": "https://github.com/tangency-labs/solidcore/issues/78"}])
OUT = os.path.join(TD, "open.tsv")

# ---- compact
expect("compact exits 0", d.compact(PAGES, OUT, os.path.join(TD, "groups-raw.json"), [ISS]), 0)
TEXT = open(OUT, encoding="utf-8").read()
TAB = d.read_table(OUT)
expect("compact: one row per ticket, repeats merged", sorted(TAB), [101, 102, 103, 104, 105, 110, 111, 120, 121])
expect("compact: the newer copy of a repeated row wins", TAB[103]["c"], "1")
expect("compact: no handle, email or local path", [x for x in ("pat-example", "pat@mail.example", "Users\\pat") if x in TEXT], [])
expect("compact: coordinates cut", "(1.5, 2.0" in TEXT, False)
expect("compact: an in-app title is '=' (its signature carries it)", TAB[102]["title"], "=")
expect("compact: a typed title stays", TAB[111]["title"], "Please add threads to the Hole dialog")
expect("compact: short issue ref, private flag, working flag", (TAB[101]["github"], TAB[105]["vis"], TAB[104]["c"]), ("core#77", "P", "0*"))
expect("compact: codes", (TAB[101]["st"], TAB[101]["ty"], TAB[101]["ly"], TAB[101]["app"]), ("t", "b", "k", ""))
expect("compact: server groups and linked issues sections", ("## server groups" in TEXT, "core#77\topen\tOffset face" in TEXT, "core#78" in TEXT), (True, True, False))
_ORDER = [int(l.split("\t")[0]) for l in TEXT.split("\n## ")[0].splitlines() if l[:1].isdigit()]
expect("compact: same signature rows sit together", _ORDER[_ORDER.index(101):_ORDER.index(101) + 5], [101, 102, 103, 104, 105])
OUTF = os.path.join(TD, "open-f.tsv")
d.compact(PAGES, OUTF, types="f")
expect("compact --type f: features only", sorted(d.read_table(OUTF)), [110, 111])


# ---- saved tickets (redacted shape)
def saved(n, locale="en-US", visibility="public", error=ERR, comments=None):
    dump(os.path.join(TK, f"T-{n}.json"), {"number": n, "url": f"https://tickets.example/t/{n}", "app": "solidcraft", "title": "OFFSET FACE: " + error,
                                           "body": "", "signature": SIG, "visibility": visibility, "system": {"version": "0.56.0", "locale": locale},
                                           "repro": {"failing": {"command": "solid.offset_face", "params": {"distance": "2 mm"}, "error": error}},
                                           "similar": {"tickets": []}, "events": [], "can": {}, "comments": comments or [], "_redacted": 1})


for n in (101, 102, 103, 104):
    saved(n, comments=[{"id": 1, "body": "**Triage by example-account:** ...", "author_role": "triager"}] if n == 101 else None)
saved(105, visibility="private")


def member(n):
    return {"id": n, "signature": SIG, "command": "solid.offset_face", "error": ERR}


def groups(*gs, updated=None):
    return {"version": 1, "updated": updated or time.strftime("%Y%m%dT%H%MZ", time.gmtime()), "groups": list(gs)}


MECH = {"id": "G1", "kind": "mechanical", "canonical": 101, "canonical_reason": "promoted", "signature": SIG, "command": "solid.offset_face",
        "error": ERR, "members": [member(n) for n in (101, 102, 103, 104)]}
MEAN = {"id": "G2", "kind": "meaning", "canonical": 110, "canonical_reason": "oldest", "why": "the same request: a thread option on Hole",
        "members": [{"id": 110}, {"id": 111}]}


def lint(gs, table=TAB, tickets=TK):
    return [m for s, m in d.lint_groups(gs, table, tickets) if s == "block"]


expect("lint-groups: a good mechanical and meaning group pass", lint(groups(MECH, MEAN)), [])
expect("lint-groups: schema", len(lint({"groups": []})), 1)
expect("lint-groups: a ticket in two groups", any("two groups" in m for m in lint(groups(MECH, dict(MEAN, members=[{"id": 110}, {"id": 102}])))), True)
BADERR = dict(MECH, members=[member(101), member(102), dict(member(103), error=ERR.replace("face 5", "face 6"))])
expect("lint-groups: a member with another error is not mechanical", any("T-103 differs in error" in m for m in lint(groups(BADERR))), True)
BLENDG = {"id": "G3", "kind": "mechanical", "canonical": 120, "canonical_reason": "oldest", "signature": BLEND, "command": "solid.fillet",
          "error": "blend failed", "members": [{"id": 120, "signature": BLEND, "command": "solid.fillet", "error": "blend failed"},
                                               {"id": 121, "signature": BLEND, "command": "solid.fillet", "error": "blend failed"}]}
expect("lint-groups: a generic status 1001 is never mechanical", any("generic blend status" in m for m in lint(groups(BLENDG), tickets=None)), True)
expect("lint-groups: the same blend pair as a meaning group passes",
       lint(groups({"id": "G3", "kind": "meaning", "canonical": 120, "canonical_reason": "oldest", "why": "blend 1001 on a fillet", "members": [{"id": 120}, {"id": 121}]})), [])
expect("lint-groups: the promoted member is the canonical", any("is promoted" in m for m in lint(groups(dict(MECH, canonical=102, canonical_reason="oldest")))), True)
expect("lint-groups: oldest must be the lowest id", any("oldest" in m for m in lint(groups(dict(MEAN, canonical=111)))), True)
expect("lint-groups: a mechanical member needs its saved ticket",
       any("no saved T-106" in m for m in lint(groups(dict(MECH, members=MECH["members"] + [member(106)])), table=None)), True)
saved(102, error=ERR.replace("face 5", "face 9"))
expect("lint-groups: the saved ticket must carry the group's error", any("T-102's saved ticket" in m for m in lint(groups(MECH))), True)
saved(102)
expect("lint-groups: a meaning group says why", any("says in `why`" in m for m in lint(groups(dict(MEAN, why="")))), True)
expect("lint-groups: no email in a group", any("email" in m for m in lint(groups(dict(MEAN, why="asked by pat@mail.example")))), True)
expect("lint-groups: a member no longer open", any("not in the open table" in m for m in lint(groups(dict(MEAN, members=[{"id": 110}, {"id": 999}])))), True)
expect("lint-groups: answered needs a comment of ours", any("no comment of ours" in m for m in lint(groups(dict(MEAN, canonical_reason="answered")))), True)
TWOISS = {**TAB, 102: dict(TAB[102], github="core#78")}
TWOTYPES = {**TAB, 102: dict(TAB[102], ty=TAB[110]["ty"])}
expect("lint-groups: members of different types are never mechanical", any("different types" in m for m in lint(groups(MECH), table=TWOTYPES)), True)
expect("lint-groups: members linking different issues", any("different issues" in m for m in lint(groups(MECH), table=TWOISS)), True)

# ---- plan
ISSUES = d.load_issues([ISS])
P = d.plan(groups(MECH, MEAN), 40, TAB, TK, ISSUES, "example-account")
expect("plan: marks the open members onto the canonical", sorted(c["call"]["id"] for c in P["calls"]), [102, 103])
expect("plan: someone holds T-104", [(b["id"], "working" in b["why"]) for b in P["blocked"]], [(104, True)])
expect("plan: hints counted", P["hints"], 2)
C = P["calls"][0]["call"]
expect("plan: the call", (C["duplicate_of"], "tangency-labs/solidcore#77 (open)" in C["comment"], C["comment"].endswith("a reply here reopens it.")), (101, True, True))
expect("plan: every comment passes the reply lints",
       [x["rule"] for c in P["calls"] for x in d.k.lint_reply(c["call"]["comment"], d.saved_ticket(TK, c["call"]["id"]), "duplicate_of", "first",
                                                           log={"duplicate_of": "T-101"}, action="duplicate") if x["severity"] == "block"], [])
P1 = d.plan(groups(MECH), 1, TAB, TK, ISSUES, "example-account")
expect("plan: the cap queues the rest", (len(P1["calls"]), [c["call"]["id"] for c in P1["queued"]]), (1, [103]))
expect("plan: a closed or unknown issue leaves the group to per-ticket triage", d.plan(groups(MECH), 40, TAB, TK, {}, "example-account")["calls"], [])
saved(103, locale="de-DE")
expect("plan: a German reporter's reply needs both languages (TK11): not marked",
       any(b["id"] == 103 and "TK11" in b["why"] for b in d.plan(groups(MECH), 40, TAB, TK, ISSUES, "example-account")["blocked"]), True)
saved(103)
PRIV = {"id": "G4", "kind": "mechanical", "canonical": 105, "canonical_reason": "oldest", "signature": SIG, "command": "solid.offset_face",
        "error": ERR, "members": [member(105), member(102)]}
TAB2 = {n: dict(r, github="") for n, r in TAB.items()}
saved(102)
PP = d.plan({**groups(PRIV), "groups": [dict(PRIV, members=[member(102), member(105)], canonical=102)]}, 40, TAB2, TK, ISSUES, "example-account")
expect("plan: a private duplicate of a public canonical names it", "T-102" in PP["calls"][0]["call"]["comment"], True)
expect("plan: a public duplicate of a private canonical never names it",
       "a similar private report" in d.dup_comment(105, True, False, "", "example-account") and "T-105" not in d.dup_comment(105, True, False, "", "example-account"), True)
expect("plan: nothing while lint-groups blocks", "error" in d.plan(groups(BADERR), 40, TAB, TK, ISSUES, "example-account"), True)
expect("plan: needs the posting account", "error" in d.plan(groups(MECH), 40, TAB, TK, ISSUES, ""), True)

# ---- hints
GP = os.path.join(TD, "groups.json")
dump(GP, groups(MECH, MEAN))
H = d.hints(os.path.join(TK, "T-102.json"), GP)
expect("hints: a member gets its group", (H["group"]["id"], H["group"]["canonical"], H["group"]["kind"]), ("G1", 101, "mechanical"))
expect("hints: a ticket not saved yet is found by its file name", d.hints(os.path.join(TD, "T-111.json"), GP)["group"]["canonical"], 110)
expect("hints: no group", d.hints(os.path.join(TD, "T-555.json"), GP)["group"], None)
expect("hints: no sweep yet", "no sweep yet" in d.hints(os.path.join(TD, "T-555.json"), os.path.join(TD, "none.json"))["note"], True)
dump(GP, groups(MECH, updated="20260101T0000Z"))
expect("hints: a stale sweep says so", "stale" in d.hints(os.path.join(TK, "T-102.json"), GP).get("note", ""), True)
dump(GP, groups(MECH))
expect("hints: a fresh sweep has no note", "note" in d.hints(os.path.join(TK, "T-102.json"), GP), False)

# ---- CLI and docs
dump(GP, groups(MECH, MEAN))
expect("CLI lint-groups", d.main(["lint-groups", GP, "--table", OUT, "--tickets", TK]), 0)
expect("CLI hints", d.main(["hints", os.path.join(TK, "T-102.json"), "--groups", GP]), 0)
expect("CLI plan", d.main(["plan", GP, "--cap", "40", "--table", OUT, "--tickets", TK, "--issues", ISS, "--account", "example-account"]), 0)
DOC = open(os.path.join(ROOT, "docs", "tickets-dup-sweep.md"), encoding="utf-8").read()
expect("docs: the sweep page is one page", len(DOC.encode("utf-8")) <= 12000, True)
expect("docs: the sweep page names every dupsweep command", [c for c in ("compact", "lint-groups", "plan", "hints") if f"dupsweep.py {c}" not in DOC], [])
for p in ("AGENTS.md", "RULES.md", "BATCHING.md", "docs/tickets-haiku.md", "docs/tickets-sonnet-repro.md"):
    expect(f"docs: {p} sends duplicates to the sweep", "dupsweep.py hints" in open(os.path.join(ROOT, p), encoding="utf-8").read(), True)


def main():
    for x in FAIL:
        print("FAIL", x)
    print(f"dupsweep selftest: {len(FAIL)} failure(s)")
    return 1 if FAIL else 0


def test_dupsweep():  # pytest entry
    assert not FAIL, FAIL


if __name__ == "__main__":
    sys.exit(main())
