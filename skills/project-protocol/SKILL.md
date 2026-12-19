---
name: project-protocol
description: Keep durable engineering work recoverable across agents and sessions; inherit an existing workbench, continue a Thread, record a bounded request as a unit, exchange an execution handoff, and run unattended work with verifiable recovery. Optional extensions (Codex quota rules, WorkBuddy collaboration) load only on explicit enablement. Ordinary queries and bounded edits need no protocol records.
metadata:
  short-description: Durable work with minimum context
  version: '1.3.0'
---

# Project Protocol 1.3.0

Keep only what another agent needs to continue useful work. Project holds stable
background; a Thread holds one durable goal; a unit holds one bounded request;
Handoff and Completion carry an assignment and its result. Record shapes, IDs,
statuses and compatibility are defined once in
[references/format.md](references/format.md). `scripts/protocol_check.py` answers
deterministic questions only — frontmatter, status values, IDs, structure, link
targets, the derived Thread list. Meaning stays with the agent: whether two requests
share one goal, how deep to read, what role a link plays, what a failure taught.

The core is platform-agnostic. It depends on no platform tool, no quota threshold,
no wake or scheduled task, and never requires reading an extension.

## Loop

Four phases, one loop, no extra documents: an ordinary request passes through the
phases that apply to it and leaves no new record.

1. **Inherit.** Read the manifest and project background, then the Thread that
   carries the goal. When the work crosses contexts, run `python
   scripts/protocol_check.py threads <.project>` first to derive the Thread list
   instead of scanning records by hand; it reports records that are missing or
   unparseable and exits non-zero when any exist, so a broken record is never
   silently skipped. Run `project` when you need the full check of every current
   Thread, unit and handoff — before adopting a return, before delivery, and before
   closing. If the script is unavailable, read `threads/` and `archive/` directory names plus
   each `THREAD.md` frontmatter by hand, and say the deterministic checks were not
   run. Before writing, look for what this request already touches — names,
   directories, workflows, tools, records — and write where the project already
   keeps that kind of thing. Decide first which case this workbench is in, along
   two independent dimensions: the protocol instance (none, current, incomplete
   or older) and the engineering layout (blank, already orderly, or scattered).
   With no protocol instance, lay down only the minimum — the manifest, a short
   project background and the pointer — inside the structure the project already
   has, and leave its names, directories and habits as they are.
   Whatever the protocol case, set the layout before the first lasting write:
   declare the roles the work needs — materials, editable work, current
   deliverables, retained history — in PROJECT.md or the layout note the
   project already keeps, create the paths needed now, and let the rest appear
   on first use. A blank workbench gets this declaration as its layout; an
   orderly existing layout is mapped onto the directories already in use, not
   rebuilt with synonymous ones; a scattered one gets a minimal read-only
   inventory first — originals and unknown files stay where they are, later
   writes get a clear home, and moves happen only under an explicit tidy-up
   request. With an instance, inherit
   it and resume what the request needs: never initialize a second time, and never
   build another set of records beside the one that exists. With an instance that
   is incomplete or written under an older version, recover it compatibly first —
   read what it declares, keep its IDs, paths and receipts, and report what cannot
   be read instead of rewriting it. The user needs no special command for any of
   this: a plain request is the entry, and choosing the case is your job.
   Follow an existing convention when one exists; when a
   fact conflicts with an old convention, work out the authority and the actual
   impact first. With no convention, make a reversible choice. When the user
   requires stopping for want of a basis, or a real high-risk conflict exists, stop
   the affected writes and keep independent work moving — except for the paused
   task, when nothing new starts. Never migrate or unify a
   whole project on your own initiative.
   Read progressively: the Thread summary and the latest one or two units. Read
   earlier units or archived history when a concrete reason exists — conflicting
   evidence, a version question, a dependency across requests — and note that
   reason. History is located when needed, not loaded wholesale.
