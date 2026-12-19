# File format (1.3.0)

Create files only as needed. Initialization needs the manifest, short PROJECT
background and the AGENTS pointer block, and happens only where no instance
exists: an existing instance is inherited, never initialized a second time, and a
damaged or older one is recovered compatibly rather than replaced. Engineering
layout roles are declared in PROJECT.md or the project's existing layout note —
never in the manifest and never as extra protocol records. One record
holds one frontmatter block;
metadata a platform injects belongs in a labelled trailing appendix or a sidecar,
never in a second parsed block. The checker reports a second metadata block in a
THREAD, a UNIT, a HANDOFF and every valid receipt alike; a file whose receipt name
is invalid is reported by name and its body is not checked.

```text
.project/project.yaml                              manifest: protocol version, project id/title/status
.project/PROJECT.md                                stable purpose, project-wide constraints, pointers
.project/threads/TH-NN/THREAD.md                   current goal, position, constraints, next step
.project/threads/TH-NN/units/NN-slug/UNIT.md       one bounded request each
.project/threads/TH-NN/units/NN-slug/materials/    optional attachments
.project/threads/TH-NN/handoffs/HO-NN/HANDOFF.md
.project/threads/TH-NN/handoffs/HO-NN/COMPLETION.md   after execution
.project/archive/TH-NN/                            read-only history written by earlier versions
<work-area>/<role-paths>/                          engineering files by role (materials, work,
                                                   deliverables, history) — outside .project;
                                                   roles and real paths declared in PROJECT.md
                                                   or the project's existing layout note
<work-area>/README.md                              index only
```

Two levels — Thread, then units — carry the work; a unit may hold `materials/`. A
directory under `units/` that is not `NN-slug` is reported: keep non-unit material in
`materials/` instead. `THREADS.md` is optional and derived: `python
scripts/protocol_check.py threads .project` rebuilds the list from the records
themselves, so a stale or missing index loses nothing.

## Supported input subset

`protocol_check.py` reads a deliberately small YAML subset and fails explicitly on
anything outside it, with the source and line number. Silent truncation is never a
result.

- Block mappings by indentation, and block sequences of scalars (`- value`).
- Single-line flow sequences `[a, b]` and flow mappings `{k: v}`, nestable; a quoted
  scalar inside a flow collection may contain `#`.
- Scalars: plain, single-quoted (`''` escapes a quote) and double-quoted with
  `\\ \" \/ \n \r \t \b \f \0 \uXXXX`. An unknown escape is an error.
- Comments: a whole-line `#`, or a trailing ` #` outside quotes. A `#` with no
  preceding space stays part of the value.
- Every scalar stays a string; no type inference. `true`, `14` and `null` read as
  those texts.
- Explicit failures: tab indentation, anchors, aliases, tags, block scalars (`|`,
  `>`), a document separator inside a record, a mapping written inline inside a
  sequence item, a multi-line plain scalar, `key:value` without a space, a
  non-mapping top level, an unterminated quote or flow collection, and a duplicate
  key at any level.
- A value containing `: ` must be quoted.

A record file that cannot be read or parsed is reported, not skipped. In the body,
a block counts as injected metadata only when a column-zero `---` pair wraps lines
that are all `key: value`; an indented code sample, a horizontal rule around prose,
an unterminated block and a block containing a non-key line do not count. An
unclosed code fence does not hide anything after it. The delimiters are compared
ignoring surrounding whitespace, so `--- ` cannot be used to slip a block past the
check. A block that also contains a comment line or an indented key is not detected;
keep injected metadata in a labelled appendix or a sidecar instead of relying on the
checker to catch every shape.

## Identity and state

```yaml
protocol: {name: project-protocol, version: '1.3.0'}
project: {id: stable-project-id, title: Project title, status: ACTIVE}
```

Project status is ACTIVE, PAUSED or CLOSED. PROJECT holds stable purpose, scope and
project-wide constraints with their source and scope, plus pointers to maintained
work and the user-facing index; live progress stays at the records that own it.

A current fact lives in one place. When it is superseded, replace the entry and keep
the history it came from, so a reader of the entry never meets two live versions of
the same state. Replacing the section you just edited does not make the entry
single-valued: before reporting, look through the whole live entry for a second
statement of the same fact and move the stale one into the history location. A
verified correction also reaches a claim that is still live somewhere else — a
workflow, a constraint, a tool note: a corrected fact is written there with the
superseded wording kept, while a changed convention, scope or published result is
proposed rather than made. Where the file may not be written at all, record the
conflict where that work is maintained and stop using the stale claim. Routine
repeat checks may be merged into what already exists; an
anomaly keeps enough evidence to reproduce it. A patrol or scheduled trigger inside
one long batch does not create a unit by itself — a request or a result with its own
value does.

