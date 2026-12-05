# T-9101: fillet fails on a filleted pocket (reproduced, promoted)

**Ticket (our summary):** public, app solidcraft, in-app report from 0.53.0 with the design attached. A Fillet on
the floor edges of a pocket fails with `fillet: blend failed status 1001`. Layer guessed `kernel`
(`layer_confirmed: false`).

**Quick look:** `list_groups` puts it in the broad "blend failed status 1001" group; its canonical's trigger is a
fillet across a seam edge, not this one. Issue searches (`fillet 1001`, a phrase of the error with `--match body`)
found no open issue with a pocket-floor trigger.

**Repro:** the design's replay fails on 0.54.0 and on 0.53.0 with the same innermost error. Minimized from 14
features to 3: a box, a pocket cut, a fillet on the 4 floor edges. Fillet on 3 of the 4 edges passes; the fourth,
where the pocket wall meets a vertical edge of the box, fails alone.

**Stand-in (our numbers):** box 100 x 50 x 20, rectangle 40 x 20 cut 10 deep touching one side wall, Fillet r2 on
the floor edge at that wall. Fails the same way on 0.54.0.

**Decision:** reproduced; layer `kernel` confirmed (the blend refuses valid input); P0 (blend row); not a duplicate
(different trigger from the canonical).

**Actions, in order:**
1. `update_ticket`: status `triaged`, type bug, layer `kernel`, labels + `fillet`, priority P0.
2. `promote_to_github` (routes to tangency-labs/solidcore by the layer), body below.
3. `comment` the reply; `release_ticket`.

**Issue body (written fresh):**

> Fillet fails with `fillet: blend failed status 1001` when a pocket floor edge meets a side wall of the body.
>
> Build: 0.54.0 (also 0.53.0). Minimal operations on an empty design:
> ```json
> {"commands": [
>  {"command": "solid.box", "params": {"size": [100, 50, 20]}},
>  {"command": "sketch.create", "params": {"plane": "top face"}},
>  {"command": "sketch.rectangle.two_point", "params": {"from": [0, 15], "to": [40, 35]}},
>  {"command": "solid.extrude", "params": {"distance": 10, "op": "cut"}},
>  {"command": "solid.fillet", "params": {"edges": ["pocket floor edge at x=0"], "radius": 2}}
> ]}
> ```
> Result: `fillet: blend failed status 1001`. The other three floor edges fillet fine with the same radius.

**Reply:**

```
**Triage by example-account:**

Tested on 0.54.0 and 0.53.0, headless, with your attached design: reproduced, same on both.

Minimal operations:
1. A box.
2. A pocket cut whose floor meets one side wall of the box.
3. Fillet on the floor edge at that wall → fails.

Result: `fillet: blend failed status 1001`. The other features in the design are not needed.

What decides it:
- The floor edge at the side wall → fails.
- Any of the other three floor edges → works.

No existing ticket or issue covers this; I filed it as tangency-labs/solidcore#NNNN with a from-scratch case.
No workaround yet.
```
