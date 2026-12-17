#!/usr/bin/env python3
import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

REQUIRED_SECTIONS = (
    (r"^##\s+一、\s*发明目的", "一、发明目的"),
    (r"^###\s+1\.1\b", "1.1 解决的技术问题及应用场景"),
    (r"^###\s+1\.2\b", "1.2 现有技术的实现方案"),
    (r"^###\s+1\.3\b", "1.3 现有技术的缺点"),
    (r"^##\s+二、\s*发明内容", "二、发明内容"),
    (r"^###\s+2\.1\b", "2.1 完整技术实现方案"),
    (r"^###\s+2\.2\b", "2.2 具体实施例与应用方案"),
    (r"^###\s+2\.3\b", "2.3 附图说明与附图"),
    (r"^###\s+2\.4\b", "2.4 有益效果"),
    (r"^###\s+2\.5\b", "2.5 替代方案与等效变形例"),
    (r"^##\s+三、\s*业界相关产品及现有技术检索", "三、业界相关产品及现有技术检索"),
)

TITLE_FORBIDDEN_WORDS = ("新型", "高效", "智能", "最优", "最佳", "极速", "革命性", "完美")
TITLE_FORBIDDEN_CHARS_RE = re.compile(r"[()（）\[\]【】\"'“”‘’《》<>]")

PROSE_RED_FLAGS = (
    (r"显而易见|容易想到|不难发现|自然而然", "P0", "创造性自损表述", "在描述技术推导时等同自认显而易见性，必须删除并改为客观机理因果陈述"),
    (r"唯一性|不可替代", "P0", "保护范围自限", "声称方案唯一或不可替代会严重限缩等同原则适用空间，须改为列举可选等效替代方案"),
    (r"篇幅统计|术语统计|质量检查清单|\[✓\]", "P0", "内部元信息污染", "交底书正文中混入了字数/术语统计或自检打勾表，必须彻底移除"),
    (r"提升\s*XX\s*%|CN123456|\[生成的标题\]|\[专利号", "P0", "未替换模板占位符", "存在未替换的示例占位符或伪造示例专利号"),
    (r"随着.{0,18}(?:飞速发展|迅猛发展|快速发展|不断普及)|在(?:大数据|人工智能|云计算|数字化)时代|数字化浪潮|日新月异|应运而生", "P1", "时代宏大叙事（AI Slop）", "删除宏观时代铺陈，首句直接切入细分技术场景与工程瓶颈"),
    (r"面临严峻挑战|广阔的应用前景|注入新的活力|奠定了坚实基础|开启了新篇章", "P1", "空泛背景/展望套话（AI Slop）", "删除空洞价值吹捧，仅陈述具体技术缺陷或可验证技术效果"),
    (r"卓越|完美解决|彻底消除|零误差|绝对可靠|绝对安全|革命性|颠覆性|开创性|极具创新性|得天独厚", "P1", "宣传吹捧与绝对化表述", "专利审查不采信主观夸张修饰词，须替换为客观机理或物理指标变化"),
    (r"值得注意的是|需要强调的是|众所周知", "P1", "冗余过渡填充词（AI Slop）", "删除无技术信息量的大语言模型口头过渡语"),
)

EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
STEP_ID_RE = re.compile(r"\bS[1-9]\d{2}(?:-\d+)?\b")
MODULE_IN_MERMAID_RE = re.compile(r"(?:模块|单元|组件)\s*([1-9]\d{2}(?:-\d+)?)\b|\bM([1-9]\d{2})\b")
MERMAID_FENCE_RE = re.compile(r"^```mermaid\s*$")
GENERIC_FENCE_RE = re.compile(r"^```")


@dataclass(frozen=True)
class AuditFinding:
    severity: str
    category: str
    line: int
    message: str
    suggestion: str


