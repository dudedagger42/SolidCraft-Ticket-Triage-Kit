# T-9104: "Extrude fails" with no design (needs_info, one ask)

**Ticket (our summary):** private, in-app report, the design was not attached (`has_model: false`). The log shows a
long history; the failing Extrude refers to a sketch built from projected edges. A stand-in of up to 5 features
(sketch on a face, project two edges, extrude) passes on 0.54.0.

**Decision:** needs_info; priority P1 (a failing command keeps the bug's priority). The stand-in matching nothing is
not a "not reproduced".

**Actions:** `update_ticket` (status `waiting`, layer `unknown` left for the run, priority P1); `comment`. No second
ask later until the reporter replies.

**Reply:**

```
**Triage by example-account:**

Your log shows the Extrude failing on a sketch made from projected edges. I rebuilt that on 0.54.0 from scratch and it works there, so the cause is in your design's earlier features.

Can you attach the design on this ticket?
```
