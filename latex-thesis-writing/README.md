# latex-thesis-writing

中文学位论文（本科、硕士、博士）LaTeX 写作与审查技能，采用三阶段渐进式披露组织：覆盖项目参数化脚手架与高校模板适配、章节内容与文献引用规范、中文学术语体去 AI 痕迹润色、TikZ/PGFPlots 矢量图表绘制，以及编译预检与盲审定稿复盘。

## 目录结构

```text
latex-thesis-writing/
├── SKILL.md                           # 技能入口与按需加载路由
├── README.md                          # 技能说明与来源引用
├── agents/
│   └── openai.yaml                    # Codex 禁用隐式触发配置
├── references/
│   ├── project-setup.md               # 工程搭建、高校模板适配与跨平台字体配置
│   ├── content-and-citations.md       # 章节结构、实验可复现性与文献引用规范
│   ├── academic-style.md              # 中文学术语体规范与去 AI 写作痕迹指南
│   ├── figures-and-tables.md          # TikZ/PGFPlots 矢量绘图与三线表规范
│   └── review-and-blind-audit.md      # 编译版式排查、定稿复盘与盲审匿名检查
├── scripts/
│   ├── scaffold_thesis.py             # 参数化工程脚手架与绘图预设增量注入工具
│   ├── check_thesis.py                # LaTeX 静态语法、引用完整性与盲审词预检工具
│   ├── compile_tikz.sh                # 基于 XeLaTeX 的独立 TikZ 矢量/位图编译工具
│   ├── check_figure_colors.py         # 插图色调与饱和度一致性分析工具
│   └── extract_pdf_figures.py         # PDF 参考文献内嵌图像提取工具
└── assets/
    ├── package.tex                    # 基础宏包与绘图库配置
    ├── format.tex                     # 版式参数与跨平台 CJK 字体回退链
    └── command.tex                    # 常用学术宏、代码样式与 TikZ/PGFPlots 样式预设
```

## 来源

重构与精炼自以下开源项目（已移除仓库级冗余与整目录拷贝工作流，重写为渐进式披露结构与跨平台脚本）：

- [zuoliangyu/LaTeX-Thesis-Writing](https://github.com/zuoliangyu/LaTeX-Thesis-Writing)（MIT License）
- [LSTM-Kirigaya/jinhui-skills (`skills/bishe-guider`)](https://github.com/LSTM-Kirigaya/jinhui-skills)
