# Project Protocol

[English](README.md) · [技能入口](skills/project-protocol/SKILL.md) · 当前版本 **1.3.0**

让工程工作跨 Agent、会话和时间继续的轻量 **Agent Skill**。只保存恢复工作所需的项目背景、当前工作与实际交接结果，支持工程接续、上下文恢复和多 Agent 交接。

普通查询和局部小修改无需创建协议记录。

## 1.3.0 更新

1.3.0 明确了项目状态语义与旧记录兼容规则，不会静默迁移既有内容：

- **明确状态语义**：Project 和 Thread 使用 `ACTIVE`、`PAUSED`、`CLOSED`；Unit 与 Handoff outcome 使用 `DONE` 或 `PARTIAL`。新记录不再使用 `BLOCKED`。
- **旧记录兼容**：0.3–1.2.2 记录保留原 ID、路径和内容；只有确认旧来源时，旧 Thread 的 `DONE` / `STOPPED` 才按 `CLOSED` 读取，不推测未知来源。
- **严格只读校验**：`protocol_check.py` 检查结构、状态、ID、链接和派生索引；遇到损坏输入会明确报告，不会静默跳过。
- **清晰工作边界**：Project 背景、活动 Thread、有限 Unit、执行 Handoff 与回执各有归属；归档只读，扩展默认关闭。

可安装包已与 `skills/project-protocol/` 下的 1.3.0 源同步。0.8.1 的四个独立记录模板不再属于当前安装包；请以[当前格式参考](skills/project-protocol/references/format.md)为准。

## 0.8.1 历史说明

0.8.1 收紧了无人值守执行和连续性维护规则，包括可逆替代方案、单一维护入口、用户可见交付索引、交接回执核对、两位数字 ID，以及约束来源与范围记录。旧版仍保存在 Git 历史中。

## 从 0.8.1 或更早版本升级

安装技能不会初始化或迁移项目。经授权升级时，保留可恢复快照及既有 ID、路径、状态和回执，再在 `.project/project.yaml` 中声明 `version: '1.3.0'`。0.3–1.2.2 记录继续可读。只有确认旧来源（或记录位于归档）时，才把旧 Thread 的 `DONE` / `STOPPED` 解释为 `CLOSED`；旧 `BLOCKED` 仍可读取，但新记录不再使用。不得为解决未知来源而虚构 `written_under`。0.8.1 技能仍可从本仓库历史恢复（提交 `6025a969b1f3b96324efc9c771979510da814341`）。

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

可安装技能位于 `skills/project-protocol/`，共十个文件：`SKILL.md`、Codex 元数据、两个可选扩展、三个参考、一份只读检查脚本和 AGENTS 引导指针；1.3.0 不包含额外独立记录模板。额度参考仍为 `references/quota.md`。根目录 README 及其中文版本属于安装文档，不属于必装文件。

1.3.0 发布内容以当前 Skill 源文件为准，并记录逐文件身份与 SHA-256 核验；未声称完成交互式安装或 Fresh Agent 演练。

## 检索

可使用 `project-protocol`、`Agent Skill`、`Codex`、`project continuity`、`agent handoff` 等关键词检索。公开仓库不等于已被第三方技能目录收录；[skills.sh FAQ](https://www.skills.sh/docs/faq)说明了基于安装使用统计的发现机制。

目录与安装方式参考 [Anthropic 技能仓库](https://github.com/anthropics/skills)及 [Vercel Skills CLI 文档](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)。

## 许可

本次公开发布暂不附带许可证文件。