2. **Execute.** Carry the authorized work through to the requested result. Continue
   a Thread when the request carries the same durable goal forward on the same
   objects toward the same expected result, even when the deliverable changes form.
   Open a new Thread when the goal or the operated objects differ, including two
   requests of one category. When it is unclear, keep them apart and write one line
   of reasoning. A user who asks for a new Thread decides it. Inside a Thread, later
   requests become units and matching does not run again. An ordinary query writes
   nothing; a bounded edit changes only its own artifact. Record the request as
   `units/NN-slug/UNIT.md` when the work must stay recoverable.
   Decide a lasting file's home before it is created: its role, the directory
   that already keeps that role, and its expected lifecycle. Every lasting
   output has one clear current location — updating a result never spawns
   active copies like final-v2 or final-final; genuinely coexisting versions,
   such as published releases, are the exception. Experiments, caches and
   unpacked intermediates stay in temporary storage or the project's declared
   scratch; an intermediate needed across sessions lives in the declared
   staging place and links to its unit rather than posing as a deliverable.
   When editable source and deliverable are the same file, keep one file, not
   a classified copy.
   For a complex problem, a repeated failure or a key technical decision, first look
   for existing project experience and for mature tools, official documentation and
   peer approaches; an existing research skill may be used. Simple operations need
   no research. Prefer reversible steps, verify small before scaling, and do not
   repeat a failed attempt unchanged. When the task touches an object an earlier
   unit corrected or failed on, find that recorded experience before acting:
   apply it where it fits, and say where it does not — an earlier finding holds
   for the case it was verified in, not for every lookalike. The user's task goal
   outranks completing protocol steps.
3. **Recover and verify.** After any cross-session, account, environment or
   automated trigger, re-check the actual task identity, the authority, the inputs
   and outputs, the run state and the capabilities available right now. A checkpoint
   is a clue, not a fact. Define acceptance by the result, not by the attempt.
   Before resuming, check whether the work is already done, so no external side
   effect is repeated. For layout moves, verify both paths before and after:
   never overwrite an existing or conflicting target — stop and surface it; an
   interrupted move leaves source and target as evidence until content identity
   settles the authoritative copy, then finish or roll back rather than moving
   again; never follow symlinks or junctions, and never move or delete beyond
   the workbench root. An interruption can only rely on what already reached disk,
   so write the checkpoint before a step with an outside effect that may not
   return, rather than after it fails; on recovery read the external receipt instead of re-issuing the
   action, and treat a tool that is gone or no longer permitted as the capability
   you actually have. When a necessary condition is missing, say so instead of
   claiming to continue.
4. **Settle.** When they change, replace the Thread's current position and next
   step rather than layering a new version beside the old one, and keep the
   superseded wording in the history location the Thread already uses — linked from
   the live entry, never beside it. Rewriting the section you just edited is not
   enough: read the live entry as a newcomer would, and wherever two passages
   still give different values for the same fact, one of them is stale —
   supersede it into that history location or correct it where you find it.
   A unit keeps the request, the actual work, the key decisions, the checks
   actually run, the usable outputs, the limits and what
   remains; history is not overwritten by a later summary. Keep a failure that
   changes how the next attempt should proceed where the work already keeps such
   things: what was observed, what was assumed, what was verified, and whether the
   fix holds or is still open. Reuse existing record locations; only a verified,
   generalizable step updates an existing workflow, and a reusable tool goes where
   tools already live. A verified correction reaches every place where the same
   claim is still live, not only the record you were writing. Correcting a fact
   in a file this request already works with, which the project itself maintains,
   is ordinary upkeep — keep the superseded wording beside it. Beyond those files,
   and for any change to a convention, a scope or a published result, propose
   instead of doing it. Where you may not write at all, record the conflict where the work is
   maintained, stop relying on the stale claim, and ask for the smallest
   permission that would settle it.
   With nothing to record, write nothing. Before finishing, walk only the paths
   this round touched: new files sit in their declared roles, each result keeps
   one current location, superseded material has a stated fate, the user entry
   points at the current result, and references still resolve. Cleanup is tiered
   by evidence, not by asking every time: what you created this round that is
   reproducible and no longer needed — scratch, caches, emptied directory
   chains — is removed within the round's authorization; superseded copies are
   tidied within the tidy-up authorization when recovery is reliable (version
   control, an accepted newer copy, or a stated snapshot). User originals, sole
   evidence, unaccepted work and unknown files are never deleted or overwritten;
   when only the user can decide, ask once, in one place. Keep what rollback or
   a repair still needs. A small edit triggers no whole-tree scan, and settling
   a round does not close a Thread — only the user closes. No round owes a fixed
   set of retrospective documents.

