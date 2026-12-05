# T-9105: a sketch constraint refused on 0.52.0 (fixed_since, closed fixed)

**Ticket (our summary):** public, reported on 0.52.0, design attached. A Tangent constraint between a sketch arc
and a projected edge is refused.

**Runs:** the design's replay fails on 0.52.0 with the reported message and passes on 0.54.0 (constraint added,
sketch solved). `gh search prs` finds the fix PR; its merge is inside the v0.54.0 tag (checked read-only).

**Decision:** fixed_since 0.54.0; priority P1.

**Actions:** `update_ticket` (status `triaged`, layer `app`, priority P1); `comment`; `close_ticket` (done).

**Reply:**

```
**Triage by example-account:**

Tested on 0.54.0 and 0.52.0 with your attached design: 0.52.0 refuses the constraint, 0.54.0 adds it and the sketch solves. So this is fixed in 0.54.0: tangency-labs/solidcraft#NNNN.

I've marked this as fixed in 0.54.0; a reply here reopens it.
```
