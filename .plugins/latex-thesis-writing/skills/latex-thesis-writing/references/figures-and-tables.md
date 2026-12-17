# TikZ/PGFPlots 矢量绘图与三线表规范

## 1. 插图格式优先级与配图准则

插图格式优先级：**TikZ / PGFPlots 原生代码 > 外部矢量 PDF（`.pdf`） > 高分辨率位图（`.png` / `.jpg`，仅限实物照片、显微图像或系统界面截图，分辨率 ≥ 300 DPI）**。

### 1.1 配图判定条件

撰写或重构章节时，遇到以下内容应同步编写对应矢量图或数据表，并在正文中使用不可断行引用（如 `如图~\ref{fig:system_arch} 所示`、`见表~\ref{tab:ablation}`）：

| 正文论述内容 | 选用图表形式 | 复用样式与宏包 |
| --- | --- | --- |
| 论文总体研究内容组织、系统分层或模块拓扑 | TikZ 系统架构框图 | `block/module`、`block/bus`、`block/signal` |
| 算法执行步骤、状态判别分支、数据处理流水线 | TikZ 流程图 | `flow/start`、`flow/proc`、`flow/decide`、`flow/io`、`flow/arrow` |
| 随超参数/规模变化的实验曲线、训练收敛过程 | PGFPlots 折线图（读取 `figures/data/*.csv`） | `thesis` 坐标轴样式 |
| 多方法在离散类别或单指标上的开销/精度对比 | PGFPlots 柱状图（`ybar`） | `thesis` 坐标轴样式 |
| 多数据集×多指标精确数值对比、消融实验、参数清单 | `booktabs` 标准三线表 | `\toprule`、`\midrule`、`\bottomrule` |

若用户明确要求当前轮次仅撰写文字，则跳过绘图代码生成，在回复末尾列出建议补图的具体小节与图题。

### 1.2 命名与排版约束

- **样式统一**：优先复用工程 `setup/command.tex`（或 `setup/tikz-presets.tex`）中已定义的节点与坐标轴样式，不在各章节局部重复发明配色与字号；全文插图主色调保持一致（推荐黑白灰搭配单一低饱和冷色，确保黑白打印清晰可辨）。
- **标签命名**：语义化前缀命名，插图使用 `fig:<topic>`，表格使用 `tab:<topic>`，公式使用 `eq:<topic>`，章节使用 `ch:<topic>` / `sec:<topic>`，禁止使用 `fig:1` 等序号式标签。
- **图题与表题**：图题置于图下方，表题置于表上方，长度控制在 20 字以内且表意自明，结尾不加句号。
- **独立拆分**：超过 25 行的复杂 TikZ 图拆分至 `figures/tikz/<name>.tex`，在 `figure` 环境中通过 `\input{figures/tikz/<name>}` 引入，保持章节源码清晰。

## 2. 标准绘图代码模板

### 2.1 算法流程图（TikZ `flow/*`）

```latex
\begin{figure}[htbp]
    \centering
    \begin{tikzpicture}[node distance=1.0cm and 1.6cm]
        \node[flow/start]                              (start) {输入原始序列};
        \node[flow/proc, below=of start]               (feat)  {特征提取与归一化};
        \node[flow/decide, below=of feat]              (check) {误差小于阈值？};
        \node[flow/proc, right=1.8cm of check]         (adapt) {更新时序参数};
        \node[flow/start, below=1.1cm of check]        (end)   {输出最优配置};

        \draw[flow/arrow] (start) -- (feat);
        \draw[flow/arrow] (feat)  -- (check);
        \draw[flow/arrow] (check) -- node[left, font=\footnotesize] {满足} (end);
        \draw[flow/arrow] (check) -- node[above, font=\footnotesize] {未满足} (adapt);
        \draw[flow/arrow] (adapt) |- (feat);
    \end{tikzpicture}
    \caption{自适应参数迭代优化流程}
    \label{fig:opt_flow}
\end{figure}
```

### 2.2 系统模块架构图（TikZ `block/*`）

