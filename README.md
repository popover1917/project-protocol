# Project Protocol

[简体中文](README.zh-CN.md) · [Skill instructions](skills/project-protocol/SKILL.md) · Version **1.3.0**

An **Agent Skill** for keeping engineering work recoverable across agents and sessions. Maintain a small amount of project context, resume current work, and exchange execution handoffs with durable results.

Use it for project continuity, session recovery, agent handoffs, and ongoing engineering work. Ordinary questions and bounded edits need no protocol records.

## What's new in 1.3.0

1.3.0 makes project state recoverable without silently migrating legacy records:

- **Explicit lifecycle semantics.** Project and Thread statuses are `ACTIVE`,
  `PAUSED` or `CLOSED`; units and handoff outcomes are `DONE` or `PARTIAL`.
  `BLOCKED` is retired for new records.
- **Legacy compatibility.** Records from 0.3–1.2.2 keep their IDs, paths and
  content. Legacy `DONE`/`STOPPED` Thread states are interpreted as `CLOSED` only
  when their older provenance is established; unknown provenance is not invented.
- **Strict, read-only validation.** `protocol_check.py` checks record structure,
  status, IDs, links and derived indexes, and reports malformed input rather than
  silently skipping it.
- **Clearer work boundaries.** The protocol separates project background, active
  Threads, bounded units, execution handoffs and their returns; archives remain
  read-only history, and extensions remain opt-in.

The installable package is synchronized to the 1.3.0 source under
`skills/project-protocol/`. The four standalone record templates from 0.8.1 are no
longer part of the installed package; see the current [format reference](skills/project-protocol/references/format.md).

## Previous release: 0.8.1

0.8.1 tightened unattended execution and continuity hygiene:

- **Unattended execution is the default for an execution request.** Carry authorized work through to the requested result. Before asking, check the current request, applicable project rules and earlier decisions. A choice limited to a finished assignment expires with that scope; an ongoing restriction or explicit approval point still applies.
- **Reversible alternatives.** If a tool is unavailable or an input is incomplete, use an authorized alternative that meets the same requirement. Keep independent work moving; if nothing can proceed, save the actual outputs, the blocker and the next resumable step. User silence grants no new authority.
- **Single maintained entry points.** AGENTS, PROJECT, locators and startup messages point to maintained work instead of repeating live progress or assignment instructions. Reconcile affected current entries; preserve published assignments and returns as history.
- **A user-facing delivery entry.** Use an existing README, directory page or application to locate adopted deliverables, explain how to use them and retain relevant limits, including remote-only locations. Keep it current when delivery changes.
- **Protocol materials stay with their Thread or Handoff.** `.project` also holds assignment, coordination and continuity materials, including substantive startup instructions; necessary transfer attachments may accompany a Handoff. Engineering results stay in engineering paths.
- **Return reconciliation.** A receiver checks the actual project, current files and existing return before executing; an existing return is reconciled rather than replayed. A missing return establishes neither execution nor success. The coordinator owns start, return, adoption, integration and usable delivery; preserve published returns when correcting or continuing them.
- **Two-digit IDs.** New Thread and Handoff IDs use `TH-01` / `HO-01` style; ended Threads archive to `.project/archive/<thread-id>/`. Existing 0.3–0.8 records can keep their content and IDs in 0.8.1.
- **Constraint provenance.** Constraints that change direction or block execution retain their source (user requirement, external requirement, project choice, tool limitation or unknown fact) and scope. Recommendations and examples do not create new mandatory gates.

The 0.8.1 skill remains available in repository history. Its release updated
`SKILL.md`, `references/format.md` and five templates; `references/quota.md`,
`references/workbuddy.md` and `agents/openai.yaml` were unchanged from 0.7.

## Upgrading from 0.8.1 or earlier

Installing the skill does not initialize or migrate projects. For an authorized
upgrade, retain a recoverable snapshot, preserve existing IDs, paths, statuses and
receipts, then declare `version: '1.3.0'` in `.project/project.yaml`. Records from
0.3–1.2.2 remain readable. Interpret `DONE` or `STOPPED` as `CLOSED` only when the
legacy source is established (or the record is archived); keep legacy `BLOCKED`
readable without using it for new records. Never invent `written_under` to resolve
unknown provenance. The 0.8.1 skill remains recoverable from this repository's
history (commit `6025a969b1f3b96324efc9c771979510da814341`).

