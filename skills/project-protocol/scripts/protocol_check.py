"""project-protocol 1.2 — 核心确定性检查（标准库、只读、平台无关）。

核心只回答可判定的事实：frontmatter、状态值、ID、结构、链接目标、派生 Thread 列表。
语义判断留给 Agent：两个请求是否同一目标、读多深、链接扮演什么角色。
本文件不含任何平台工具、额度阈值、唤醒或定时任务逻辑；这些属于 extensions/，
只有用户显式启用或清单启用时才按需读取。

CLI: python protocol_check.py <threads|thread|units|links|next-id|handoff|project|extensions|quota> <path>
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

LEVELS = {"project": {"ACTIVE", "PAUSED", "CLOSED"},
          "thread": {"ACTIVE", "PAUSED", "CLOSED"},
          "unit": {"DONE", "PARTIAL"},
          "handoff": {"DONE", "PARTIAL"}}
# 已停用的状态：新记录不得使用；旧记录继续可读，不要求迁移。
RETIRED = {"thread": {"BLOCKED"}, "unit": {"BLOCKED"}, "handoff": {"BLOCKED"}}
RETIRED_SINCE = (1, 2, 1)
LEGACY = {"DONE": "CLOSED", "STOPPED": "CLOSED"}
GOAL, NEXT = ("goal", "目标"), ("next", "下一步")
EXTERNAL = ("http://", "https://", "mailto:", "ftp://", "data:", "tel:", "file:", "//", "#")
UNIT_DIR = re.compile(r"^(\d{2})-.+")
THREAD_DIR = re.compile(r"^TH-(\d{2,3})$")
HANDOFF_DIR = re.compile(r"^HO-(\d{2,3})$")
KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_.\-]*)[ \t]*:(?:[ \t]+(.*))?$")
SEQ_RE = re.compile(r"^-(?:[ \t]+(.*))?$")
VERSION_RE = re.compile(r"^(\d+)\.(\d+)(?:\.(\d+))?$")
RECEIPT_RE = re.compile(r"^COMPLETION.*\.md$", re.IGNORECASE)
RECEIPT_VALID_RE = re.compile(r"^COMPLETION(?:-\d+)?\.md$")
_ESCAPES = {"\\": "\\", '"': '"', "/": "/", "n": "\n", "t": "\t", "r": "\r",
            "b": "\b", "f": "\f", "0": "\0"}


class FormatError(ValueError):
    """输入超出受支持的小格式子集；消息带来源与行号。"""


class ExtensionUnavailable(RuntimeError):
    """被请求的扩展入口不存在；调用方必须显式降级，不得假装未启用。"""


# --------------------------------------------------------------------- 解析子集

def _tokenize(lines, source):
    items = []
    for number, raw in enumerate(lines, 1):
        line = raw.rstrip("\n").rstrip("\r")
        lead = re.match(r"[ \t]*", line).group(0)
        if "\t" in lead:
            raise FormatError(f"{source} 第 {number} 行：不支持制表符缩进")
        content = line[len(lead):].rstrip()
        stripped = content.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped in ("---", "..."):
            raise FormatError(f"{source} 第 {number} 行：文档内不支持分隔符 {stripped}")
        items.append((number, len(lead), content))
    return items


def _prev_significant(out):
    for ch in reversed(out):
        if ch not in " \t":
            return ch
    return None


def _strip_comment(raw, lineno, source):
    """去掉行尾注释；只有位于记号起始处的引号才开启带引号标量。"""
    out, i, n = [], 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch in "\"'":
            prev = _prev_significant(out)
            if prev is None or prev in ",[{:":
                quote, j, closed = ch, i + 1, False
                while j < n:
                    cur = raw[j]
                    if quote == "'":
                        if cur == "'":
                            if j + 1 < n and raw[j + 1] == "'":
                                j += 2
                                continue
                            closed, j = True, j + 1
                            break
                        j += 1
                    else:
                        if cur == "\\":
                            j += 2
                            continue
                        if cur == '"':
                            closed, j = True, j + 1
                            break
                        j += 1
                if not closed:
                    raise FormatError(f"{source} 第 {lineno} 行：引号未闭合")
                out.append(raw[i:j])
                i = j
                continue
            out.append(ch)
            i += 1
            continue
        if ch == "#" and (not out or out[-1] in " \t"):
            break
        out.append(ch)
        i += 1
    return "".join(out).strip()


def _parse_quoted(text, lineno, source):
    quote, i, out = text[0], 1, []
    while i < len(text):
        ch = text[i]
        if quote == "'":
            if ch == "'":
                if i + 1 < len(text) and text[i + 1] == "'":
                    out.append("'")
                    i += 2
                    continue
                if text[i + 1:].strip():
                    raise FormatError(f"{source} 第 {lineno} 行：引号后有多余内容")
                return "".join(out)
            out.append(ch)
            i += 1
            continue
        if ch == "\\":
            if i + 1 >= len(text):
                raise FormatError(f"{source} 第 {lineno} 行：引号未闭合")
            esc = text[i + 1]
            if esc == "u":
                digits = text[i + 2:i + 6]
                if len(digits) != 4 or any(c not in "0123456789abcdefABCDEF" for c in digits):
                    raise FormatError(f"{source} 第 {lineno} 行：非法的 \\u 转义")
                out.append(chr(int(digits, 16)))
                i += 6
                continue
            if esc not in _ESCAPES:
                raise FormatError(f"{source} 第 {lineno} 行：未知转义 \\{esc}")
            out.append(_ESCAPES[esc])
            i += 2
            continue
        if ch == '"':
            if text[i + 1:].strip():
                raise FormatError(f"{source} 第 {lineno} 行：引号后有多余内容")
            return "".join(out)
        out.append(ch)
        i += 1
    raise FormatError(f"{source} 第 {lineno} 行：引号未闭合")


def _skip_ws(text, i):
    while i < len(text) and text[i] in " \t":
        i += 1
    return i


def _flow_token(text, i, stops, lineno, source):
    i = _skip_ws(text, i)
    if i >= len(text):
        raise FormatError(f"{source} 第 {lineno} 行：流式集合未闭合")
    if text[i] in "\"'":
        j, closed = i + 1, False
        while j < len(text):
            cur = text[j]
            if text[i] == "'":
                if cur == "'":
                    if j + 1 < len(text) and text[j + 1] == "'":
                        j += 2
                        continue
                    closed, j = True, j + 1
                    break
                j += 1
            else:
                if cur == "\\":
                    j += 2
                    continue
                if cur == '"':
                    closed, j = True, j + 1
                    break
                j += 1
        if not closed:
            raise FormatError(f"{source} 第 {lineno} 行：引号未闭合")
        return _parse_quoted(text[i:j], lineno, source), j
    start = i
    while i < len(text) and text[i] not in stops:
        i += 1
    token = text[start:i].strip()
    if not token:
        raise FormatError(f"{source} 第 {lineno} 行：流式集合中存在空记号")
    return _parse_scalar(token, lineno, source), i


def _flow_node(text, i, lineno, source):
    i = _skip_ws(text, i)
    if i >= len(text):
        raise FormatError(f"{source} 第 {lineno} 行：流式集合未闭合")
    ch = text[i]
    if ch == "[":
        items, i = [], _skip_ws(text, i + 1)
        if i < len(text) and text[i] == "]":
            return items, i + 1
        while True:
            node, i = _flow_node(text, i, lineno, source)
            items.append(node)
            i = _skip_ws(text, i)
            if i >= len(text):
                raise FormatError(f"{source} 第 {lineno} 行：流式序列未闭合")
            if text[i] == ",":
                i = _skip_ws(text, i + 1)
                if i < len(text) and text[i] == "]":
                    return items, i + 1
                continue
            if text[i] == "]":
                return items, i + 1
            raise FormatError(f"{source} 第 {lineno} 行：流式序列缺少分隔符")
    if ch == "{":
        out, i = {}, _skip_ws(text, i + 1)
        if i < len(text) and text[i] == "}":
            return out, i + 1
        while True:
            key, i = _flow_token(text, i, ":,}", lineno, source)
            i = _skip_ws(text, i)
            if i >= len(text) or text[i] != ":":
                raise FormatError(f"{source} 第 {lineno} 行：流式映射缺少冒号")
            value, i = _flow_node(text, _skip_ws(text, i + 1), lineno, source)
            if key in out:
                raise FormatError(f"{source} 第 {lineno} 行：流式映射中重复的键 {key}")
            out[key] = value
            i = _skip_ws(text, i)
            if i >= len(text):
                raise FormatError(f"{source} 第 {lineno} 行：流式映射未闭合")
            if text[i] == ",":
                i = _skip_ws(text, i + 1)
                if i < len(text) and text[i] == "}":
                    return out, i + 1
                continue
            if text[i] == "}":
                return out, i + 1
            raise FormatError(f"{source} 第 {lineno} 行：流式映射缺少分隔符")
    return _flow_token(text, i, ",]}", lineno, source)


def _parse_scalar(text, lineno, source):
    if text[0] in "\"'":
        return _parse_quoted(text, lineno, source)
    if text[0] in "[{":
        value, index = _flow_node(text, 0, lineno, source)
        if text[index:].strip():
            raise FormatError(f"{source} 第 {lineno} 行：流式集合后有多余内容")
        return value
    if text[0] in "&*!|>":
        raise FormatError(f"{source} 第 {lineno} 行：不支持锚点、别名、标签或块标量")
    if text.startswith("- "):
        raise FormatError(f"{source} 第 {lineno} 行：标量不能以 '- ' 开头")
    if ": " in text or text.endswith(":"):
        raise FormatError(f"{source} 第 {lineno} 行：未加引号的值含 ': '，请加引号")
    return text


def _parse_mapping(items, pos, indent, source):
    out = {}
    while pos < len(items):
        lineno, ind, content = items[pos]
        if ind < indent:
            break
        if ind > indent:
            raise FormatError(f"{source} 第 {lineno} 行：缩进不一致（不支持多行标量）")
        if content.startswith("- ") or content == "-":
            break
        match = KEY_RE.match(content)
        if not match:
            raise FormatError(f"{source} 第 {lineno} 行：不是 key: value 形式：{content[:40]}")
        key, raw = match.group(1), match.group(2)
        text = _strip_comment(raw, lineno, source) if raw is not None else ""
        if key in out:
            raise FormatError(f"{source} 第 {lineno} 行：重复的键 {key}")
        if text:
            out[key] = _parse_scalar(text, lineno, source)
            pos += 1
            continue
        if pos + 1 < len(items) and items[pos + 1][1] > indent:
            out[key], pos = _parse_block(items, pos + 1, items[pos + 1][1], source)
        else:
            out[key] = None
            pos += 1
    return out, pos


def _parse_sequence(items, pos, indent, source):
    out = []
    while pos < len(items):
        lineno, ind, content = items[pos]
        if ind < indent:
            break
        if ind > indent:
            raise FormatError(f"{source} 第 {lineno} 行：缩进不一致")
        match = SEQ_RE.match(content)
        if not match:
            break
        raw = match.group(1)
        text = _strip_comment(raw, lineno, source) if raw is not None else ""
        if text:
            if KEY_RE.match(text):
                raise FormatError(f"{source} 第 {lineno} 行：不支持序列中的映射")
            out.append(_parse_scalar(text, lineno, source))
            pos += 1
            continue
        if pos + 1 < len(items) and items[pos + 1][1] > indent:
            value, pos = _parse_block(items, pos + 1, items[pos + 1][1], source)
            out.append(value)
        else:
            raise FormatError(f"{source} 第 {lineno} 行：空序列项")
    return out, pos


def _parse_block(items, pos, indent, source):
    content = items[pos][2]
    if content.startswith("- ") or content == "-":
        return _parse_sequence(items, pos, indent, source)
    return _parse_mapping(items, pos, indent, source)


def parse_document(lines, source="<text>"):
    """受支持的小格式子集：块映射、块序列、单行流式集合、带引号标量、注释。

    标量一律保持字符串，不做类型推断。不支持的输入显式失败并给出行号，
    而不是被静默截断成看似合法的结果。
    """
    items = _tokenize(lines, source)
    if not items:
        return {}
    lineno, indent, content = items[0]
    if content.startswith("- ") or content == "-":
        raise FormatError(f"{source} 第 {lineno} 行：顶层必须是映射")
    value, pos = _parse_mapping(items, 0, indent, source)
    if pos != len(items):
        number, _, rest = items[pos]
        raise FormatError(f"{source} 第 {number} 行：无法解析的内容或缩进不一致：{rest[:40]}")
    return value


# --------------------------------------------------------------------- 统一读取

def _read_lines(path):
    try:
        return Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None


def _unfenced(lines):
    """去掉代码围栏内的行：示例不是引用，也不是注入的元数据。

    未闭合的围栏不生效——否则一个漏写的 ``` 会吞掉其后全部内容，让断链与
    注入块静默消失。
    """
    marks, fence, start = [], None, 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        if fence:
            if stripped.startswith(fence):
                marks.append((start, index))
                fence = None
        elif stripped.startswith("```") or stripped.startswith("~~~"):
            fence, start = stripped[:3], index
    skip = set()
    for begin, end in marks:
        skip.update(range(begin, end + 1))
    return [line for i, line in enumerate(lines) if i not in skip]


