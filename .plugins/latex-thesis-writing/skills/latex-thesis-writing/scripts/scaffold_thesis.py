#!/usr/bin/env python3
import argparse
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScaffoldConfig:
    mode: str
    target_dir: Path
    assets_dir: Path
    university: str
    degree: str
    title: str
    author: str
    advisor: str
    department: str
    major: str
    blind: bool
    force: bool


CHAPTER_SPECS = (
    ("01_introduction.tex", "绪论", "ch:introduction"),
    ("02_related_work.tex", "相关工作", "ch:related_work"),
    ("03_method.tex", "方法设计", "ch:method"),
    ("04_experiment.tex", "实验与分析", "ch:experiment"),
    ("05_conclusion.tex", "总结与展望", "ch:conclusion"),
)


def escape_latex(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def write_text_if_allowed(path: Path, content: str, force: bool) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def render_metadata_tex(cfg: ScaffoldConfig) -> str:
    blind_toggle = r"\thesisblindtrue" if cfg.blind else r"\thesisblindfalse"
    return "\n".join(
        [
            r"\newif\ifthesisblind",
            blind_toggle,
            rf"\newcommand{{\ThesisUniversity}}{{{escape_latex(cfg.university)}}}",
            rf"\newcommand{{\ThesisDegreeLabel}}{{{escape_latex(cfg.degree)}}}",
            rf"\newcommand{{\ThesisTitle}}{{{escape_latex(cfg.title)}}}",
            rf"\newcommand{{\ThesisDepartment}}{{{escape_latex(cfg.department)}}}",
            rf"\newcommand{{\ThesisMajor}}{{{escape_latex(cfg.major)}}}",
            rf"\newcommand{{\ThesisAuthor}}{{{escape_latex(cfg.author)}}}",
            rf"\newcommand{{\ThesisAdvisor}}{{{escape_latex(cfg.advisor)}}}",
            "",
        ]
    )


def render_thesis_tex() -> str:
    chapter_includes = "\n".join(
        f"\\include{{chapters/{filename[:-4]}}}" for filename, _, _ in CHAPTER_SPECS
    )
    return (
        "% !TEX program = xelatex\n"
        "\\documentclass[a4paper, 12pt, oneside, openany]{book}\n\n"
        "\\input{setup/metadata.tex}\n"
        "\\input{setup/package.tex}\n"
        "\\input{setup/format.tex}\n"
        "\\input{setup/command.tex}\n\n"
        "\\usepackage[backend=biber, style=numeric]{biblatex}\n"
        "\\addbibresource{refs.bib}\n\n"
        "\\begin{document}\n\n"
        "\\frontmatter\n"
        "\\include{setup/titlepage}\n"
        "\\tableofcontents\n"
        "\\include{chapters/abstract}\n\n"
        "\\mainmatter\n"
        f"{chapter_includes}\n\n"
        "\\backmatter\n"
        "\\emergencystretch=2em\n"
        "\\printbibliography[heading=bibintoc, title={参考文献}]\n"
        "\\ifthesisblind\\else\\include{chapters/acknowledgement}\\fi\n\n"
        "\\end{document}\n"
    )


def render_titlepage_tex() -> str:
    return (
        "\\begin{titlepage}\n"
        "\\thispagestyle{empty}\n"
        "\\begin{center}\n"
        "    \\vspace*{2.2cm}\n"
        "    {\\huawenzhongsong\\fontsize{26pt}{39pt}\\selectfont\n"
        "     \\ifthesisblind\\ThesisDegreeLabel\\else\\ThesisUniversity\\ThesisDegreeLabel\\fi\\par}\n"
        "    \\vspace{3.0cm}\n"
        "    {\\heiti\\fontsize{22pt}{33pt}\\selectfont \\ThesisTitle\\par}\n"
        "    \\vspace{4.8cm}\n"
        "    {\\huawenzhongsong\\fontsize{16pt}{24pt}\\selectfont\n"
        "    \\begin{tabular}{cc}\n"
        "        学科专业： & \\underline{\\makebox[7cm][c]{\\ThesisMajor}} \\\\[1.2em]\n"
        "        \\ifthesisblind\n"
        "        论文编号： & \\underline{\\makebox[7cm][c]{盲审匿名版}} \\\\\n"
        "        \\else\n"
        "        所在学院： & \\underline{\\makebox[7cm][c]{\\ThesisDepartment}} \\\\[1.2em]\n"
        "        作者姓名： & \\underline{\\makebox[7cm][c]{\\ThesisAuthor}} \\\\[1.2em]\n"
        "        指导教师： & \\underline{\\makebox[7cm][c]{\\ThesisAdvisor}} \\\\\n"
        "        \\fi\n"
        "    \\end{tabular}}\n"
        "\\end{center}\n"
        "\\vfill\n"
        "\\end{titlepage}\n"
    )


def render_abstract_tex() -> str:
    return (
        "\\newpage\n"
        "\\thispagestyle{plain}\n"
        "\\begin{center}\n"
        "    \\heiti\\fontsize{18pt}{27pt}\\selectfont 摘\\hskip1em 要\n"
        "\\end{center}\n"
        "\\vspace{2.8mm}\n\n"
        "在此撰写中文摘要正文（研究背景、核心方法与关键量化结果）。\n\n"
        "\\vspace{\\baselineskip}\n"
        "\\noindent{\\heiti 关键词：}关键词一；关键词二；关键词三\n\n"
        "\\newpage\n"
        "\\thispagestyle{plain}\n"
        "\\begin{center}\n"
        "    \\bfseries\\fontsize{18pt}{27pt}\\selectfont Abstract\n"
        "\\end{center}\n"
        "\\vspace{2.8mm}\n\n"
        "Write the English abstract here, matching the quantitative conclusions of the Chinese abstract.\n\n"
        "\\vspace{\\baselineskip}\n"
        "\\noindent{\\bfseries Keywords:} keyword 1; keyword 2; keyword 3\n"
    )


def render_chapter_tex(heading: str, label: str) -> str:
    return (
        f"\\chapter{{{heading}}}\n"
        f"\\label{{{label}}}\n\n"
        "\\section{引言}\n\n"
        "本章正文待撰写。\n\n"
        "\\section{本章小结}\n\n"
        "本节概括本章核心工作。\n"
    )


def render_acknowledgement_tex() -> str:
    return (
        "\\chapter*{致\\hskip1em 谢}\n"
        "\\addcontentsline{toc}{chapter}{致谢}\n\n"
        "在此撰写致谢内容（盲审模式下本文件不会编入正文）。\n"
    )


def render_makefile() -> str:
    return (
        "TARGET = thesis\n"
        "LATEX  = xelatex -interaction=nonstopmode -file-line-error\n"
        "BIB    = biber\n\n"
        ".PHONY: all quick clean view\n\n"
        "all: $(TARGET).pdf\n\n"
        "$(TARGET).pdf: $(TARGET).tex refs.bib setup/*.tex chapters/*.tex\n"
        "\t$(LATEX) $(TARGET)\n"
        "\t-$(BIB) $(TARGET)\n"
        "\t$(LATEX) $(TARGET)\n"
        "\t$(LATEX) $(TARGET)\n"
        "\t@! grep -Eq 'Reference .* undefined|Citation .* undefined' $(TARGET).log || "
        "(echo '[WARN] 存在未解析的交叉引用或文献引用' && exit 0)\n\n"
        "quick:\n"
        "\t$(LATEX) $(TARGET)\n\n"
        "clean:\n"
        "\trm -f *.aux *.log *.out *.bbl *.bcf *.blg *.run.xml *.synctex.gz *.toc *.lof *.lot\n"
        "\trm -f chapters/*.aux setup/*.aux\n\n"
        "view: $(TARGET).pdf\n"
        "\t@case \"$$(uname -s)\" in \\\n"
        "\t\tDarwin*) open $(TARGET).pdf ;; \\\n"
        "\t\tLinux*)  xdg-open $(TARGET).pdf ;; \\\n"
        "\t\t*)       cmd /c start $(TARGET).pdf ;; \\\n"
        "\tesac\n"
    )


def render_gitignore() -> str:
    return (
        "*.aux\n"
        "*.bbl\n"
        "*.bcf\n"
        "*.blg\n"
        "*.fdb_latexmk\n"
        "*.fls\n"
        "*.lof\n"
        "*.log\n"
        "*.lot\n"
        "*.out\n"
        "*.run.xml\n"
        "*.synctex.gz\n"
        "*.toc\n"
        "figures/tikz/cache/\n"
        ".DS_Store\n"
    )


def render_progress_md(cfg: ScaffoldConfig, template_kind: str) -> str:
    mode_label = "盲审匿名版" if cfg.blind else "正式版"
    chapter_rows = "\n".join(
        f"| `{name}` | {heading} | 未开始 |" for name, heading, _ in CHAPTER_SPECS
    )
    return (
        "# 论文写作进度记录\n\n"
        "## 基本信息\n\n"
        f"- 论文题目：{cfg.title}\n"
        f"- 学校与类别：{cfg.university} · {cfg.degree}\n"
        f"- 模板形态：{template_kind}\n"
        f"- 当前输出模式：{mode_label}\n\n"
        "## 章节状态\n\n"
        "| 文件 | 章节 | 状态 |\n"
        "| --- | --- | --- |\n"
        "| `chapters/abstract.tex` | 中英文摘要 | 未开始 |\n"
        f"{chapter_rows}\n"
        "| `chapters/acknowledgement.tex` | 致谢 | 未开始 |\n\n"
        "## 待办与风险项\n\n"
        "- [ ] 核对学校学位论文格式规范与参考文献国标样式\n"
        "- [ ] 补充 `refs.bib` 真实文献条目\n"
    )


def ensure_workspace_dirs(target_dir: Path) -> None:
    for rel in ("figures/tikz", "figures/data", "setup"):
        (target_dir / rel).mkdir(parents=True, exist_ok=True)


def run_augment(cfg: ScaffoldConfig) -> int:
    ensure_workspace_dirs(cfg.target_dir)
    preset_src = cfg.assets_dir / "command.tex"
    preset_dst = cfg.target_dir / "setup" / "tikz-presets.tex"
    if not preset_dst.exists() or cfg.force:
        shutil.copyfile(preset_src, preset_dst)
    write_text_if_allowed(
        cfg.target_dir / "thesis-progress.md",
        render_progress_md(cfg, "高校官方模板 + 矢量绘图预设"),
        cfg.force,
    )
    print(f"[OK] 已向现有工程注入绘图预设与目录: {cfg.target_dir}")
    print("     在主文档导言区添加 \\input{setup/tikz-presets.tex} 即可复用 flow/*、block/* 与 thesis 样式。")
    return 0


def run_full(cfg: ScaffoldConfig) -> int:
    main_tex = cfg.target_dir / "thesis.tex"
    if main_tex.exists() and not cfg.force:
        print(
            f"[ABORT] 目标目录已存在 {main_tex}；若确认覆盖请显式传入 --force，或改用 --mode augment。",
            file=sys.stderr,
        )
        return 1

    ensure_workspace_dirs(cfg.target_dir)
    (cfg.target_dir / "chapters").mkdir(parents=True, exist_ok=True)

    for asset_name in ("package.tex", "format.tex", "command.tex"):
        shutil.copyfile(
            cfg.assets_dir / asset_name,
            cfg.target_dir / "setup" / asset_name,
        )

    files_to_write = {
        cfg.target_dir / "thesis.tex": render_thesis_tex(),
        cfg.target_dir / "Makefile": render_makefile(),
        cfg.target_dir / ".gitignore": render_gitignore(),
        cfg.target_dir / "refs.bib": "% BibLaTeX 参考文献数据库\n",
        cfg.target_dir / "setup" / "metadata.tex": render_metadata_tex(cfg),
        cfg.target_dir / "setup" / "titlepage.tex": render_titlepage_tex(),
        cfg.target_dir / "chapters" / "abstract.tex": render_abstract_tex(),
        cfg.target_dir / "chapters" / "acknowledgement.tex": render_acknowledgement_tex(),
        cfg.target_dir / "thesis-progress.md": render_progress_md(cfg, "通用中文学位论文骨架"),
    }
    for filename, heading, label in CHAPTER_SPECS:
        files_to_write[cfg.target_dir / "chapters" / filename] = render_chapter_tex(heading, label)

    for path, content in files_to_write.items():
        write_text_if_allowed(path, content, force=True)

    print(f"[OK] 已生成参数化中文学位论文工程: {cfg.target_dir}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="生成参数化 LaTeX 学位论文骨架或向现有官方模板注入绘图预设")
    parser.add_argument("--mode", choices=("full", "augment"), default="full")
    parser.add_argument("--target", required=True, help="论文工程目标目录")
    parser.add_argument("--university", default="示例大学")
    parser.add_argument("--degree", default="学位论文")
    parser.add_argument("--title", default="学位论文题目")
    parser.add_argument("--author", default="作者姓名")
    parser.add_argument("--advisor", default="指导教师")
    parser.add_argument("--department", default="学院名称")
    parser.add_argument("--major", default="专业名称")
    parser.add_argument("--blind", action="store_true", help="启用盲审匿名模式")
    parser.add_argument("--force", action="store_true", help="允许覆盖已存在的骨架文件")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    assets_dir = Path(__file__).resolve().parent.parent / "assets"
    if not assets_dir.is_dir():
        print(f"[ERROR] 未找到内置 assets 目录: {assets_dir}", file=sys.stderr)
        return 1

    cfg = ScaffoldConfig(
        mode=args.mode,
        target_dir=Path(args.target).resolve(),
        assets_dir=assets_dir,
        university=args.university,
        degree=args.degree,
        title=args.title,
        author=args.author,
        advisor=args.advisor,
        department=args.department,
        major=args.major,
        blind=args.blind,
        force=args.force,
    )
    if cfg.mode == "augment":
        return run_augment(cfg)
    return run_full(cfg)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