```latex
\begin{figure}[htbp]
    \centering
    \begin{tikzpicture}[node distance=0.9cm and 1.3cm]
        \node[block/module]                        (in)   {数据采集模块};
        \node[block/module, right=of in]           (proc) {特征编码模块};
        \node[block/module, right=of proc]         (dec)  {决策推理模块};
        \node[block/bus, below=1.0cm of proc]      (bus)  {共享缓存与状态总线};

        \draw[block/signal] (in)   -- (proc);
        \draw[block/signal] (proc) -- (dec);
        \draw[block/signal] (in.south)   -- (in.south   |- bus.north);
        \draw[block/signal] (proc.south) -- (proc.south |- bus.north);
        \draw[block/signal] (dec.south)  -- (dec.south  |- bus.north);
    \end{tikzpicture}
    \caption{系统总体模块架构}
    \label{fig:system_arch}
\end{figure}
```

### 2.3 数据驱动折线图（PGFPlots + CSV）

实验数据独立存放于 `figures/data/scaling.csv`（数据更新后重编即可，无需改动 `.tex`）：

```csv
batch,baseline,proposed
4,0.742,0.791
8,0.785,0.846
16,0.812,0.883
32,0.824,0.905
```

```latex
\begin{figure}[htbp]
    \centering
    \begin{tikzpicture}
        \begin{axis}[
            thesis,
            xlabel={批大小},
            ylabel={宏平均 F1},
            xmode=log,
            log basis x=2,
            xtick={4,8,16,32}
        ]
            \addplot+[mark=o] table[x=batch, y=proposed, col sep=comma] {figures/data/scaling.csv};
            \addlegendentry{本文方法}
            \addplot+[mark=square, dashed] table[x=batch, y=baseline, col sep=comma] {figures/data/scaling.csv};
            \addlegendentry{基线方法}
        \end{axis}
    \end{tikzpicture}
    \caption{不同批大小下的宏平均 F1 对比}
    \label{fig:batch_scaling}
\end{figure}
```

## 3. 标准三线表模板（`booktabs`）

学位论文表格严禁使用竖线与双横线；文字列左对齐（`l`），数值列统一小数位数并右对齐（`r`）或居中（`c`），最优指标用 `\textbf{}` 标示：

```latex
\begin{table}[htbp]
    \centering
    \caption{各方法在测试集上的性能与推理延迟对比}
    \label{tab:main_results}
    \begin{tabular}{lrrr}
        \toprule
        方法 & 准确率（\%） & 宏平均 F1（\%） & 单样本延迟（ms） \\
        \midrule
        Baseline-A~\cite{refA} & 84.6 & 82.1 & 19.4 \\
        Baseline-B~\cite{refB} & 87.3 & 85.0 & 24.8 \\
        本文方法               & \textbf{91.2} & \textbf{89.4} & \textbf{15.6} \\
        \bottomrule
    \end{tabular}
\end{table}
```

## 4. 单图独立编译与排障

调试复杂 `figures/tikz/<name>.tex` 时，无需每次完整编译整本论文，直接调用内置脚本单图验证并按需生成 PDF 或 PNG 预览：

```bash
bash <skill-dir>/scripts/compile_tikz.sh figures/tikz/system_arch.tex --png --dpi 300
```

常见版式故障修复：
- **节点文字重叠或连线穿模**：增大 `node distance=<垂直> and <水平>`，分支回跳线使用 `|-` 或 `-|` 正交折线替代斜穿直线。
- **宽图或宽表超出页芯（`Overfull \hbox`）**：优先调小 `pgfplots` 的 `width=0.8\linewidth` 或表格列间距 `\setlength{\tabcolsep}{4pt}`；确需整体缩放时使用 `\resizebox{\linewidth}{!}{...}`（注意缩放会连带缩小字号，图中最终字号不得低于 8 pt）。
- **整本论文含大量 TikZ 图导致编译缓慢**：在主文件序言区启用 `\usetikzlibrary{external}` 与 `\tikzexternalize[prefix=figures/tikz/cache/]`，并在 `xelatex` 命令中增加 `-shell-escape`。