def _body_blocks(lines):
    """正文中形如 frontmatter 的块；顶格 `---` 包裹且每行都是 key: value 才算注入。

    分隔符与 frontmatter 的判定一致（忽略首尾空白），`--- ` 之类的写法不能用来绕过检测。
    """
    count, i = 0, 0
    while i < len(lines):
        if lines[i].strip() != "---":
            i += 1
            continue
        j, body = i + 1, []
        while j < len(lines) and lines[j].strip() != "---":
            body.append(lines[j])
            j += 1
        inner = [b for b in body if b.strip()]
        if j < len(lines) and inner and all(KEY_RE.match(b) for b in inner):
            count += 1
            i = j + 1
            continue
        i += 1
    return count


def load_record(path):
    """返回 (fields, 正文额外元数据块数, issues)。读取与解析问题都进入 issues。"""
    target = Path(path)
    if not target.is_file():
        return {}, 0, [f"缺少文件：{target.name}"]
    lines = _read_lines(target)
    if lines is None:
        return {}, 0, [f"文件不可读：{target.name}"]
    if not lines or lines[0].strip() != "---":
        return {}, 0, [f"缺少 frontmatter 起始 ---：{target.name}"]
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return {}, 0, [f"frontmatter 未闭合：{target.name}"]
    try:
        fields = parse_document(lines[1:end], str(target))
    except FormatError as exc:
        return {}, 0, [f"frontmatter 解析失败：{exc}"]
    return fields, _body_blocks(_unfenced(lines[end + 1:])), []


