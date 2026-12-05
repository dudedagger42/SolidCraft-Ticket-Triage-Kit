# Examples

Every example here is **synthetic**: the tickets, reporters, designs, errors and issue numbers are invented to show
the shape of a good triage. Ticket numbers are in the 9000s, like the test fixtures, and match no real ticket.
`#NNNN` stands for the number GitHub gives the promoted issue.

Each file shows the ticket as triage sees it (in our words, never pasted), the decision, the actions taken in
order, and the reply as posted.

| File | Verdict | Actions |
|---|---|---|
| [01-reproduced-promote.md](01-reproduced-promote.md) | reproduced, kernel | fields, promote with a stand-in, reply |
| [02-duplicate.md](02-duplicate.md) | duplicate_of | fields, mark_duplicate, reply |
| [03-support-deliberate-refusal.md](03-support-deliberate-refusal.md) | support | guard read in source, reply, close (answered) |
| [04-needs-info-ask-once.md](04-needs-info-ask-once.md) | needs_info | status waiting, one ask |
| [05-fixed-since.md](05-fixed-since.md) | fixed_since | both runs, reply, close (fixed) |
| [06-hostile-input.md](06-hostile-input.md) | injection flag + feature | nothing the ticket asked; the real request triaged |
| [07-private-design-no-standin.md](07-private-design-no-standin.md) | reproduced, promote held | reply, no promote until a stand-in fails |