def split_prose_and_mermaid(raw_lines: list[str]) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    prose: list[tuple[int, str]] = []
    mermaid_lines: list[tuple[int, str]] = []
    in_fence = False
    in_mermaid = False

    for line_no, line in enumerate(raw_lines, start=1):
        if not in_fence and MERMAID_FENCE_RE.match(line.strip()):
            in_fence = True
            in_mermaid = True
            continue
        if not in_fence and GENERIC_FENCE_RE.match(line.strip()):
            in_fence = True
            in_mermaid = False
            continue
        if in_fence and GENERIC_FENCE_RE.match(line.strip()):
            in_fence = False
            in_mermaid = False
            continue

        if in_mermaid:
            mermaid_lines.append((line_no, line))
        elif not in_fence:
            prose.append((line_no, line))
    return prose, mermaid_lines


def audit_title(prose_lines: list[tuple[int, str]]) -> tuple[str, list[AuditFinding]]:
    findings: list[AuditFinding] = []
    title_line_no = 0
    title_text = ""
    for line_no, line in prose_lines:
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("## "):
            title_line_no = line_no
            title_text = stripped[2:].strip()
            break

    if not title_text:
        findings.append(AuditFinding("P0", "发明名称缺失", 1, "未找到一级标题 `# <发明名称>`", "在文档首行添加符合专利规范的一级标题"))
        return "", findings

    char_len = len(re.sub(r"\s+", "", title_text))
    if char_len > 40:
        findings.append(
            AuditFinding("P0", "发明名称超长", title_line_no, f"发明名称共 {char_len} 字，超出专利审查上限（40 字）", "压缩至 25 字以内")
        )
    elif char_len > 25:
        findings.append(
            AuditFinding("P1", "发明名称偏长", title_line_no, f"发明名称共 {char_len} 字，超出常规上限（25 字）", "精简修饰定语，控制在 25 字以内")
        )

    if TITLE_FORBIDDEN_CHARS_RE.search(title_text):
        findings.append(
            AuditFinding("P1", "发明名称标点", title_line_no, f"发明名称包含括号或引号等禁用符号：{title_text}", "移除括号、引号与书名号")
        )
    for word in TITLE_FORBIDDEN_WORDS:
        if word in title_text:
            findings.append(
                AuditFinding("P1", "发明名称评价词", title_line_no, f"发明名称包含非技术评价词“{word}”", "删除主观评价词，仅保留技术主题与客体类型")
            )
    return title_text, findings


def audit_structure(prose_lines: list[tuple[int, str]]) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    joined_lines = [line.strip() for _, line in prose_lines]
    for pattern, label in REQUIRED_SECTIONS:
        compiled = re.compile(pattern)
        if not any(compiled.search(item) for item in joined_lines):
            findings.append(
                AuditFinding("P0", "章节缺失", 1, f"缺少标准交底书章节：{label}", f"按交底书骨架补齐 `{label}` 章节")
            )
    return findings


def audit_prose_slop(prose_lines: list[tuple[int, str]]) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    compiled_flags = [(re.compile(pat), sev, cat, sug) for pat, sev, cat, sug in PROSE_RED_FLAGS]

    for line_no, line in prose_lines:
        if EMOJI_RE.search(line):
            findings.append(
                AuditFinding("P0", "非法表情符号", line_no, "专利交底书正文中出现表情符号", "删除所有表情符号，保持严肃书面技术语体")
            )
        for regex, severity, category, suggestion in compiled_flags:
            match = regex.search(line)
            if match:
                findings.append(
                    AuditFinding(severity, category, line_no, f"命中“{match.group(0)}”", suggestion)
                )
    return findings