def frontmatter(path):
    """兼容旧调用：返回 (fields, 正文额外元数据块数)。"""
    fields, blocks, _ = load_record(path)
    return fields, blocks


def load_manifest(project_dir):
    path = Path(project_dir) / "project.yaml"
    if not path.is_file():
        return {}, [f"缺少 project.yaml：{path}"]
    lines = _read_lines(path)
    if lines is None:
        return {}, [f"project.yaml 不可读：{path}"]
    try:
        return parse_document(lines, str(path)), []
    except FormatError as exc:
        return {}, [f"project.yaml 解析失败：{exc}"]


def manifest(project_dir):
    return load_manifest(project_dir)[0]


def _find_project(path):
    current = Path(path).resolve()
    for candidate in [current] + list(current.parents):
        if (candidate / "project.yaml").is_file():
            return candidate
    return None


def _layer(path, project_dir):
    if project_dir is None:
        return "current"
    try:
        rel = Path(path).resolve().relative_to(Path(project_dir).resolve())
    except (ValueError, OSError):
        return "current"
    return "archive" if rel.parts and rel.parts[0] == "archive" else "current"


def _version_tuple(fields):
    protocol = fields.get("protocol")
    raw = protocol.get("version") if isinstance(protocol, dict) else None
    if not isinstance(raw, str):
        return None
    match = VERSION_RE.match(raw.strip())
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3) or 0))