## Status and closing

Project is ACTIVE, PAUSED or CLOSED; a Thread is ACTIVE, PAUSED or CLOSED; a unit
and a handoff outcome are DONE or PARTIAL. These are low-frequency management
intentions, not live execution monitors. `BLOCKED` is retired: new records do not
use it, and a record that already carries it stays readable without being migrated.
A finished unit leaves its Thread ACTIVE. Only the user closes a Thread, and closing
changes the authoritative status in place: units, receipts, links and history stay as
they are. A long freeze uses the same CLOSED status: the user closes the Thread, and
`archive/` stays the read-only history it already is. Reopening needs current user
authority — an old ACTIVE marker, a recurring prompt or a retrospective suggestion
does not reopen a closed Thread or Project. `archive/` stays a read-only layer:
records there are read as history and are not judged by the current format.

Only the user's explicit request sets PAUSED. On "pause the current task", stop
starting new work at once, do only safe handling of in-flight operations that
cannot be deferred, and stop or disable the current task's automation; the default
scope is that task, not the whole workbench. Set Project PAUSED or touch other
Threads only when the user explicitly pauses the whole workbench; do not treat
Project PAUSED as a live copy of Thread states or bulk-rewrite unrelated records.
If the target is ambiguous,
first stop the current execution without guessing or batch-rewriting records, then
briefly state the unresolved scope. A pause is not closing: do not open a Thread or
a unit, run a full check, write a retrospective, package or archive. Existing
position and next step are normally enough; update only the targeted management
status and the shortest record that is safe and necessary, and add nothing when the
record already says where work stopped. Tell the user briefly what actually stopped;
if in-flight operations or external schedules cannot be confirmed stopped, say so
and promise no fixed shutdown time.

Quota warnings, saved checkpoints, mid-run checks, waits for a download, timer or
trigger, an agent temporarily exiting, a dropped connection and an unexpected
interruption never set PAUSED: keep
the existing management status and record only the progress or clue the work needs.
An unexpected interruption gets no state or failure machinery of its own; on return,
check what is actually on disk and outside, then continue from there. A plain
request to resume — for example, "核实现场，恢复并继续推进任务" — verifies the scene,
authority, outputs and any outside receipt,
then restores the relevant management status and continues only the task the user
named; it does not reopen closed tasks, resume other paused tasks or repeat a side
effect that already happened. Re-enable only automation that the pause itself
stopped, never jobs that were already off. Work that is stuck and not expected to resume soon is
not a pause either: keep its status as it is, write the blocker where the Thread
already keeps it, and leave closing to the user.

## Authority and materials

Carry authorized work through to the requested result and plan on the user being
unavailable. Silence grants no new authority, and a choice made for a finished
assignment expires with it. Prefer a reversible default that preserves the original
inputs. Requirements, reference, editable source and accepted deliverable are
different roles: carry the selected version and the allowed changes downstream, and
surface a real conflict instead of replacing the baseline. When authority is
withdrawn or an input drifts, stop the affected write, keep independent work moving
and keep uncertain output isolated — except while the user has paused that task. One coordinating writer updates shared entries by
addition; owner fields and hashes are not locks, so claim no exclusivity that was
not demonstrated. Respect the user's verification limits: a critical test needs
explicit authorization unless it is already covered, and stop at the authorized
minimum closed loop.

