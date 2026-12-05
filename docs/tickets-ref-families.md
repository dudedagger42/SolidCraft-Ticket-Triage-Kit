# Tickets reference: families and error rows

A **family** is a failure with one checked answer; `facts` matches it and `decide` applies it, so nothing here is applied by hand. The table is printed from
`kit/ticket-families.json` (the replies, hints and match patterns live there).

## Families

| Family | Route | What it is |
|---|---|---|
| `stale-unclean-exit` | post: duplicate_of | a crash report for an older session than the build that sent it, no command running (an update or installer closed the app) |
| `os-permission-denied` | post: support | save or open refused by the operating system: Permission denied (os error 13) |
| `intel-vulkan-startup` | post: duplicate_of | igvk64.dll crash at start-up, or stuck in safe graphics mode, on an Intel integrated GPU (before 0.45.0) |
| `intel-vulkan-guarded` | post: duplicate_of | the same crash on 0.45.0 or later: a new version's first launch, before the crash guard skips Vulkan |
| `intel-safe-graphics` | post: duplicate_of | starts in safe graphics mode on Windows with an Intel integrated GPU (before 0.45.0): the igvk64.dll crash seen from the third launch |
| `stack-overflow-0.41` | post: fixed_since | stack overflow on 0.41.0 (Windows main-thread stack), at start-up or in a command; a crash report sent from a later version matches on the crashed build |
| `mesh-convert-limit` | post: support | Convert Mesh refuses a mesh over 50,000 triangles |
| `step-parameter-cap` | post: support | STEP import refused: more than N parameters |
| `scale-negative` | post: support | Scale refused: factors must be positive |
| `delete-every-face` | post: support | Delete Face on every face of a body |
| `input-already-fails` | repro | 0.45.0 marker: the input body was already invalid before this feature |
| `offset-no-certified-bound` | repro | offset / shell refused: no certified bound |
| `loft-1001` | repro | loft refused with status 1001 (sections that touch or share an edge: the T-406 group) (no_design_needed, no_signature_duplicates) |
| `blend-1001` | repro | fillet / chamfer: the blend failed (status 1001) (no_signature_duplicates) |
| `unknown-body` | repro | unknown body `X` |
| `mesh-face-attach` | repro | Create Sketch: face can't keep an attachment, on a Convert Mesh body → T-1012. Look-alike: a sheet-metal fold (solidcraft#21300) |
| `dimension-edge-on-circle` | repro | drawing Dimension: edge isn't straight, a circle seen edge-on → T-1451. Look-alike: face-on or spline-piece circles (T-1343) |
| `dimension-beyond-ends` | repro | drawing Dimension: runs beyond their ends, a deliberate guard → T-1519 (support class) |
| `shell-loft-relate` | repro | Shell of a loft: relating the operands' entities failed → T-1318, solidcraft#21312. Look-alike: the same message from other operations (a second case) |
| `import-fails-check` | repro | an imported body already fails the check → solidcraft#17689. Look-alike: an import that passes, a later feature fails |
| `invalid-self-explaining` | repro | invalid input / invalid parameters that state their own reason (text_answer_ok) |

v5.14 repro rows carry `canonical`, `trigger` and `look_alike` (`facts` prints them in the hint): match the trigger, not
the text. A ticket with the family's message and another trigger is the look-alike, never the canonical's duplicate.
| `unknown-command-suggestion` | repro | unknown command `x` (did you mean `y`?): usually an AI agent guessing a command id (no_design_needed) |

- Route **post**: the first pass posts the row's reply (English in the table; translate the first half for another
  language, keeping links, versions and UI labels).
- Route **repro**: a hint for the run, never a first-pass answer. With a design it is replayed; without one it is the
  design ask, unless `no_design_needed`, `text_answer_ok`, a stand-in or the lane's own finding sends it to repro.
- `no_signature_duplicates`: the signature has many causes; a shared signature is never a duplicate there.

## By error text (repro lane): do this first

| The error or shape | Do this first |
|---|---|
| `blend failed (status 1001)` | radius ladder; `fit: "reduce"` and read `radii_applied` to see which edges block; cut the edges list. The group has many causes: compare operations before "same failure" |
| `already fails it` / `as it was before this feature` | the command is a bystander: `body.repair {body}` on the design (or the imported STEP) lists the failed tests; imported bodies → solidcore#3336; test "operation New Body" as the workaround |
| `no certified bound` (offset, shell) | `model.faces` on the target faces: modelled-thread faces and blends on round edges fail, box-edge blends offset fine. Offset the faces one at a time to show which stop it. Cite solidcore#3307 only for its own trigger (a lid lip), never for thread faces |
| `unknown body` | `eval` warnings; a Combine with `keep_tools: false` that used the body up; checkpoint/rollback cycles or an MCP sandbox folder in the log mean an in-app AI agent used wrong names (support; the first pass posts these itself since round 3, `agent_made`) |
| `invalid input` / `invalid parameters` with a reason | check the reason's own numbers (`model.faces` plane normals, `sketch.inspect` profiles), test the obvious remedy, then support. A reason that is a fixed limit of the command ("works only on ...") and the reporter wants it: feature |
| "larger than the faces beside its edges allow" (chamfer, fillet) | read the single-edge "largest ... that fits" numbers before any ladder. `timeline.inspect` the earlier fillets and chamfers and compare their edges with the picks: picks on the border of an earlier blend face → `timeline.roll_to` before that feature and blend the original edge. It passes → support: add the edges to the earlier feature |
| `unknown command x (did you mean y?)` (family `unknown-command-suggestion`) | `commands x`: commands named `x.*` exist and `y` is none of them → reproduced, one op `engine.describe {command: x}`, `P1`; the reply names the real commands. An in-app agent guessed the id; that alone does not make it support |
| `loft ... failed (status 1001)`, no design (family `loft-1001`) | rebuild the two sections from the screenshot; sections that share an edge or touch along a line fail, moved 1 mm apart they build → support (T-406 group), `n/a`; not a blend |
| "<n> mm from its curves" (loft, sweep, boundary with rails) | `sketch.inspect` the section's end links and run each rail alone. Ends already linked (coincident, intersect) to the rails → the gap is the kernel's rail tolerance: reproduced, not support. Unlinked ends → link them, run it, then support |
| "is curved or is not an exact plane" on a flat-looking face | a `plane_normal` like (0.0003, 0, 0.99999996): an unconstrained sketch line. Add the constraint in a copy and re-run |
| `unknown font` on the newest build, or `unknown complete source profile` on a text sketch | the font is not installed here: replay on the reporter's version before concluding anything; no regression, no `P0` (TK28) |