def read_status(path, level="thread"):
    """宽容读取：旧 Thread 状态按兼容映射给出，用于发现与链接事实。"""
    fields, _, _ = load_record(path)
    value = fields.get("outcome") if level == "handoff" else fields.get("status")
    if level == "thread" and isinstance(value, str):
        return LEGACY.get(value, value)
    return value


def _compat(fields, fallback):
    """记录可用的兼容判定：优先记录自己声明的 written_under，其次沿用上层版本。

    不伪造来源：都没有时返回「来源不可判定」，由调用方报告而不是猜测。
    """
    declared = _record_version(fields)
    version = declared if declared is not None else fallback
    if version is None:
        return {"legacy_ok": False, "retired_ok": False,
                "undeclared_legacy": False, "undeclared_retired": False}
    return {"legacy_ok": version < (1, 0, 0),
            "retired_ok": version < RETIRED_SINCE,
            "undeclared_legacy": declared is None and version >= (1, 0, 0),
            "undeclared_retired": declared is None and version >= RETIRED_SINCE}


def _status_issue(level, value, issues, prefix="", where="", compat=None, notes=None):
    if not isinstance(value, str):
        issues.append(f"{prefix}非法 {level} 状态（不是字符串）：{value!r}")
        return None
    if value in LEVELS[level]:
        return value
    compat = compat or {}
    if level == "thread" and value in LEGACY:
        if compat.get("legacy_ok"):
            return LEGACY[value]
        if compat.get("undeclared_legacy"):
            issues.append(f"{prefix}旧状态 {value} 来源不可判定：记录未声明 written_under，"
                          f"且实例版本为 1.0+。若确为旧实例写入，请在该记录声明 written_under，"
                          f"不要改写历史：{where}")
        else:
            issues.append(f"{prefix}1.0+ 新记录不得使用旧状态 {value}：{where}")
        return None
    if value in RETIRED.get(level, ()):
        if compat.get("retired_ok"):
            return value
        if compat.get("undeclared_retired"):
            # 来源不可判定：如实记为 note，不要求补声明、更不要求改写历史。
            target = notes if notes is not None else issues
            target.append(f"{prefix}已停用状态 {value} 来源不可判定（记录未声明 written_under，"
                          f"实例版本为 {RETIRED_SINCE[0]}.{RETIRED_SINCE[1]}+）："
                          f"按旧记录照读，不要求迁移；新记录请改用现行状态：{where}")
            return value
        issues.append(f"{prefix}新记录不得使用已停用状态 {value}：{where}")
        return None
    issues.append(f"{prefix}非法 {level} 状态：{value}")
    return None