Current task authority outranks an older plan or the convenience of keeping wording
consistent. Edit only the artifacts and records the current request authorizes;
when something outside that scope looks like it should be synchronized, propose it
instead of doing it. A verified false fact in a file this request already works with,
which the project itself maintains, is a different case: correcting it there, with
the superseded wording kept, is upkeep rather than a synchronization to propose. A published result is not rewritten for consistency — link a
supplement. A correction from the user is new evidence: record that the change came
from the user's correction rather than presenting it as the agent's own finding, and
keep the revision trail of what was published. Tell apart a corrected fact, a
requirement for this request only, a standing preference and a suggested method.
A fact and a method are checked against reality rather than obeyed — a user can be
wrong, so check it when checking is cheap. A one-off instruction stays
scoped to its request and does not become a project rule; a standing preference
goes where the project already keeps such things, not into a global law.

## Where things live

`.project` holds protocol records and coordination or startup material. Code, data,
reports and packages stay in purpose-named engineering paths outside it and are
referenced from the protocol. A result may sit beside its Thread when the user asks,
when it is a Handoff attachment, or when it is a read-only check bound to that
Thread; name the reason in the record. Skill scratch stays in temporary storage. The
user-facing entry is an index: it locates adopted deliverables, how to use them and
their limits, and carries no report body or protocol layout. Update it when delivery
changes, including remote-only delivery; users need no knowledge of the internal
layout. Keep the protocol version and internal record paths out of user-visible
results.

The layout's authority is PROJECT.md, or the engineering layout note the project
already maintains: it names real paths, their roles, the boundary between
current, historical and temporary material, and any exceptions — no file
inventory, no new registry. A non-code workbench with no existing convention can
start from four roles — `materials/` for inputs, `work/` for editable source,
`deliverables/` for current usable results, `history/` for engineering history
that must stay — creating each only when needed, and merging roles when source
and deliverable are the same file. These are role names, not required names: an
existing `src/`, `tests/`, `docs/` layout maps onto them unchanged. Default to
two-level role paths — root, role, then a necessary subclass — rather than
nesting by date, session or phase; never flatten package namespaces, build
layouts, original dataset structure or a tool's required directories.
`.project/archive/` is protocol history only, not a general destination for old
reports or outputs; engineering history follows the project's own declared
place.

## Execution transfer

Prepare a Handoff when another context needs an assignment: current context,
materials with their accepted versions, scope, finish conditions and return
location. Shared context alone needs no packet. After execution, save the Completion
beside it with actual results, checks, limits and remaining work; the coordinating
writer adopts it once. Preserve published returns and link a supplement instead of
replacing them: a correction receipt is `COMPLETION-<n>.md` beside the published
one, and any other `COMPLETION*.md` name is reported as an invalid receipt.

The receiver checks the actual project, current files and any existing return before
executing; current engineering facts and user authority outrank a snapshot. Preparing
a packet is not takeover, and a missing return proves neither execution nor success.
When a return awaits adoption, describe that actual position. Never fabricate an
interrupted executor's Completion. Before parallel work, consider writes that affect
another task's reads: downstream consumes an accepted fixed input, and until it is
ready authorize only preparation or trial with its reuse and rework limits stated.

## Unattended work

Unattended is an execution mode, not the name of any scheduler. Prefer what the
platform already provides, and read back its configuration before relying on it.

When automation, reporting or quota behaviour is in scope, state the goal, the
authorized scope, the capability test that must pass before starting, the stop
conditions, how a result is accepted and the boundary that needs a person. Keep a
trial separate from real side effects such as sending or uploading, and never report
a success that did not happen. Configuration success, execution success and
acceptance are three different facts; verify with actual output and receipts.

