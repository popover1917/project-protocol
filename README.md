# Project Protocol

[简体中文](README.zh-CN.md) · [Skill instructions](skills/project-protocol/SKILL.md) · Version **0.8.1**

An **Agent Skill** for keeping engineering work recoverable across agents and sessions. Maintain a small amount of project context, resume current work, and exchange execution handoffs with durable results.

Use it for project continuity, session recovery, agent handoffs, and ongoing engineering work. Ordinary questions and bounded edits need no protocol records.

## What's changed in 0.8.1

0.8.1 tightens unattended execution and continuity hygiene:

- **Unattended execution is the default for an execution request.** Carry authorized work through to the requested result. Before asking, check the current request, applicable project rules and earlier decisions. A choice limited to a finished assignment expires with that scope; an ongoing restriction or explicit approval point still applies.
- **Reversible alternatives.** If a tool is unavailable or an input is incomplete, use an authorized alternative that meets the same requirement. Keep independent work moving; if nothing can proceed, save the actual outputs, the blocker and the next resumable step. User silence grants no new authority.
- **Single maintained entry points.** AGENTS, PROJECT, locators and startup messages point to maintained work instead of repeating live progress or assignment instructions. Reconcile affected current entries; preserve published assignments and returns as history.
- **A user-facing delivery entry.** Use an existing README, directory page or application to locate adopted deliverables, explain how to use them and retain relevant limits, including remote-only locations. Keep it current when delivery changes.
- **Protocol materials stay with their Thread or Handoff.** `.project` also holds assignment, coordination and continuity materials, including substantive startup instructions; necessary transfer attachments may accompany a Handoff. Engineering results stay in engineering paths.
- **Return reconciliation.** A receiver checks the actual project, current files and existing return before executing; an existing return is reconciled rather than replayed. A missing return establishes neither execution nor success. The coordinator owns start, return, adoption, integration and usable delivery; preserve published returns when correcting or continuing them.
- **Two-digit IDs.** New Thread and Handoff IDs use `TH-01` / `HO-01` style; ended Threads archive to `.project/archive/<thread-id>/`. Existing 0.3–0.8 records can keep their content and IDs in 0.8.1.
- **Constraint provenance.** Constraints that change direction or block execution retain their source (user requirement, external requirement, project choice, tool limitation or unknown fact) and scope. Recommendations and examples do not create new mandatory gates.

The installable skill still contains ten files. `SKILL.md`, `references/format.md` and five templates were updated for 0.8.1; `references/quota.md`, `references/workbuddy.md` and `agents/openai.yaml` are unchanged from 0.7.

## Upgrading from 0.7

Installing the skill does not initialize or migrate projects. For an authorized upgrade, retain a recoverable snapshot of the old instance, preserve useful identity and work, then declare `version: '0.8.1'` in `.project/project.yaml`. Existing 0.3–0.8 records can keep their content and IDs; archive ended Threads without rewriting old receipts. The 0.7 skill remains recoverable from this repository's history (commit `531105b72d8966ec508ad67a346068cf2e8d76c2`).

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

For manual installation, clone this repository and copy **only** `skills/project-protocol/` into your agent's skills directory as `project-protocol/`. Keep its `references/`, `templates/`, and `agents/` directories together with `SKILL.md`.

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
├── agents/openai.yaml
├── references/
│   ├── format.md
│   ├── quota.md
│   └── workbuddy.md
└── templates/
    ├── AGENTS.bootstrap.md
    ├── COMPLETION.md
    ├── HANDOFF.md
    ├── PROJECT.md
    └── THREAD.md
```

The installable skill contains ten files. It uses the `SKILL.md` Agent Skills format and includes Codex UI metadata. This repository publishes the 0.8.1 skill and installation documentation. Publication checks cover file readback and byte-level blob SHA verification; behavioral tests, installation trials, and fresh-agent validation have not been run.

## Discovery

Find this repository by `project-protocol`, `Agent Skill`, `Codex`, `project continuity`, or `agent handoff`. Publishing a repository does not guarantee immediate indexing by external skill directories. [skills.sh](https://www.skills.sh/docs/faq) documents its installation-based discovery process.

Directory and installation conventions follow the maintained [Anthropic Skills examples](https://github.com/anthropics/skills) and [Vercel Skills CLI documentation](https://github.com/vercel-labs/skills/blob/main/docs/commands.md).

## License

No license file is included in this release.
