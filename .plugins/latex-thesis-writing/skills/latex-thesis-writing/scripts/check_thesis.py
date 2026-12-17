#!/usr/bin/env python3
import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

VERBATIM_ENVS = frozenset({"verbatim", "Verbatim", "lstlisting", "minted"})
FLOAT_ENVS = frozenset({"figure", "figure*", "table", "table*"})
VALID_LABEL_PREFIXES = ("ch:", "sec:", "subsec:", "fig:", "tab:", "eq:", "alg:", "lst:", "app:")

FORBIDDEN_STYLE_PATTERNS = (
    ("首次提出", "P0", "夸大创新表述，建议改为具体限定的贡献描述"),
    ("重大突破", "P0", "夸大成果表述，建议替换为具体量化提升"),
    ("特大创新", "P0", "夸大创新表述，盲审高风险词"),
    ("革命性", "P0", "绝对化宣传用语，建议删除"),
    ("世界领先", "P0", "绝对化比较用语，建议替换为可核验对比结论"),
    ("世界第一", "P0", "绝对化比较用语，建议替换为可核验对比结论"),
    ("我们认为", "P1", "第一人称复数视角，建议改为“本文认为”或客观陈述"),
    ("我们提出", "P1", "第一人称复数视角，建议改为“本文提出”"),
    ("笔者", "P1", "非标准学位论文人称，建议改为“本文”"),
    ("本文章", "P1", "口语化指代，建议改为“本文”或“本论文”"),
)

LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
REF_RE = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref|pageref)\{([^}]+)\}")
CITE_RE = re.compile(r"\\(?:cite|parencite|textcite|autocite|supercite|citep|citet)\*?(?:\[[^\]]*\])*\{([^}]+)\}")
EMPTY_REF_RE = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref)\{\s*\}")
EMPTY_CITE_RE = re.compile(r"\\(?:cite|parencite|textcite|autocite|supercite|citep|citet)\*?(?:\[[^\]]*\])*\{\s*\}")
ENV_TOKEN_RE = re.compile(r"\\(begin|end)\{([a-zA-Z0-9_*]+)\}")
BIB_ENTRY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
BIB_COMMENT_TYPES = frozenset({"comment", "preamble", "string"})


@dataclass(frozen=True)
class Finding:
    severity: str
    category: str
    file: str
    line: int
    message: str


def strip_line_comment(line: str) -> str:
    idx = 0
    length = len(line)
    while idx < length:
        if line[idx] == "%":
            backslashes = 0
            probe = idx - 1
            while probe >= 0 and line[probe] == "\\":
                backslashes += 1
                probe -= 1
            if backslashes % 2 == 0:
                return line[:idx]
        idx += 1
    return line


def sanitize_tex_lines(raw_text: str) -> list[str]:
    sanitized: list[str] = []
    active_verbatim: str | None = None
    for raw_line in raw_text.splitlines():
        if active_verbatim is not None:
            end_tag = f"\\end{{{active_verbatim}}}"
            if end_tag in raw_line:
                active_verbatim = None
                sanitized.append(end_tag)
            else:
                sanitized.append("")
            continue

        clean = strip_line_comment(raw_line)
        entered_verbatim: str | None = None
        for env_name in VERBATIM_ENVS:
            begin_tag = f"\\begin{{{env_name}}}"
            end_tag = f"\\end{{{env_name}}}"
            if begin_tag in clean and end_tag not in clean:
                entered_verbatim = env_name
                clean = begin_tag
                break
        if entered_verbatim is not None:
            active_verbatim = entered_verbatim
        sanitized.append(clean)
    return sanitized


def collect_tex_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix == ".tex" else []
    return sorted(
        p for p in target.rglob("*.tex")
        if "cache" not in p.parts and not p.name.startswith(".")
    )


def collect_bib_keys(project_dir: Path) -> set[str]:
    keys: set[str] = set()
    for bib_path in sorted(project_dir.rglob("*.bib")):
        raw = bib_path.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", raw):
            entry_type = match.group(1).lower()
            if entry_type not in BIB_COMMENT_TYPES:
                keys.add(match.group(2).strip())
    return keys


def check_encoding_and_controls(rel_file: str, raw_bytes: bytes) -> tuple[str | None, list[Finding]]:
    findings: list[Finding] = []
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        findings.append(Finding("P2", "编码规范", rel_file, 1, "存在 UTF-8 BOM 头，建议保存为无 BOM UTF-8"))
        raw_bytes = raw_bytes[3:]
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(Finding("P0", "编码规范", rel_file, 1, f"非 UTF-8 编码，XeLaTeX 编译会乱码或失败: {exc}"))
        return None, findings

    for line_no, line in enumerate(text.splitlines(), start=1):
        bad_codes = [f"0x{ord(ch):02X}" for ch in line if ord(ch) < 32 and ch not in ("\t", "\r")]
        if bad_codes:
            findings.append(Finding("P0", "非法控制字符", rel_file, line_no, f"包含非法控制字符: {', '.join(bad_codes)}"))
    return text, findings