Identify work by task and output identity, so a repeated trigger does not send,
upload, charge, write or delete twice. Retry a bounded number of times with backoff,
and verify the result before recovering. Do not promise background behaviour the
platform does not have; when a capability is missing, save the state and degrade
honestly. Distinguish a user-requested pause, a stop, completion, quota exhaustion
and failure in prose and limits — never as a new status value, since the core's
statuses are the only ones a record may carry; quota exhaustion or a saved checkpoint
never sets PAUSED. A missing capability or permission is
reported as the real blocker it is — unattended never means hiding a safety or
permission problem. Real addresses, credentials and private material stay out of
this skill.

When a person is needed, ask once and in one place: what is true, what blocks,
what was already tried, the options with their risks, the smallest action only the
user can take, and the part that continues without them. Independent work keeps
moving while the request is open, and silence is not approval.

## Extensions

Extensions are optional and off by default. `python scripts/protocol_check.py
extensions <.project>` lists what is available and what the manifest enables; it
reads no extension body. Read an extension only when the user explicitly asks for it
or the manifest enables it — discussing a rule, installing or upgrading this skill,
or reviewing history does not enable anything. An unavailable extension never blocks
ordinary work; when one is enabled but a capability is missing, degrade honestly
instead of treating the unknown as healthy. Extensions use the core's Project,
Thread, Handoff and Completion; they add no second task registry and do not change
the core's authority or status meaning. Pause, close and withdrawn authority
outrank an extension, and a late receipt stays discoverable. Unattended work is core
behaviour; an extension only adds the platform specifics it owns.

- Codex quota rules: [extensions/quota/EXTENSION.md](extensions/quota/EXTENSION.md)
  for "请按照额度规则……" or an enabled `rules.quota`.
- WorkBuddy collaboration:
  [extensions/workbuddy/EXTENSION.md](extensions/workbuddy/EXTENSION.md) when the
  user chooses recurring Codex–WorkBuddy collaboration.

## Before delivery

Check the claims themselves: every local reference resolves from the directory of
the file containing it; a link labelled "user-facing entry" points to an index and
"current work" to an ACTIVE Thread; no skill package copy remains in the work area; a
deliverable that is a directory tree carries a placeholder, a manifest or an explicit
note that empty directories are not versionable; a record keeps one frontmatter
block, with injected metadata in a labelled appendix or a sidecar. State the version
and scope each conclusion covers, and keep file-identity checks separate from content
acceptance. Distinguish a verified defect, a suggestion and an unchecked inference;
when an adopted finding is corrected or withdrawn, keep the correction trail and
reconcile the affected conclusions. Apply rechecks to their actual impact rather than
restarting a workflow because of a result label. Counts and all-PASS summaries do not
substitute for checking the claim. Before you report a change, read back what you
claim to have changed — the files, the live entry, the deliverable index, any
receipt — and confirm each claim against what is on disk now; a claim you cannot
read back is reported as unverified, not as done. Keep a run that finished, a
result that was delivered and a result that was accepted apart: none of them
implies the next.

## Versions

Read the instance's declared version before changing records. Installing a skill
version migrates no project. An authorized upgrade keeps a recoverable snapshot of
the old version, preserves existing IDs, statuses, receipts and paths, and declares
the new version. Records written under 0.3–1.2.2 stay readable as written; a Thread
written under an instance older than 1.0 may still carry legacy `DONE` or `STOPPED`,
and `archive/` is read as history. With a known older source it reads as CLOSED.
Under 1.0+, a current `DONE`/`STOPPED` record with no `written_under` is reported as
source undeterminable: declare the actual writing version only when it is known,
never fabricate it, and do not rewrite history; if the source cannot be known, report
that compatibility error honestly. `BLOCKED` with an undeterminable source is only a
note, read as written with no declaration required; new records never use it.