THREAD frontmatter: `id` (matching its directory), `title`, `status`
(ACTIVE | PAUSED | CLOSED). Optional: `goal`, `objects`, `type` as a narrowing hint
only, `continuation_of`, `owner`, and `written_under` — the instance version that
wrote this record, used to decide whether a retired or legacy status is legitimate.
The body holds the goal and its finish conditions, the current position with links to
the latest units, effective constraints, the next step, and `## Goal history` when the
goal was refined. Section names may vary.

UNIT frontmatter: `id` (the two digits of its directory), `title`, `status`
(DONE | PARTIAL), `thread` (the Thread that owns it). Optional `written_under`,
used the same way as on a Thread. The body states the
request, the actual work, checks actually run, usable outputs and limits, and what
remains. Two units in one Thread may not share a number. A unit stays a readable
account: when a failure changes how the next attempt should proceed, the unit — or
whatever the work already uses for that — keeps what was observed, what was assumed,
what was verified and whether the fix holds, says whether a change came from the
user's correction or from the agent's own finding, and states the scope in which
the lesson was verified so a later reader can tell where it still applies.

HANDOFF frontmatter: `id: <thread-id>/<handoff-id>`, `project_id`. Its body gives the
assignment, sufficient context and constraints, needed materials with accepted
versions, finish conditions, the return location and the coordinating writer.
COMPLETION frontmatter: `handoff: <thread-id>/<handoff-id>`, matching `project_id`,
`outcome: DONE | PARTIAL`, optionally `written_under`. It is a receipt: an outcome describes the
assignment, not acceptance of everything inspected. A correction is a new
`COMPLETION-<n>.md` beside the published one. Those two names, matched
case-sensitively on every platform, are the only receipts. Any other file whose name
begins with `COMPLETION` and ends with `.md`, in any letter case, is reported as an
invalid receipt name and is not listed as a return — nothing that looks like a
receipt disappears silently. Do not rename a published receipt to satisfy the check:
report it to the user, who decides whether to rename it or to record the exception.

Status values are checked per level, and an unknown value is an error rather than a
warning. A non-string status is an error. Statuses are low-frequency management
marks, not live execution state. `PAUSED` is set only at the user's explicit request
for a temporary pause, defaults to the current task, and never results from a quota
warning, checkpoint, mid-run check, wait, agent exit, dropped connection or
unexpected interruption. `BLOCKED` is retired for new records on a
Thread, a unit and a handoff outcome: a record that already carries it stays valid
when it declares an older `written_under` or the instance is older. When the source
cannot be determined it is reported as a note and read as written — no declaration
is required and no record is rewritten. A unit finishing never
changes its Thread's status. `project_id` on a HANDOFF and on every COMPLETION must
equal the manifest's `project.id`; agreeing with each other is not enough.

## IDs

New Thread IDs run `TH-01`…`TH-99`; Handoff IDs run `HO-01`…`HO-99` within their
Thread. Before allocating, scan `threads/` and `archive/`: an archived ID still
occupies its slot, an archived Thread's handoffs still occupy theirs, and an
existing `HO-001` keeps its ID and occupies `HO-01`. IDs are never reused, including
after a close. When the range is exhausted the checker fails and the user decides;
allocation is a read followed by a write and is not an atomic claim.

## Closing and continuing

Closing a Thread changes its status in the authoritative record and nothing else: no
directory moves, no history is rewritten, links keep resolving, and later work sets
the status back to ACTIVE. A user-requested pause changes only the targeted
management status and what is necessary for a safe stop: no directory moves,
history rewrite, new unit, new procedural checkpoint, full check, archive or
bulk-rewrite of unrelated records. Existing position is reused when sufficient;
only the shortest safe note and any task-specific automation stop are added when
needed. Resuming verifies the scene, restores the relevant management status to
ACTIVE and continues only the task the user named — not closed tasks or unrelated
paused tasks. It re-enables only automation that the pause itself stopped, never
jobs that were already off. `archive/` stays the
read-only layer that earlier versions
wrote; reference it, never edit it, and do not judge it by the current format. When
one ID exists under both `threads/` and `archive/`, the record under `threads/` is
current and the archived one is its baseline. When an ID exists only under
`archive/`, continue it by creating `threads/<same-id>/THREAD.md` with
`continuation_of` and a link to the archived record, and record the old-to-new
location mapping; the archived directory is neither moved nor rewritten. A late
Completion is located by its handoff directory and adopted once.

## References and checks

