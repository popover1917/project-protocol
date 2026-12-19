# 扩展 · WorkBuddy 协作（opt-in）

本文件是**扩展正文**，不是核心的一部分。核心平台无关，不依赖本文件，也不要求读它。

## 扩展契约

- **启用**：仅当用户选择循环式 Codex–WorkBuddy 协作时读取本文件。它不授予创建、启用、
  暂停或修改自动化的任何权限。未启用时正常业务路径不读本文件、不新增扩展记录。
- **按需加载**：核心只在 `extensions/workbuddy/` 下保留这一处入口。本扩展没有确定性脚本：
  身份、权限、触发与回执的区分属于语义判断，交给 Agent 按下述规则执行。
- **复用核心状态**：使用既有 Thread、Handoff、Completion 与协调者验收流程；不另建状态
  注册表，也不要求额外的资格文件结构。
- **不改变核心语义**：本扩展不改变核心的授权含义与状态语义；用户停止与项目关闭优先于
  旧角色权限与循环提示。
- **能力缺失时诚实降级**：平台工具不可用或结果不可确认时，保留实际结果与未完成清理，
  不循环重试、不伪造回执、不把配置证据当作执行证据。
- **兼容**：旧路径 `references/workbuddy.md` 保留为指向本文件的指针。

---

# WorkBuddy (optional)

Read this reference only when the user chooses recurring Codex–WorkBuddy
collaboration. It grants no authority to create, enable, pause or change automations.
Use the existing Thread, Handoff, Completion and coordinating writer's acceptance
process. Keep operating details in the project's maintained materials; no additional
state registry or mandatory qualification-file schema is required.

## Entry and identity

Confirm the actual project root, manifest identity, current Thread and assigned role.
Locate any valid existing task definition and its real ID. Distinguish that definition
from an actual run or instance, and the assignment from each execution attempt.
Record available runtime identity and leave unavailable identity explicitly unknown.
Names and conventional run-directory names do not establish identity.

Keep configuration evidence, actual trigger evidence and execution results separate.
A saved schedule or a plausible next-trigger time does not prove that execution
started or succeeded. Preserve the actual tool result and its limits when configuration
is part of an authorized assignment.

Separate first-time ordinary-session setup from the continuing prompt. An ordinary
session may configure an authorized entry and execute a specifically assigned first
package without claiming a scheduled trigger. Choose one execution channel for that
first package; do not dispatch it through both an ordinary session and a schedule.
The continuing prompt should locate current role permission and the current Handoff,
rather than embed an old package.
Reuse a valid existing entry by default. Configure, replace or resume it only within
current authority; historical settings do not authorize restoration.

## Permission and claiming work

Read the role's current permission, fixed inputs, bounded read/write scope and return
location before executing. A recurring trigger is an opportunity to check permission,
not permission itself. Existing legitimate execution or a returned result awaiting
acceptance does not become a new assignment on the next trigger.

Distinguish a bounded business assignment from an ongoing role, with their lifetimes
and exit conditions clear in current work. Finishing a package need not end the role;
a standing role does not renew completed business. User stop and Project closure
outrank old role permissions and recurring prompts.

Confirm claiming and overlap-control capabilities against the actual platform and
filesystem. Preserve existing legitimate assignment and execution evidence rather
than overwrite it during a repeated trigger. Owner fields, hashes and memory are not
strong locks; a check followed by a write does not establish atomic claiming. Do not
promise strict at-most-once execution without demonstrated support. Reusing a
STARTED or claim record does not grant a new attempt or new execution authority.

Before a consequential save, recheck current authority and affected inputs. On
conflicting identity, revoked permission or input drift, stop the affected formal
write, preserve later legitimate work and keep uncertain output isolated. Return the
specific conflict to the coordinator instead of inventing a global ownership system.

## Quiet checks and uncertain execution

With no eligible assignment, read only the necessary current permission and finish
the check. Do not scan broad history, repeatedly compare an unchanged fixed prompt,
rehash unrelated artifacts or append empty polling logs and memory entries.
If the runtime requires memory, keep only the information needed for continuity.
Unchanged state creates no new coordination event requiring another party's
acknowledgment.

When execution activity remains unconfirmed, use the project's agreed observation
boundary for one limited diagnosis. Check only the bound run, necessary artifacts
and available existing platform results. Do not infer failure or exit from silence,
unchanged timestamps or an enabled definition, and do not automatically redispatch.
This reference sets no universal waiting threshold.

A separate truthful diagnosis may return to the coordinator when the original
executor cannot provide Completion. Identify known facts and missing evidence; do
not fabricate its receipt. Before recovery writes affected shared files, establish
that the previous writer has stopped and reconcile current and later work; otherwise
keep outputs isolated. Continue under a new coordinator-authorized assignment.
This process does not repair quota limits or guarantee future platform capacity.
For user-enabled Codex quota protection, use the [quota extension](../quota/EXTENSION.md). Its
thresholds and recovery schedule do not govern WorkBuddy's independent account.

## Business return and configuration closeout

Return business results through Completion. Record configuration cleanup separately
from business completion and acceptance. A pause response and configuration readback
establish configuration evidence, not termination of an already running instance.
Report the available stop evidence independently.

Keep a later cleanup return discoverable through the original Thread's maintained
return location, including after archival. The coordinating writer reconciles and
adopts it once without reopening completed business or replaying its assignment.
When a configuration tool fails, preserve the actual result and outstanding cleanup;
do not cycle through retries, replacements or platform experiments to obtain a
successful-looking status.