def section(path, *names):
    """标题下第一行非空内容；先精确匹配标题，再退到包含匹配。"""
    keys, lines = tuple(n.lower() for n in names), _read_lines(path)
    if lines is None:
        return ""
    for exact in (True, False):
        for i, line in enumerate(lines):
            if not line.startswith("#"):
                continue
            title = line.lstrip("#").strip().lower()
            if (title in keys) if exact else any(k in title for k in keys):
                for nxt in lines[i + 1:]:
                    if nxt.startswith("#"):
                        break
                    if nxt.strip():
                        return nxt.strip()
    return ""


# --------------------------------------------------------------------- 发现（宽容）

def threads(project_dir):
    """派生 Thread 列表；坏记录照样列出并带 issues，不掩盖缺失或解析失败。"""
    base, found = Path(project_dir), {}
    for role, sub in (("baseline", "archive"), ("current", "threads")):
        root = base / sub
        for entry in (sorted(root.iterdir()) if root.is_dir() else []):
            if not entry.is_dir():
                continue
            record = entry / "THREAD.md"
            fields, _, issues = load_record(record)
            row = found.setdefault(entry.name, {})
            if role == "baseline":
                row["baseline"] = str(record)
            row.update({
                "id": fields.get("id", entry.name), "name": entry.name, "path": str(record),
                "role": role, "record": record.is_file(), "issues": issues,
                "status": read_status(record) if record.is_file() else None,
                "title": fields.get("title", ""),
                "goal": fields.get("goal") or section(record, *GOAL),
                "next": section(record, *NEXT),
                "objects": fields.get("objects") or [],
            })
    return [found[k] for k in sorted(found)]


def recent_units(thread_dir, n=2):
    """带权威记录的最新 unit，按两位编号排序。"""
    root, found = Path(thread_dir) / "units", []
    for entry in (root.iterdir() if root.is_dir() else []):
        match = UNIT_DIR.match(entry.name)
        if entry.is_dir() and match and (entry / "UNIT.md").is_file():
            number = int(match.group(1))
            found.append((number, {"number": number, "name": entry.name, "path": str(entry)}))
    found.sort(key=lambda item: item[0])
    return [item for _, item in found[-n:]] if isinstance(n, int) and n > 0 else []


def check_links(md_path):
    """本地目标按所在文件目录解析；只给事实，不给角色判定。"""
    path, items = Path(md_path), []
    if not path.is_file():
        return [{"link": "<file>", "path": str(path), "exists": False}]
    lines = _read_lines(path) or []
    for raw in re.findall(r"\[[^\]]*\]\(([^)]+)\)", "\n".join(_unfenced(lines))):
        target = re.sub(r'\s+["\'].*$', "", raw.strip()).strip("<>").split("#", 1)[0].strip()
        if not target or target.startswith(EXTERNAL) or "{{" in target:
            continue
        resolved = path.parent / target
        item = {"link": raw.strip(), "path": str(resolved), "exists": resolved.exists()}
        if resolved.is_file() and resolved.suffix == ".md":
            fields, _, _ = load_record(resolved)
            if "status" in fields:
                is_thread = resolved.name == "THREAD.md" or str(fields.get("id", "")).startswith("TH-")
                value = fields["status"]
                item["status"] = LEGACY.get(value, value) if is_thread and isinstance(value, str) else value
        items.append(item)
    return items


def next_id(directory, kind="TH"):
    """扫描所有占位位置后的下一个可用 ID；编号耗尽时显式失败，不虚称并发原子性。

    HO 编号在 Thread 内唯一，但同一 ID 的归档基线仍占位：`archive/TH-NN/handoffs/`
    与 `threads/TH-NN/handoffs/` 都要扫描，ID 不复用。
    """
    base = Path(directory)
    if kind == "TH":
        if not (base / "project.yaml").is_file():
            raise ValueError(f"not a project directory: {base}")
        roots = [base / "threads", base / "archive"]
    else:
        roots = [base / "handoffs"]
        project = _find_project(base)
        if project is not None:
            roots.append(project / "archive" / base.name / "handoffs")
    used = {int(m.group(1)) for root in roots if root.is_dir() for entry in root.iterdir()
            if (m := re.match(rf"^{re.escape(kind)}-(\d{{2,3}})$", entry.name))}
    if not used:
        return f"{kind}-01"
    candidate = max(used) + 1
    if candidate > 99:
        raise ValueError(f"{kind} 编号已耗尽（上限 99），需要用户决定如何继续")
    return f"{kind}-{candidate:02d}"