def audit_diagrams_and_numerals(
    prose_lines: list[tuple[int, str]],
    mermaid_lines: list[tuple[int, str]],
) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    if not mermaid_lines:
        findings.append(
            AuditFinding("P1", "附图缺失", 1, "未检出 ` ```mermaid ` 附图代码块", "在 2.3 节补充与步骤/模块编号一致的流程图或架构框图")
        )
        return findings

    prose_blob = "\n".join(line for _, line in prose_lines)
    prose_steps = set(STEP_ID_RE.findall(prose_blob))

    seen_missing: set[str] = set()
    for line_no, m_line in mermaid_lines:
        for step_id in STEP_ID_RE.findall(m_line):
            if step_id not in prose_steps and step_id not in seen_missing:
                seen_missing.add(step_id)
                findings.append(
                    AuditFinding("P0", "附图标记未解释", line_no, f"Mermaid 附图中的步骤标记 `{step_id}` 未在正文中出现", "确保附图步骤号与 2.1/2.3 节正文严格一致")
                )
        for mod_match in MODULE_IN_MERMAID_RE.finditer(m_line):
            numeral = mod_match.group(1) or mod_match.group(2)
            if numeral and numeral not in prose_blob and numeral not in seen_missing:
                seen_missing.add(numeral)
                findings.append(
                    AuditFinding("P0", "附图标记未解释", line_no, f"Mermaid 附图中的模块标记 `{numeral}` 未在正文中出现", "在 2.1 与 2.3 节正文中补充该模块附图标记定义")
                )
    return findings


def build_summary_payload(path: Path, title: str, prose_lines: list[tuple[int, str]], findings: list[AuditFinding]) -> dict:
    prose_chars = sum(len(re.sub(r"\s+", "", line)) for _, line in prose_lines)
    p0 = sum(1 for item in findings if item.severity == "P0")
    p1 = sum(1 for item in findings if item.severity == "P1")
    p2 = sum(1 for item in findings if item.severity == "P2")
    return {
        "file": str(path),
        "title": title,
        "title_length": len(re.sub(r"\s+", "", title)),
        "non_whitespace_prose_chars": prose_chars,
        "passed": p0 == 0,
        "p0_count": p0,
        "p1_count": p1,
        "p2_count": p2,
        "findings": [asdict(item) for item in findings],
    }


def render_console_report(payload: dict) -> str:
    header = (
        f"交底书质检结果：P0（错误）={payload['p0_count']} | "
        f"P1（警告）={payload['p1_count']} | "
        f"标题字数={payload['title_length']} | "
        f"正文非空字符数={payload['non_whitespace_prose_chars']}"
    )
    if not payload["findings"]:
        return f"{header}\n[PASS] 结构完整、附图标记一致且未检出 AI Slop 或专利实务禁用词。"

    rows = [
        header,
        "",
        "| 严重级别 | 检查项 | 行号 | 现象与问题 | 修改方案 |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for item in payload["findings"]:
        rows.append(
            f"| {item['severity']} | {item['category']} | {item['line']} | {item['message']} | {item['suggestion']} |"
        )
    return "\n".join(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="专利技术交底书结构、附图标记一致性与反 AI Slop 静态质检工具")
    parser.add_argument("disclosure", help="待检查的交底书 Markdown 文件路径")
    parser.add_argument("--report-out", default="", help="将 JSON 质检结果写入指定文件路径")
    parser.add_argument("--json", action="store_true", help="向标准输出打印 JSON 格式报告")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    target_path = Path(args.disclosure).resolve()
    if not target_path.is_file():
        print(f"[ERROR] 交底书文件不存在: {target_path}", file=sys.stderr)
        return 2

    raw_lines = target_path.read_text(encoding="utf-8").splitlines()
    prose_lines, mermaid_lines = split_prose_and_mermaid(raw_lines)

    title, title_findings = audit_title(prose_lines)
    findings: list[AuditFinding] = []
    findings.extend(title_findings)
    findings.extend(audit_structure(prose_lines))
    findings.extend(audit_prose_slop(prose_lines))
    findings.extend(audit_diagrams_and_numerals(prose_lines, mermaid_lines))

    payload = build_summary_payload(target_path, title, prose_lines, findings)
    if args.report_out:
        out_path = Path(args.report_out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(render_console_report(payload))

    return 1 if payload["p0_count"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
