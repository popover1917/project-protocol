# Project Protocol

[English](README.md) · [技能入口](skills/project-protocol/SKILL.md) · 当前版本 **0.8.1**

让工程工作跨 Agent、会话和时间继续的轻量 **Agent Skill**。只保存恢复工作所需的项目背景、当前工作与实际交接结果，支持工程接续、上下文恢复和多 Agent 交接。

普通查询和局部小修改无需创建协议记录。

## 本版改进

0.8.1 收紧了无人值守执行与连续性维护的规则：

- **执行请求默认无人值守**：把已授权的工作推进到所要求的结果。发起询问前先核对当前请求、适用项目规则与此前决定的范围；仅限某次已完成任务的选择随该范围失效，持续性限制和明确批准点仍然有效。
- **可逆的替代方案**：工具不可用或输入不完整时，采用满足同一要求的已授权替代方式；让不受阻的工作继续推进。若确实无法推进，保存实际产出、阻塞点与可恢复的下一步。用户沉默不授予新权限。
- **唯一维护入口**：AGENTS、PROJECT、定位文件与启动消息指向被维护的工作，不重复实时进度或任务指令；工作变化时要同步校正受影响条目，并把已发布的交接与回执保留为历史。
- **用户可见的交付入口**：用已有的 README、目录页或应用定位已采纳的产物，说明用法并保留相关限制（含仅远程交付的位置）；交付变化时更新它。
- **协议材料随 Thread 或 Handoff 保存**：`.project` 同时容纳指派、协调与连续性材料（含实质性启动说明）；交接可附带必要材料，工程结果仍留在工程路径。
- **回执先核对再执行**：接收方先核对真实项目、当前文件与已有回执；已有回执是核对而非重放，缺失回执既不代表已执行也不代表成功。协调者负责实际开始、回收、采纳、集成与可用交付；更正或续作时保留已发布回执并链接新的补充。
- **两位数字 ID**：新建 Thread / Handoff 使用 `TH-01` / `HO-01` 形式；已结束 Thread 归档到 `.project/archive/<thread-id>/`。0.3–0.8 的既有记录可保留内容与 ID。
- **约束来源与范围**：改变方向或阻断执行的约束要保留来源（用户要求、外部要求、项目选择、工具限制或未知事实）与范围；建议与示例不会自动变成强制门槛。

可安装技能仍为十个文件。`SKILL.md`、`references/format.md` 与五个模板按 0.8.1 更新；`references/quota.md`、`references/workbuddy.md`、`agents/openai.yaml` 与 0.7 字节一致。

## 从 0.7 升级

安装技能不会初始化或迁移项目。经授权升级时，先保留旧实例的可恢复快照，保留有用身份与工作，再在 `.project/project.yaml` 中声明 `version: '0.8.1'`。0.3–0.8 的既有记录可保留内容与 ID；归档已结束 Thread 时不改写旧回执。0.7 技能仍可从本仓库历史恢复（提交 `531105b72d8966ec508ad67a346068cf2e8d76c2`）。

## 安装

使用 [Skills CLI](https://github.com/vercel-labs/skills) 为 Codex 全局安装：

```bash
npx skills add popover1917/project-protocol --skill project-protocol -a codex -g
```

去掉 `-g` 可安装到当前项目；使用 `--list` 可先查看仓库提供的技能。其他 Agent 可通过 `-a` 选择。

也可以在 Codex 中直接请求内置技能安装器：

```text
$skill-installer install https://github.com/popover1917/project-protocol/tree/main/skills/project-protocol
```

手动安装时，克隆本仓库，仅将 `skills/project-protocol/` 整个文件夹复制到 Agent 的技能目录，保留名称 `project-protocol` 和内部所有子目录。

安装技能不会初始化或迁移已有项目，需要时另行明确提出。

## 使用

可以直接提出：

```text
使用 project-protocol，为当前仓库初始化可持续接续的项目状态。
```

```text
使用 project-protocol，读取当前项目文件并继续 TH-01。
```

```text
使用 project-protocol，为另一位 Agent 准备执行交接，明确 Completion 保存位置。
```

协议只保留四个概念：

| 概念 | 用途 |
| --- | --- |
| Project | 稳定的项目背景与身份 |
| Thread | 当前目标、实际位置、约束、下一步与结束条件 |
| Handoff | 实际转交给另一上下文的任务 |
| Completion | 执行者的结果、检查、限制与剩余工作 |

连续性记录保存在 `.project/`。代码、文档和工程结果保留在各自维护的位置。已结束 Thread 连同交接一起移入 `.project/archive/`；协调者维护共享当前状态，各执行者保存自己的 Completion。

创建记录时按需查看[格式与模板](skills/project-protocol/references/format.md)。仅在采用 Codex–WorkBuddy 周期协作时读取 [WorkBuddy 参考](skills/project-protocol/references/workbuddy.md)；该参考不安装或配置 WorkBuddy。

## 可选 Codex 额度保护

额度规则默认关闭，仅适用于 Codex。提出“请按照额度规则继续这个项目”，可在当前项目的 `.project/project.yaml` 中启用 `rules.quota.enabled: true`；提出“关闭额度规则”会在相同范围将其关闭为 `false`。安装、升级或阅读这里的示例不会启用规则。

默认在任一适用额度剩余 **≤14%** 时开始收尾；持续工作期间，在安全检查点检查，间隔最长 **5 分钟**。全部适用额度健康时继续执行已授权工作。恢复唤醒安排在触线窗口的实际重置时间后 **5 分钟**；多个窗口触线时取最晚重置时间。用户可以覆盖这些参数。这是执行约定，不是平台硬中断。

只有实际调度工具可用且获准时，才安排唯一的本范围恢复唤醒；恢复前重新检查规则开关、当前授权及实际额度。范围、未知读数和恢复条件见[额度规则参考](skills/project-protocol/references/quota.md)。

## 目录与验证范围

可安装的技能位于 `skills/project-protocol/`，共十个文件：`SKILL.md`、Codex 元数据、三个按需参考和五个模板。额度参考为 `references/quota.md`，沿用 0.6。根目录说明不属于安装必需文件。

本次公开发布为 0.8.1 技能内容。检查范围限于文件保存读回与 blob SHA 字节级核对，未运行行为测试、安装演练或 Fresh Agent 验证。

## 检索

可使用 `project-protocol`、`Agent Skill`、`Codex`、`project continuity`、`agent handoff` 等关键词检索。公开仓库不等于已被第三方技能目录收录；[skills.sh FAQ](https://www.skills.sh/docs/faq)说明了基于安装使用统计的发现机制。

目录与安装方式参考 [Anthropic 技能仓库](https://github.com/anthropics/skills)及 [Vercel Skills CLI 文档](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)。

## 许可

本次公开发布暂不附带许可证文件。