# --------------------------------------------------------------------- 验收（严格）

def _return_order(name):
    match = re.match(r"^COMPLETION-(\d+)\.md$", name)
    return ((0, 0, name) if name == "COMPLETION.md"
            else (1, int(match.group(1)), name) if match else (2, 0, name))


def _project_id(project_dir):
    fields, issues = load_manifest(project_dir)
    project = fields.get("project")
    if not isinstance(project, dict):
        return None, issues + ["manifest 缺少 project 映射"]
    pid = project.get("id")
    if not isinstance(pid, str) or not pid:
        return None, issues + ["manifest 缺少 project.id"]
    return pid, issues


def check_handoff(handoff_dir, project_id=None):
    """交接身份与同目录回执；回执与实际项目身份都必须一致，补充回执不覆盖已发布回执。

    一条记录只保留一个 frontmatter 块：正文里第二个元数据块按注入处理并报告。
    回执文件名只接受 `COMPLETION.md` 与 `COMPLETION-<n>.md`；其余看起来像回执的文件
    （不分大小写地以 COMPLETION 开头、以 .md 结尾）报非法并说明，不进入 returns，
    也不会被静默忽略。合法名区分大小写，结果不随平台变化。
    """
    d, issues, receipt_notes = Path(handoff_dir), [], []
    record = d / "HANDOFF.md"
    manifest_version = None
    _pd = _find_project(d)
    if _pd is not None:
        manifest_version = _version_tuple(load_manifest(_pd)[0])
    fields, blocks, load_issues = load_record(record)
    if not record.is_file():
        issues.append("缺少 HANDOFF.md")
    else:
        issues += load_issues
        if blocks:
            issues.append(f"HANDOFF 正文出现 {blocks} 个额外元数据块")
    if project_id is None:
        project_dir = _find_project(d)
        if project_dir is None:
            issues.append("无法判定实际项目：向上找不到 project.yaml")
            project_id = None
        else:
            project_id, id_issues = _project_id(project_dir)
            issues += id_issues
    if record.is_file():
        expected = f"{d.parent.parent.name}/{d.name}"
        if not isinstance(fields.get("id"), str) or not fields.get("id"):
            issues.append("HANDOFF 缺少 id")
        elif fields["id"] != expected:
            issues.append(f"HANDOFF id 与目录不一致：{fields['id']} != {expected}")
        if not isinstance(fields.get("project_id"), str) or not fields.get("project_id"):
            issues.append("HANDOFF 缺少 project_id")
        elif project_id is not None and fields["project_id"] != project_id:
            issues.append(f"HANDOFF project_id 与实际项目不一致：{fields['project_id']} != {project_id}")
    candidates = (sorted((p.name for p in d.iterdir() if RECEIPT_RE.match(p.name)),
                         key=_return_order) if d.is_dir() else [])
    returns = [name for name in candidates if RECEIPT_VALID_RE.match(name)]
    for name in candidates:
        if name not in returns:
            issues.append(f"非法回执文件名：{name}（只接受 COMPLETION.md 或 COMPLETION-<n>.md）")
    for name in returns:
        receipt, receipt_blocks, receipt_issues = load_record(d / name)
        issues += [f"{name}: {i}" for i in receipt_issues]
        if receipt_blocks:
            issues.append(f"{name}: 正文出现 {receipt_blocks} 个额外元数据块")
        if receipt.get("handoff") != fields.get("id"):
            issues.append(f"{name} 未引用本 HANDOFF")
        if not isinstance(receipt.get("project_id"), str) or not receipt.get("project_id"):
            issues.append(f"{name} 缺少 project_id")
        elif project_id is not None and receipt["project_id"] != project_id:
            issues.append(f"{name} project_id 与实际项目不一致：{receipt['project_id']} != {project_id}")
        if "outcome" not in receipt:
            issues.append(f"{name} 缺少 outcome")
        _status_issue("handoff", receipt.get("outcome"), issues, f"{name}: ",
                      where=str(d / name), compat=_compat(receipt, manifest_version),
                      notes=receipt_notes)
    return {"ok": not issues, "issues": issues, "returns": returns, "notes": receipt_notes}