Local references resolve relative to the directory of the file that contains them: a
link in `.project/PROJECT.md` reaches the work-area root with `../` and archived
history with `archive/TH-NN/…`. Optional titles, angle brackets, anchors, external
schemes and `{{placeholder}}` tokens are not local targets; a link inside a fenced
code block is an example, not a reference.
`python scripts/protocol_check.py links <file>` reports each target, whether it
exists and, for a record, its status; whether a link plays the role its label claims
is a judgement made from those facts.

Commands: `threads`, `thread`, `units`, `links`, `next-id`, `handoff`, `project`,
`extensions`, and the compatibility entry `quota`. Exit code 0 means the checked
facts hold, 1 means a checked fact failed, 2 means the command or path could not be
used. `threads` exits 1 when any listed record is missing or unparseable. All
commands are read-only. A manifest that cannot be read or parsed fails the command
instead of being read as "nothing enabled".

## Extensions

Extensions live beside the core in the skill package, not in the project:

```text
extensions/quota/EXTENSION.md          opt-in body, read only when enabled
extensions/quota/quota_check.py        deterministic facts for that extension
extensions/workbuddy/EXTENSION.md      opt-in body, read only when enabled
references/quota.md                    compatibility pointer to the extension
references/workbuddy.md                compatibility pointer to the extension
```

An extension may read the manifest, the current Thread, units, handoffs and returns.
The core never reads an extension body and holds no extension semantics. A project's
manifest keeps the optional `rules.<name>` mapping; `enabled: true` is the only thing
that enables an extension, and an absent rule or `enabled: false` does nothing. Each
`rules.<name>` entry must itself be a mapping: a scalar entry is a malformed
configuration and fails the command, rather than being read as "not enabled", and
because the whole `rules` block is validated, one malformed entry fails every
extension entry point. An entry written with no value (`quota:`) counts as absent.

## Compatibility

Records written under 0.3–1.2.2 keep their content, IDs and paths. `BLOCKED` is
retired in 1.2.1: a record with a known older source (`written_under` earlier than
1.2.1, or an instance older than 1.2.1) stays valid; an existing record carrying it with an undeterminable
source is read as written and reported only as a note, never migrated or forced to
declare a version. A Thread without
`units/` is complete and valid; units arrive as requests do. Thread status `DONE` or
`STOPPED` reads as CLOSED when the record itself declares an older `written_under`,
when the instance version is older than 1.0, or when the record sits under
`archive/`. Under a 1.0+ instance, a current record that carries a legacy status
without declaring `written_under` is reported as "source undeterminable": declare
the actual version that wrote it only when known — never fabricate it — and do not
rewrite the record. If the source cannot be known, the error and this narrower
compatibility limit remain; it is not treated like `BLOCKED` and is not claimed as
fully compatible. When the instance version
cannot be determined, that is reported rather than assumed. Records under `archive/`
are read-only history: a record there that the current parser cannot read is
reported as a note, not as a format error. Earlier fields such as `type`, `scope`,
`latest_unit`, `latest_handoff`, `request_source`, `keywords`, `deliverable` and
thread-level `materials/` stay readable and optional; the list is illustrative, not
exhaustive. An existing `THREADS.md` is a derived index, not a state store. Nothing
migrates automatically and no published receipt is rewritten.

## Skeletons

```markdown
<!-- threads/TH-NN/THREAD.md -->
---
id: "{{TH-NN}}"
title: "{{one durable goal}}"
status: "{{ACTIVE | PAUSED | CLOSED}}"
---
## Goal
{{goal and finish conditions; keep earlier wordings under Goal history}}
## Position
- Latest units: [{{NN-slug}}](units/{{NN-slug}}/UNIT.md)
- Effective constraints (source and scope): {{...}}
## Next
{{next action, or the terminal result}}
```

```markdown
<!-- units/NN-slug/UNIT.md -->
---
id: "{{NN}}"
title: "{{bounded request}}"
status: "{{DONE | PARTIAL}}"
thread: "{{TH-NN}}"
---
## Request
{{what was asked and its authorized scope}}
## Work
{{what was done; link engineering results rather than copying them}}
## Checks
{{commands or assertions actually run, with results}}
## Result and remaining
{{usable outputs and versions, known limits, what is still open}}
## What a failure taught
{{optional; only when it changes how the next attempt proceeds: what was observed,
what was assumed, what was verified, whether the fix holds or is still open,
whether a change came from the user's correction or from the agent's own finding,
and the scope in which the lesson was verified}}
```

## Entry point

[../templates/AGENTS.bootstrap.md](../templates/AGENTS.bootstrap.md) is the pointer
block that makes this protocol discoverable from a project's agent instructions.
