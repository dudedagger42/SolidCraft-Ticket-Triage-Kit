# T-9107: a regression in a private design, no stand-in yet (promote held)

**Ticket (our summary):** private, design attached. The design rebuilds on 0.50.0; on 0.51.0 through 0.54.0 its
first Revolve fails (`revolve: profile touches the axis at more than one point`).

**Runs:** replay on 0.50.0 passes, on 0.51.0 and 0.54.0 fails with the same innermost error. Three from-scratch
stand-ins (a rectangle on the axis, a half circle, a slot touching the axis) all revolve fine on 0.54.0.

**Decision:** reproduced (regression); P0; layer `app` (profile check before the revolve). **Promote held:** the only failing
case is the reporter's geometry, which cannot go on GitHub. The reply says what was found; the ticket stays
`triaged` and is listed in the batch report as "needs a stand-in before promote".

**Actions:** `update_ticket` (status `triaged`, layer `app`, labels + `regression`, priority P0); `comment`.

**Reply:**

```
**Triage by example-account:**

Tested on 0.54.0, 0.51.0 and 0.50.0, headless, with your attached design: reproduced. It rebuilds on 0.50.0; from 0.51.0 on, the first Revolve fails.

Result: `revolve: profile touches the axis at more than one point`.

This is a regression. I have not yet made the failure from scratch, so it is not filed on GitHub yet; your design stays private.
No workaround yet.
```