def _record_version(fields):
    """记录自身声明的写入实例版本；未声明时返回 None（来源不清，不伪造版本）。"""
    raw = fields.get("written_under")
    if not isinstance(raw, str):
        protocol = fields.get("protocol")
        raw = protocol.get("version") if isinstance(protocol, dict) else None
    if not isinstance(raw, str):
        return None
    match = VERSION_RE.match(raw.strip())
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3) or 0))


def check_thread(thread_dir, project_dir=None):
    """现行层严格校验；archive 历史层只读，不按新格式误拒。"""
    root, issues, units, notes = Path(thread_dir), [], [], []
    if project_dir is None:
        project_dir = _find_project(root)
    layer = _layer(root, project_dir)
    record = root / "THREAD.md"
    fields, blocks, load_issues = load_record(record)
    if not record.is_file():
        issues.append("缺少 THREAD.md")
        return {"ok": not issues, "issues": issues, "units": units, "notes": notes}
    if layer == "archive":
        # 历史层只读：读不动的旧记录如实记为 note，不当作现行格式错误。
        return {"ok": True, "issues": [], "units": units, "notes": load_issues}
    issues += load_issues
    if blocks:
        issues.append(f"正文出现 {blocks} 个额外元数据块：{record.name}")
    if not isinstance(fields.get("id"), str) or not fields.get("id"):
        issues.append("THREAD 缺少 id")
    elif fields["id"] != root.name:
        issues.append(f"THREAD id 与目录不一致：{fields['id']} != {root.name}")
    manifest_version = _version_tuple(load_manifest(project_dir)[0]) if project_dir else None
    if manifest_version is None:
        issues.append("无法判定实例版本：manifest 缺少可解析的 protocol.version")
    record_version = _record_version(fields)
    _status_issue("thread", fields.get("status"), issues, where=str(record),
                  compat=_compat(fields, manifest_version), notes=notes)
    numbers = {}
    units_root = root / "units"
    for entry in (sorted(units_root.iterdir()) if units_root.is_dir() else []):
        if not entry.is_dir():
            continue
        match = UNIT_DIR.match(entry.name)
        if not match:
            issues.append(f"unit 目录不是 NN-slug：{entry.name}")
            continue
        number = match.group(1)
        if number in numbers:
            issues.append(f"unit 编号冲突：{numbers[number]} 与 {entry.name}")
        numbers[number] = entry.name
        units.append(entry.name)
        unit_record = entry / "UNIT.md"
        unit_fields, unit_blocks, unit_issues = load_record(unit_record)
        if not unit_record.is_file():
            issues.append(f"{entry.name}: unit 缺少 UNIT.md")
        else:
            issues += [f"{entry.name}: {i}" for i in unit_issues]
            if unit_blocks:
                issues.append(f"{entry.name}: 正文出现 {unit_blocks} 个额外元数据块")
            if not isinstance(unit_fields.get("id"), str) or not unit_fields.get("id"):
                issues.append(f"{entry.name}: UNIT 缺少 id")
            elif unit_fields["id"] != number:
                issues.append(f"{entry.name}: UNIT id 与目录编号不一致："
                              f"{unit_fields['id']} != {number}")
            if not isinstance(unit_fields.get("thread"), str) or not unit_fields.get("thread"):
                issues.append(f"{entry.name}: UNIT 缺少 thread")
            elif unit_fields["thread"] != root.name:
                issues.append(f"{entry.name}: UNIT thread 指向其他 Thread："
                              f"{unit_fields['thread']} != {root.name}")
            _status_issue("unit", unit_fields.get("status"), issues, f"{entry.name}: ",
                          where=str(unit_record), compat=_compat(unit_fields, manifest_version),
                          notes=notes)
        issues += [f"层级超过两级：{entry.name}/{c.name}" for c in entry.iterdir()
                   if c.is_dir() and c.name != "materials"]
    handoffs_root = root / "handoffs"
    for entry in (sorted(handoffs_root.iterdir()) if handoffs_root.is_dir() else []):
        if not entry.is_dir():
            continue
        if not HANDOFF_DIR.match(entry.name):
            issues.append(f"handoff 目录不是 HO-NN：{entry.name}")
            continue
        result = check_handoff(entry)
        issues += [f"{entry.name}: {i}" for i in result["issues"]]
    return {"ok": not issues, "issues": issues, "units": units, "notes": notes}


