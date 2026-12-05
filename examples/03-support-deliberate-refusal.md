# T-9103: "Shell refuses my body" (support, closed answered)

**Ticket (our summary):** public, 0.54.0, no design. Shell with thickness 0 is refused with
`shell: thickness must be greater than zero`. The reporter calls it a bug.

**Check:** `git grep` of the message at the v0.54.0 tag finds the guard; its comment and test say a zero thickness
is refused on purpose (it would make a body with no volume). Stand-in: box 100 x 50 x 20, Shell 0 → the same
message; Shell 2 → works, volume drops as expected.

**Decision:** support (deliberate refusal, the message states its own reason); priority `n/a`.

**Actions:** `update_ticket` (status `triaged`, type question, layer `app`); `comment`; `close_ticket` (done).

**Reply:**

```
**Triage by example-account:**

This is a deliberate refusal, not a crash: Shell needs a wall thickness above zero, because a zero wall would leave a body with no volume.

Tested on 0.54.0 with a box: thickness 0 gives the same message, thickness 2 makes the shell.

I've marked this as answered; a reply here reopens it.
```