## Install

With the [Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add popover1917/project-protocol --skill project-protocol -a codex -g
```

Omit `-g` for a project installation. Use `--list` to inspect available skills before installing. The CLI supports other agents; select your agent with `-a`.

In Codex, you can instead ask its built-in skill installer:

```text
$skill-installer install https://github.com/popover1917/project-protocol/tree/main/skills/project-protocol
```

For manual installation, clone this repository and copy **only** `skills/project-protocol/` into your agent's skills directory as `project-protocol/`. Keep all of its subdirectories (`agents/`, `extensions/`, `references/`, `scripts/` and `templates/`) together with `SKILL.md`.

Installing the skill does not initialize or migrate existing projects. Ask the agent to do that explicitly when needed.

## Use

Example requests:

```text
Use project-protocol to initialize durable project state for this repository.
```

```text
Use project-protocol to continue TH-01 from the current project files.
```

```text
Use project-protocol to prepare a handoff for another agent and specify where to return Completion.
```

The skill keeps four concepts:

| Concept | Purpose |
| --- | --- |
| Project | Stable background and project identity |
| Thread | Current goal, actual position, constraints, next step, and finish conditions |
| Handoff | An actual assignment transferred to another context |
| Completion | The executor's results, checks, limits, and remaining work |

Continuity records live under `.project/`. Engineering code, documents, and results stay in their normal locations. Ended Threads move together with their handoffs to `.project/archive/`. One coordinator maintains shared current state; executors return their own Completion.

See the [file format and templates](skills/project-protocol/references/format.md) when creating records. Read the [optional WorkBuddy reference](skills/project-protocol/references/workbuddy.md) only for Codex–WorkBuddy scheduled collaboration; it does not install or configure WorkBuddy.

## Optional Codex quota protection

Quota protection is disabled by default and applies only to Codex. Ask “请按照额度规则继续这个项目” to enable it for the current project (`rules.quota.enabled: true` in `.project/project.yaml`); “关闭额度规则” disables it in the same scope (`false`). Installing, upgrading, or reading these examples does not enable the rule.

Defaults: begin wrap-up when any applicable remaining limit is **at or below 14%**; check at safe checkpoints no more than **5 minutes** apart during continuous work. While all applicable limits remain healthy, continue authorized work. A recovery wake targets the triggering window's actual reset plus **5 minutes**; when several windows trigger, use the latest reset. Users may override these parameters. This is an operating agreement, not a platform-enforced hard interrupt.

Arrange one scoped recovery wake only when a real scheduling tool is available and allowed. Before resuming, recheck the enabled rule, current authority, and actual capacity. See the [quota reference](skills/project-protocol/references/quota.md) for scope, unknown readings, and recovery gates.

## Repository layout

```text
skills/project-protocol/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── extensions/
│   ├── quota/
│   │   ├── EXTENSION.md
│   │   └── quota_check.py
│   └── workbuddy/EXTENSION.md
├── references/
│   ├── format.md
│   ├── quota.md
│   └── workbuddy.md
├── scripts/
│   └── protocol_check.py
└── templates/AGENTS.bootstrap.md
```

The installable skill contains ten files: `SKILL.md`, Codex UI metadata, two
optional extensions, three references, the read-only checker, and the AGENTS
bootstrap pointer. It uses the `SKILL.md` Agent Skills format. The 1.3.0 source
package is published here with English and Chinese installation documentation.
Publication verification records exact file identity and SHA-256 checks; no
interactive installation or fresh-agent trial is claimed.

## Discovery

Find this repository by `project-protocol`, `Agent Skill`, `Codex`, `project continuity`, or `agent handoff`. Publishing a repository does not guarantee immediate indexing by external skill directories. [skills.sh](https://www.skills.sh/docs/faq) documents its installation-based discovery process.

Directory and installation conventions follow the maintained [Anthropic Skills examples](https://github.com/anthropics/skills) and [Vercel Skills CLI documentation](https://github.com/vercel-labs/skills/blob/main/docs/commands.md).

## License

No license file is included in this release.