def check_project(project_dir):
    """清单、背景、项目状态与全部现行 Thread/Unit/Handoff；archive 保持只读历史层。"""
    base, issues = Path(project_dir), []
    fields, manifest_issues = load_manifest(base)
    issues += manifest_issues
    if not (base / "PROJECT.md").is_file():
        issues.append("缺少 PROJECT.md")
    project = fields.get("project")
    if not isinstance(project, dict):
        issues.append("manifest 缺少 project 映射")
    elif not isinstance(project.get("id"), str) or not project.get("id"):
        issues.append("manifest 缺少 project.id")
    _status_issue("project", project.get("status") if isinstance(project, dict) else None, issues)
    if _version_tuple(fields) is None:
        issues.append("无法判定实例版本：manifest 缺少可解析的 protocol.version")
    threads_root = base / "threads"
    notes = []
    for entry in (sorted(threads_root.iterdir()) if threads_root.is_dir() else []):
        if not entry.is_dir():
            continue
        if not THREAD_DIR.match(entry.name):
            issues.append(f"Thread 目录名不是 TH-NN：{entry.name}")
            continue
        result = check_thread(entry, base)
        issues += [f"{entry.name}: {i}" for i in result["issues"]]
        notes += [f"{entry.name}: {n}" for n in result.get("notes", [])]
    return {"ok": not issues, "issues": issues, "notes": notes}


# --------------------------------------------------------------------- 扩展入口

def _package_root():
    return Path(__file__).resolve().parents[1]


def _rules(project_dir):
    """清单的 rules 映射；不可读、不可解析或任一条目不是映射时显式失败。

    `rules.<name>` 必须是映射：写成标量不是「未启用」，而是写错了，显式失败。
    """
    fields, issues = load_manifest(project_dir)
    if issues:
        raise ValueError("；".join(issues))
    rules = fields.get("rules")
    if rules is None:
        return {}
    if not isinstance(rules, dict):
        raise ValueError(f"manifest 的 rules 必须是映射，实际为 {type(rules).__name__}")
    out = {}
    for name, cfg in rules.items():
        if cfg is None:
            continue  # `quota:` 没有值等于没有声明，与缺失的 rules 一致
        if not isinstance(cfg, dict):
            raise ValueError(f"manifest 的 rules.{name} 必须是映射，实际为 {type(cfg).__name__}")
        out[name] = cfg
    return out


def rule_enabled(project_dir, name):
    """通用可选配置读取：rules.<name>.enabled 为 true 才算启用。

    清单不可读、不可解析、rules 或任一条目不是映射时显式失败，而不是把未知报成未启用。
    """
    entry = _rules(project_dir).get(name)
    return isinstance(entry, dict) and str(entry.get("enabled", "")).lower() == "true"


def extensions(project_dir):
    """最小发现入口：列出可用扩展与清单启用状态，不读取任何扩展正文。"""
    root = _package_root() / "extensions"
    available = sorted(p.name for p in root.iterdir() if p.is_dir()) if root.is_dir() else []
    rules = _rules(project_dir)
    enabled = {name: str(cfg.get("enabled", "")).lower() == "true" for name, cfg in rules.items()}
    return {"available": available, "enabled": enabled}


def quota_enabled(project_dir):
    """兼容 v1.0 的脚本级调用：委托给扩展，核心不持有额度语义。"""
    return load_extension("quota").enabled(project_dir)


def load_extension(name):
    """按需加载扩展入口；缺失时显式失败，由调用方诚实降级。"""
    target = _package_root() / "extensions" / name / f"{name}_check.py"
    if not target.is_file():
        raise ExtensionUnavailable(f"扩展不可用：{name}（缺少 {target.name}）")
    spec = importlib.util.spec_from_file_location(f"pp_ext_{name}", target)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def quota(project_dir):
    """兼容旧命令：委托给扩展，核心不持有额度语义。"""
    return load_extension("quota").enabled(project_dir)


COMMANDS = {"threads": threads, "thread": check_thread, "units": recent_units,
            "links": check_links, "next-id": next_id, "handoff": check_handoff,
            "project": check_project, "extensions": extensions, "quota": quota}


def main(argv):
    if len(argv) < 3 or argv[1] not in COMMANDS:
        print(__doc__)
        return 2
    target = Path(argv[2])
    if not target.exists():
        print(json.dumps({"error": f"path not found: {target}"}, ensure_ascii=False))
        return 2
    try:
        if argv[1] == "next-id":
            result = COMMANDS[argv[1]](argv[2], *argv[3:4])
        else:
            result = COMMANDS[argv[1]](argv[2])
    except ExtensionUnavailable as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 2
    except (ValueError, TypeError, FormatError, AttributeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if isinstance(result, dict) and result.get("ok") is False:
        return 1
    if isinstance(result, list) and any(
            isinstance(i, dict) and (i.get("exists") is False or i.get("issues")) for i in result):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
