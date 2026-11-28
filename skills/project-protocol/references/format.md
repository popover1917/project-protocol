# 0.8.1 file format

Create files only as needed. Initialization needs a manifest, short PROJECT background
and an AGENTS skill pointer. THREADS.md is an optional locator, not another state store.
Starting templates: [Project](../templates/PROJECT.md), [Thread](../templates/THREAD.md)
and [AGENTS pointer](../templates/AGENTS.bootstrap.md).

Protocol records and substantive coordination or startup instructions stay inside
`.project`, with the relevant Thread or Handoff. An external startup entry contains
the location to read, rather than a duplicate assignment. Engineering assets and
production state keep their maintained engineering locations; a Handoff may attach
materials necessary for transfer. New engineering directories describe their purpose
instead of mirroring Thread IDs. Existing paths need no automatic relocation.

```text
.project/project.yaml
.project/PROJECT.md
.project/threads/TH-NN/THREAD.md
.project/threads/TH-NN/handoffs/HO-NN/HANDOFF.md
.project/threads/TH-NN/handoffs/HO-NN/COMPLETION.md   after execution
.project/archive/<thread-id>/                       entire ended Thread
```

## Identity and state

Use UTF-8 Markdown with YAML frontmatter for records, and this manifest shape:

```yaml
protocol: {name: project-protocol, version: '0.8.1'}
project: {id: stable-project-id, title: Project title, status: ACTIVE}
```

Project status is ACTIVE, PAUSED or CLOSED. Pausing/resuming follows user direction.
PROJECT contains stable purpose, scope, relevant project-wide constraints and pointers
to maintained work and the user-facing deliverable entry. Actual whole-project closure
adds the result. Keep live Thread progress and assignments at their maintained entries;
AGENTS, PROJECT and locators supply links. A deliverable entry can be an existing
README, directory page or application; it locates adopted outputs, their use and
relevant limits, including remote-only delivery. No extra file or fixed heading is
required when an existing entry serves that purpose.

Optional rules belong in the manifest only when needed. `rules.quota.enabled` is a
Boolean, absent means false. Explicit project enablement writes true; explicit
disablement writes false. See [quota rules](quota.md) for parameters and scope.
Neither a copied example nor an old enabled snapshot grants current authority.

THREAD frontmatter requires `id`, `title`, `status` (ACTIVE, BLOCKED, DONE or STOPPED).
Its body supplies goal, current state, constraints, next action and finish conditions;
section names may vary. DONE records actual completion; BLOCKED names the missing
prerequisite; STOPPED records the user's stop decision. Keep the terminal result.
Replace stale next actions as work changes. When execution has returned but adoption
is pending, describe that position and link the actual return; this needs no new
status value. Task progress inside a production state file stays there and is
referenced rather than duplicated item by item.

Use exactly two decimal digits for new Thread IDs. Allocate from `TH-01` through
`TH-99`; use `TH-00` only when explicitly designated. Treat a legacy ID with the
same number as occupying that slot, including archived and reserved IDs. If all
ordinary slots are occupied, resolve the numbering policy before creating another
Thread.

Keep existing Thread IDs on upgrade. For an authorized rename, check for conflicts,
move the whole directory, update the Thread ID and maintained pointers, and record
the old-to-new mapping. Preserve published Handoff and Completion IDs as historical
receipts and use the current Thread ID for new assignments.

For multiple explicit requests, existing work can briefly map each to its output,
version, adoption and remaining gap. Keep important constraints' sources/scopes and
the user's selected baseline clear. These are body details, not mandatory new fields
or a separate registry; a small task needs no table.

`owner`, `materials` and `latest_handoff` are optional conveniences. Owner identifies
the coordinating role. A handoff pointer locates an assignment, not every parallel
assignment; current work can name others when needed. Materials may be ordinary links
or existing `path`/`url` entries with a reason. Local references are project-relative.

## Handoff and return

Allocate new Handoff IDs within their Thread from `HO-01` through `HO-99`, using
exactly two decimal digits. An existing `HO-001` keeps its ID and occupies the
`HO-01` slot in that Thread. Keep existing directories and matching receipt IDs.
If all slots are occupied, resolve the numbering policy before creating another Handoff.

HANDOFF frontmatter identifies `id: <thread-id>/<handoff-id>` and `project_id`. Its body gives the
assignment, sufficient current context and constraints, needed materials, finish
conditions and return location. Date and material metadata are optional. See the
[Handoff template](../templates/HANDOFF.md).

HANDOFF.md is the assignment entry. Necessary images, configurations, logs or other
materials may be linked or included; existing stable engineering paths need no duplicate
package. Confirm that the receiving context can access what the assignment needs.
Name inputs another writer could change and the accepted version to consume. If only
preparation or a trial is authorized before a dependency is ready, state its limits;
file existence or an upstream executor's DONE alone does not establish acceptance.

COMPLETION frontmatter identifies `handoff: <thread-id>/<handoff-id>`, matching the
actual Handoff ID and `project_id`, and
`outcome: DONE | PARTIAL | BLOCKED` for that assignment. Its body states actual work,
checks and limits, usable outputs and what remains. This is a receipt, not a second
current-state document. See the [Completion template](../templates/COMPLETION.md).
Save it beside the Handoff after execution, before Thread adopts the result.
The Handoff names who coordinates adoption and maintains Thread. An executor restricted
to its return location saves the result there; the coordinator reconciles Thread and
affected current entry points. Published Handoff and Completion remain snapshots;
their preservation does not freeze current Thread instructions.
Outcome describes the assignment, not acceptance of everything it inspected. A review
may be DONE with revisions required; PARTIAL may contain usable results. The
coordinator names the adopted outputs/versions and remaining issues in current work.
For corrections or continued execution, preserve the published return and link a new
return or supplement; update affected current plans without rewriting old findings.
Distinguish accepted deliverables from editable source and the last reproducible
baseline. Missing source or change evidence remains a stated version break.
When reusing checks, identify their input/version and covered scope; unchanged bytes do
not establish claims that were never checked. Changes to referenced objects,
dependencies or use conditions can also invalidate a previously checked statement
whose own file is unchanged. Recheck the affected conclusions within user limits,
not every unchanged artifact. Neither match counts nor all-PASS summaries substitute
for checking the specific claim and its supporting context.

IDs match their directories and are not reused, including after archival. Moving a
terminal Thread changes its location, not its outcome; retain its contents. Existing
0.3–0.8 metadata and headings may stay. Optional fields and sections can be omitted when
they add no information.