def check_braces_and_envs(rel_file: str, lines: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    brace_depth = 0
    first_unclosed_brace_line = 0
    env_stack: list[tuple[str, int, bool]] = []

    for line_no, line in enumerate(lines, start=1):
        unescaped = re.sub(r"\\[{}]", "", line)
        for ch in unescaped:
            if ch == "{":
                if brace_depth == 0:
                    first_unclosed_brace_line = line_no
                brace_depth += 1
            elif ch == "}":
                brace_depth -= 1
                if brace_depth < 0:
                    findings.append(Finding("P0", "花括号配对", rel_file, line_no, "存在多余的右花括号 `}`"))
                    brace_depth = 0

        if r"\caption" in line and env_stack:
            top_name, top_line, _ = env_stack[-1]
            env_stack[-1] = (top_name, top_line, True)

        for match in ENV_TOKEN_RE.finditer(line):
            action, env_name = match.group(1), match.group(2)
            if action == "begin":
                has_caption = r"\caption" in line
                env_stack.append((env_name, line_no, has_caption))
                continue

            if not env_stack:
                findings.append(Finding("P0", "环境配对", rel_file, line_no, f"多余的 \\end{{{env_name}}}"))
                continue

            open_name, open_line, had_caption = env_stack.pop()
            if open_name != env_name:
                findings.append(
                    Finding(
                        "P0",
                        "环境配对",
                        rel_file,
                        line_no,
                        f"\\begin{{{open_name}}}（第 {open_line} 行）被 \\end{{{env_name}}} 错误闭合",
                    )
                )
            elif open_name in FLOAT_ENVS and not had_caption:
                findings.append(
                    Finding("P1", "图表题注", rel_file, open_line, f"{open_name} 环境缺少 \\caption{{}}")
                )

    if brace_depth > 0:
        findings.append(
            Finding("P0", "花括号配对", rel_file, first_unclosed_brace_line, f"未闭合的左花括号 `{{` 共 {brace_depth} 处")
        )
    for open_name, open_line, _ in env_stack:
        findings.append(Finding("P0", "环境配对", rel_file, open_line, f"环境 \\begin{{{open_name}}} 未闭合"))
    return findings


def check_line_rules(
    rel_file: str,
    lines: list[str],
    blind_enabled: bool,
    blind_terms: list[str],
    labels: dict[str, tuple[str, int]],
    refs: list[tuple[str, str, int]],
    cites: list[tuple[str, str, int]],
) -> list[Finding]:
    findings: list[Finding] = []
    for line_no, line in enumerate(lines, start=1):
        if EMPTY_CITE_RE.search(line):
            findings.append(Finding("P0", "空文献引用", rel_file, line_no, "存在空的 \\cite{} 调用"))
        if EMPTY_REF_RE.search(line):
            findings.append(Finding("P0", "空交叉引用", rel_file, line_no, "存在空的 \\ref{} 调用"))
        if r"\subsubsection" in line:
            findings.append(
                Finding("P1", "标题层级", rel_file, line_no, "使用了四级标题 \\subsubsection，建议使用段首加粗替代")
            )

        for phrase, severity, advice in FORBIDDEN_STYLE_PATTERNS:
            if phrase in line:
                findings.append(Finding(severity, "学术用词规范", rel_file, line_no, f"出现“{phrase}”：{advice}"))

        if blind_enabled:
            for term in blind_terms:
                if term and term in line:
                    findings.append(
                        Finding("P0", "盲审匿名化", rel_file, line_no, f"检出盲审敏感词“{term}”")
                    )

        for lbl_match in LABEL_RE.finditer(line):
            lbl = lbl_match.group(1).strip()
            if lbl in labels:
                prev_file, prev_line = labels[lbl]
                findings.append(
                    Finding("P0", "重复标签", rel_file, line_no, f"重复定义 \\label{{{lbl}}}（首次见于 {prev_file}:{prev_line}）")
                )
            else:
                labels[lbl] = (rel_file, line_no)
            if not lbl.startswith(VALID_LABEL_PREFIXES):
                findings.append(
                    Finding("P2", "标签命名", rel_file, line_no, f"\\label{{{lbl}}} 建议使用 ch:/sec:/fig:/tab:/eq: 等语义前缀")
                )

        for ref_match in REF_RE.finditer(line):
            for key in ref_match.group(1).split(","):
                cleaned_key = key.strip()
                if cleaned_key:
                    refs.append((cleaned_key, rel_file, line_no))

        for cite_match in CITE_RE.finditer(line):
            for key in cite_match.group(1).split(","):
                cleaned_key = key.strip()
                if cleaned_key:
                    cites.append((cleaned_key, rel_file, line_no))

    return findings


def check_project_cross_links(
    is_directory_scan: bool,
    project_root: Path,
    blind_enabled: bool,
    labels: dict[str, tuple[str, int]],
    refs: list[tuple[str, str, int]],
    cites: list[tuple[str, str, int]],
) -> list[Finding]:
    if not is_directory_scan:
        return []

    findings: list[Finding] = []
    for ref_key, rel_file, line_no in refs:
        if ref_key not in labels:
            findings.append(Finding("P0", "未定义交叉引用", rel_file, line_no, f"引用的标签 `{ref_key}` 未在工程中定义"))

    bib_keys = collect_bib_keys(project_root)
    cited_set = {key for key, _, _ in cites}
    if bib_keys or cited_set:
        for cite_key, rel_file, line_no in cites:
            if cite_key not in bib_keys:
                findings.append(Finding("P0", "未定义文献键", rel_file, line_no, f"文献键 `{cite_key}` 不存在于 .bib 文件"))
        for unused_key in sorted(bib_keys - cited_set):
            findings.append(Finding("P1", "未引用文献条目", "refs.bib", 1, f".bib 条目 `{unused_key}` 未在正文中被引用"))

    metadata_file = project_root / "setup" / "metadata.tex"
    if blind_enabled and metadata_file.is_file():
        meta_text = "\n".join(sanitize_tex_lines(metadata_file.read_text(encoding="utf-8", errors="replace")))
        if r"\thesisblindfalse" in meta_text:
            findings.append(
                Finding("P0", "盲审开关", "setup/metadata.tex", 2, "当前处于 \\thesisblindfalse，送审前须切换为 \\thesisblindtrue")
            )
    return findings


def audit_target(target: Path, blind_enabled: bool, blind_terms: list[str]) -> tuple[int, list[Finding]]:
    is_dir = target.is_dir()
    root_dir = target if is_dir else target.parent
    tex_files = collect_tex_files(target)
    findings: list[Finding] = []
    labels: dict[str, tuple[str, int]] = {}
    refs: list[tuple[str, str, int]] = []
    cites: list[tuple[str, str, int]] = []

    for tex_path in tex_files:
        rel_file = str(tex_path.relative_to(root_dir)) if is_dir else tex_path.name
        raw_bytes = tex_path.read_bytes()
        decoded, enc_findings = check_encoding_and_controls(rel_file, raw_bytes)
        findings.extend(enc_findings)
        if decoded is None:
            continue
        clean_lines = sanitize_tex_lines(decoded)
        findings.extend(check_braces_and_envs(rel_file, clean_lines))
        findings.extend(
            check_line_rules(rel_file, clean_lines, blind_enabled, blind_terms, labels, refs, cites)
        )

    findings.extend(check_project_cross_links(is_dir, root_dir, blind_enabled, labels, refs, cites))
    return len(tex_files), findings


def format_markdown_report(file_count: int, findings: list[Finding]) -> str:
    counts = {"P0": 0, "P1": 0, "P2": 0}
    for item in findings:
        counts[item.severity] = counts.get(item.severity, 0) + 1

    lines = [
        f"扫描 `.tex` 文件数：{file_count} | P0（错误）：{counts['P0']} | P1（警告）：{counts['P1']} | P2（提示）：{counts['P2']}",
    ]
    if not findings:
        lines.append("[PASS] 未检出语法、引用或规范问题。")
        return "\n".join(lines)

    lines.extend(
        [
            "",
            "| 严重级别 | 检查项 | 位置 | 现象与问题 |",
            "| --- | --- | --- | --- |",
        ]
    )
    for item in findings:
        lines.append(f"| {item.severity} | {item.category} | `{item.file}:{item.line}` | {item.message} |")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LaTeX 学位论文静态语法、引用完整性与盲审匿名预检工具")
    parser.add_argument("target", nargs="?", default=".", help="待检查的论文工程目录或单个 .tex 文件")
    parser.add_argument("--blind", action="store_true", help="启用盲审匿名化检查")
    parser.add_argument("--blind-terms", default="", help="逗号分隔的盲审敏感词列表（校名、导师名、作者名等）")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出结果")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.target).resolve()
    if not target.exists():
        print(f"[ERROR] 路径不存在: {target}", file=sys.stderr)
        return 2

    blind_terms = [item.strip() for item in args.blind_terms.split(",") if item.strip()]
    blind_enabled = args.blind or bool(blind_terms)
    file_count, findings = audit_target(target, blind_enabled, blind_terms)

    if args.json:
        payload = {
            "scanned_files": file_count,
            "p0_count": sum(1 for f in findings if f.severity == "P0"),
            "p1_count": sum(1 for f in findings if f.severity == "P1"),
            "p2_count": sum(1 for f in findings if f.severity == "P2"),
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_markdown_report(file_count, findings))

    has_p0 = any(f.severity == "P0" for f in findings)
    return 1 if has_p0 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
