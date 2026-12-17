# 工程搭建、高校模板适配与字体配置

## 1. 工程初始化决策流程

处理新论文工程时，按以下顺序决策，严禁通过 `git clone` 外部模板仓库后整目录拷贝带示例正文的模板：

1. **检索现有工程**：检查目标工作区是否已包含 `.cls`、`thesis.tex`、`main.tex` 或高校官方模板压缩包。
2. **优先采用高校官方模板**：
   - 若用户已提供高校官方 LaTeX 模板（如 `thuthesis`、`zjuthesis`、`ustcthesis`、`hustthesis` 等），直接在该模板基础上组织章节；
   - 如需在官方模板中补充矢量绘图样式预设（`flow/*`、`block/*`、`thesis`）与规范化子目录（`figures/tikz/`、`figures/data/`、`thesis-progress.md`），执行增量注入模式：
     ```bash
     python3 <skill-dir>/scripts/scaffold_thesis.py --mode augment --target <project-dir>
     ```
3. **无官方模板时的参数化脚手架**：
   - 若用户尚未准备模板，先询问其所在高校是否发布官方 LaTeX 模板；
   - 仅在用户确认使用通用中文学位论文骨架时，运行 `full` 模式直接生成纯净参数化骨架（不含任何示例论文正文）：
     ```bash
     python3 <skill-dir>/scripts/scaffold_thesis.py \
       --mode full \
       --target <project-dir> \
       --university "某某大学" \
       --degree "硕士学位论文" \
       --title "论文题目" \
       --author "作者姓名" \
       --advisor "导师姓名" \
       --department "学院名称" \
       --major "专业名称"
     ```
   - 如需直接生成盲审匿名工程，追加 `--blind` 参数（自动开启 `\thesisblindtrue`，隐藏封面、页眉及致谢中的学校与个人信息）。

## 2. 推荐工程目录结构

```text
<project-dir>/
├── thesis.tex                  # 编译主入口
├── Makefile                    # xelatex + biber 编译与清理规则
├── refs.bib                    # BibLaTeX / BibTeX 文献数据库
├── thesis-progress.md          # 章节进度与待办问题记录
├── setup/
│   ├── metadata.tex            # 校名、题目、作者、盲审开关等单一数据源
│   ├── package.tex             # 宏包与绘图库引入
│   ├── format.tex              # 页面几何、标题字号、页眉页脚与字体回退链
│   ├── command.tex             # 学术缩写宏、代码清单样式与 TikZ/PGFPlots 预设
│   └── titlepage.tex           # 封面与原创性声明（自动响应 \ifthesisblind）
├── chapters/
│   ├── abstract.tex            # 中英文摘要与关键词
│   ├── 01_introduction.tex     # 绪论
│   ├── 02_related_work.tex     # 相关工作 / 理论基础
│   ├── 03_method.tex           # 核心方法 / 系统设计
│   ├── 04_experiment.tex       # 实验与结果分析
│   ├── 05_conclusion.tex       # 总结与展望
│   └── acknowledgement.tex     # 致谢（盲审模式下自动省略或泛化）
└── figures/
    ├── tikz/                   # 独立 TikZ 源码（通过 \input 引入）
    └── data/                   # PGFPlots 读取的 CSV / TSV 实验数据
```

## 3. 高校格式定制速查表

收到高校格式规范文档（PDF 或 Word 规范说明）时，按表定位并调整 `setup/format.tex`、`setup/metadata.tex` 与 `thesis.tex`：

| 参数项 | 通用默认值 | 高校常见变体 | 配置位置 |
| --- | --- | --- | --- |
| 页边距 | 上下 2.54 cm，左右 3.17 cm | 左装订线 3.0~3.5 cm，其余 2.5 cm | `setup/format.tex` 中 `\geometry{}` |
| 正文字号与行距 | 小四号（12 pt），1.5 倍行距 | 四号（14 pt）或固定 20 pt 行距 | `thesis.tex` 文档类选项与 `\linespread{}` |
| 章标题格式 | 黑体小二（18 pt）居中 | 黑体三号（16 pt）居中或左对齐 | `setup/format.tex` 中 `\titleformat{\chapter}` |
| 节/小节标题 | 黑体三号（16 pt）/ 四号（14 pt）左对齐 | 宋体加粗或四号/小四号组合 | `setup/format.tex` 中 `\titleformat{\section}` |
| 页眉内容 | 校名 + 学位论文类别（五号居中） | 奇偶页分别显示章标题与论文题目 | `setup/format.tex` 中 `\fancyhead`（配合 `twoside`） |
| 图表与公式编号 | 按章连续编号（如 `3.1`） | 连字符分隔（如 `3-1`） | `\renewcommand{\thefigure}{\thechapter-\arabic{figure}}` |
| 参考文献著录 | `biblatex` `style=numeric` | 国标 `GB/T 7714-2015` | 安装 `biblatex-gb7714-2015` 后设 `style=gb7714-2015` |

## 4. 跨平台中文字体配置与排障

`assets/format.tex` 内置了编译期字体自动探测回退链，确保同一份源码在 Windows、Linux 与 macOS 上均可直接通过 `xelatex` 编译：

| 字体角色 | Windows 优先字体 | Linux 开源回退字体 | macOS 系统回退字体 |
| --- | --- | --- | --- |
| 中文正文（`\songti`） | `SimSun` | `Noto Serif CJK SC` | `Songti SC` |
| 中文标题（`\heiti`） | `SimHei` | `Noto Sans CJK SC` | `Heiti SC` |
| 仿宋/中文等宽（`\fangsong`） | `FangSong` | `Noto Serif CJK SC` | `STFangsong` |
| 封面校名（`\huawenzhongsong`） | `STZhongsong` | `Noto Serif CJK SC` | `STZhongsong` / `STSong` |
| 西文衬线/无衬线/等宽 | `Times New Roman` / `Arial` / `Courier New` | `Liberation` 或 `TeX Gyre` 系列 | 系统同名西文字体或 `TeX Gyre` 系列 |

常见字体故障处理：
- **Linux 容器或服务器缺少中文字体**：安装 `fonts-noto-cjk`、`fonts-noto-cjk-extra` 与 `fonts-liberation`，然后运行 `fc-cache -fv`。
- **排查本机可用字体族精确名称**：执行 `fc-list :lang=zh family | sort -u`，将精确族名填入 `\setCJKmainfont{}`。
- **Overleaf 在线环境**：将学校要求但服务器缺失的字体文件置于工程 `fonts/` 目录，使用 `\setCJKmainfont[Path=fonts/, AutoFakeBold=2.5]{SimSun.ttf}` 显式加载；禁止将受版权保护的商业字体随公开仓库分发。
- **日志出现 `Missing character: There is no ... in font`**：定位对应生僻字、数学符号或误混入的 Unicode 特殊字符，数学符号统一改写为 `$...$` 数学模式宏。
