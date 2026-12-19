"""Codex 额度扩展的确定性事实（只读；不调用任何平台工具、不写任何状态）。

扩展只回答可判定的问题：规则是否启用、声明值是什么、生效值是什么、是否越界。
观察真实额度、安排唤醒、保存检查点属于 Agent 行为，见同目录 EXTENSION.md。
扩展复用核心的清单读取与规则读取，不另建注册表，也不复制权威状态。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import protocol_check as core  # noqa: E402

DEFAULTS = {"threshold_remaining_percent": 14, "check_interval_minutes": 5, "wake_delay_minutes": 5}
BOUNDS = {"threshold_remaining_percent": (0, 100), "check_interval_minutes": (1, None),
          "wake_delay_minutes": (1, None)}
_INT = re.compile(r"^-?\d+$")


def _enabled_or_none(project_dir):
    """清单缺失时返回 None（持久化不可用）；清单存在但不可解析时显式失败。"""
    manifest_path = Path(project_dir) / "project.yaml"
    if not manifest_path.is_file():
        return None
    return core.rule_enabled(project_dir, "quota")


def enabled(project_dir):
    """只有清单显式启用才算启用；讨论规则、安装技能、回顾历史都不启用。"""
    return bool(_enabled_or_none(project_dir))


def settings(project_dir):
    """生效配置与声明值分开给出；缺失用默认，未知或越界如实报告而不静默替换。"""
    fields, manifest_issues = core.load_manifest(project_dir)
    persistence = "unavailable" if not (Path(project_dir) / "project.yaml").is_file() else "manifest"
    if persistence == "manifest" and manifest_issues:
        raise ValueError("；".join(manifest_issues))
    rules = fields.get("rules")
    if rules is not None and not isinstance(rules, dict):
        raise ValueError(f"manifest 的 rules 必须是映射，实际为 {type(rules).__name__}")
    declared_block = rules.get("quota") if isinstance(rules, dict) else None
    declared_block = declared_block if isinstance(declared_block, dict) else {}
    values, declared, defaults_used, issues = {}, {}, [], list(manifest_issues)
    for key, default in DEFAULTS.items():
        raw = declared_block.get(key)
        if raw is None:
            values[key] = default
            defaults_used.append(key)
            continue
        declared[key] = raw
        text = raw.strip() if isinstance(raw, str) else raw
        if not isinstance(text, str) or not _INT.match(text):
            issues.append(f"{key} 不是整数：{raw!r}")
            values[key] = raw
            continue
        number = int(text)
        low, high = BOUNDS[key]
        if number < low or (high is not None and number >= high):
            issues.append(f"{key} 超出允许范围：{number}")
        values[key] = number
    state = _enabled_or_none(project_dir)
    is_enabled = bool(state)
    return {"enabled": is_enabled, "scope": "project" if is_enabled else "none",
            "persistence": persistence,
            "values": values, "declared": declared, "defaults_used": defaults_used,
            "issues": issues}


def main(argv):
    if len(argv) < 3 or argv[1] not in ("enabled", "settings"):
        print(__doc__)
        return 2
    target = Path(argv[2])
    if not target.exists():
        print(f"path not found: {target}")
        return 2
    result = enabled(target) if argv[1] == "enabled" else settings(target)
    import json
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if isinstance(result, dict) and result.get("issues"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
