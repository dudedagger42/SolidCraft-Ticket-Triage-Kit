# T-9102: the same chamfer failure sent again (duplicate)

**Ticket (our summary):** private, in-app report from 0.54.0, design attached. Chamfer on a counterbored hole edge
fails with the same innermost error as the canonical T-9050 of its signature group.

**Quick look:** the duplicate sweep's group (`dupsweep.py hints`, a meaning group: the error matched but the sweep
could not tell the trigger) names T-9050 as the canonical; we answered it with minimal operations (a hole with a
counterbore, chamfer on the step edge) and it links an open solidcore issue. `get_ticket 9050`: our comment there
names the trigger.

**Repro:** this design's replay fails on 0.54.0 with the same innermost error; minimized, it is the same three
operations as T-9050 (`ops_compared` in the log line: both "counterbore + chamfer on the step edge").

**Decision:** duplicate_of T-9050; priority P0 (the canonical's).

**Actions:** `update_ticket` (status `triaged`, layer `kernel`, priority P0); `mark_duplicate` onto T-9050;
`comment`.

**Reply:**

```
**Triage by example-account:**

Tested on 0.54.0 with your attached design: the chamfer fails the same way.

Minimal operations:
1. A hole with a counterbore.
2. Chamfer on the edge where the counterbore steps down → fails.

Result: `chamfer: blend failed status 1001`.

This is the same failure as T-9050, tracked in tangency-labs/solidcore#NNNN (open): its test case is the same operations. I'm marking this as a duplicate; a reply here reopens it.
```
