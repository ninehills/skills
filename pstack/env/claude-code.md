# Claude Code 环境适配说明（`env=claude-code`）

当 `env` 指定为 `claude-code` 时，每个会话启动后读取本文档一次。本文档定义 `pstack` 在 **Anthropic Claude Code**（`claude` CLI 及 IDE 集成端）环境下的 `Agent` 子智能体编排、模型与推理等级映射、工作树隔离、会话 JSONL 记录审计及任务管理规范。设 `<pstack-dir>` 为包含根 [`SKILL.md`](../SKILL.md) 的绝对路径。

---

## 1. 调用入口与当前会话识别

- **宿主形态**：Claude Code 交互式 CLI（`claude`）、非交互模式（`claude -p`）及 IDE 扩展。
- **技能发现与调用**：技能安装于项目级 `.claude/skills/pstack/`（或 `.agents/skills/pstack/`）或用户级 `~/.claude/skills/pstack/`；在对话中通过 `/pstack <任务或子命令>` 显式触发。
- **内部子模块加载**：由于 `pstack` 已整合为单一技能，内部切换或调用子工作流、任务剧本与工程原则时，直接使用 `Read` 工具读取 `<pstack-dir>/workflows/<name>.md`、`<pstack-dir>/playbooks/<name>.md` 或 `<pstack-dir>/principles/<name>.md`，无需调用 `Skill` 工具。
- **文件检索工具**：优先调用会话内置的 `Grep`、`Glob`、`Read` 工具；无内置检索工具时通过 `Bash` 执行 `rg`。

---

## 2. 模型与推理等级管理

### 可用目录动态探测（供 `/pstack setup` 与运行时回退使用）

1. 检查当前会话 `Agent` 工具 schema 所声明的 `model` 可选值（标准环境中为 `opus`、`sonnet`、`haiku`、`fable` 等模型别名，自定义网关环境中以实际允许的模型标识为准）以及 `effort` 可选值（`low`、`medium`、`high`、`xhigh`、`max`）。
2. 若当前环境连接了自定义模型网关（如通过 `ANTHROPIC_BASE_URL` 或路由代理配置了多模型），可结合当前会话环境或用户确认的模型标识写入配置。

### 角色运行器配置语法

在 Claude Code 角色配置文件中，单个具体运行器的书写格式如下：

```text
<model>@<effort>
```

- 亦兼容以空格分隔的 `<model> <effort>`（如 `opus@xhigh` 或 `opus xhigh`、`opus@high`、`fable@high`、`sonnet@medium`、`haiku@low`）。解析时提取模型标识传入 `Agent` 工具的 `model` 参数，提取末端推理等级传入 `effort` 参数。
- 配置值为 `inherit-parent` 或 `auto` 时，调用 `Agent` 工具时省略 `model` 参数，使子智能体直接沿用当前父会话模型。
- **推理等级上限**：`pstack` 角色推理等级上限为 `xhigh`，禁止向任何角色传入高于 `xhigh` 的等级。

### 多模型面板与厂商多样性说明

- 标准 Anthropic 官方订阅下，`Agent` 工具仅调度 Anthropic Claude 模型家族（`fable`、`opus`、`sonnet`、`haiku` 同属单一厂商）。执行 `/pstack arena` 与 `/pstack interrogate` 时，可组合 `fable@high`、`opus@high`、`sonnet@high`（或同模型的独立候选方向）运行并行面板；同时在 `arena` Phase C 与 `/pstack show-me-your-work` 轨迹复核中跳过依赖异构厂商的交叉评审，并在报告中说明单厂商运行范围。
- 若当前会话挂载了可调用外部厂商模型的 MCP 工具或网关模型，则按底层模型真实厂商区分并执行跨厂商评审。

---

## 3. 配置文件与生成技能路径

- **角色配置文件查找顺序**：
  1. 项目级覆盖文件：工作区根目录 `.pstack/claude-code.md`
  2. 用户级默认文件（`/pstack setup` 默认写入位置）：`~/.config/pstack/claude-code.md`
  3. 兼容路径：若上述两处均不存在且存在 `~/.claude/rules/pstack-models.md`，可读取该文件作为回退配置。默认推荐写入 `~/.config/pstack/claude-code.md`，避免 `~/.claude/rules/*.md` 在所有无关日常对话中无条件常驻注入系统上下文；严禁将角色模型配置行写入 `CLAUDE.md` 或 `AGENTS.md`。
- **配置文件示例**：
  ```markdown
  # pstack model configuration. One line per role. Delete a line to fall back to the skill default.
  # `inherit-parent` or `auto`: omit Agent `model` so the subagent runs on the parent session model.
  # env: claude-code
  # defaults: 4
  # budget: large (xhigh)
  feature, refactoring: opus@xhigh
  bug-fix: opus@xhigh
  perf-issue: opus@xhigh
  hillclimb: opus@xhigh
  judgment and prose: opus@xhigh
  arena runners: fable@high, opus@high, inherit-parent
  arena cross-judge pool: inherit-parent
  swarm workers: opus@high
  interrogate reviewers: fable@high, opus@high, inherit-parent
  ```
- **生成技能与规则路径**：
  - 项目级生成技能（如 `/pstack create-verification-skill` 生成的 `verify-<app>`）：`.claude/skills/<skill-name>/`（若仓库统一使用 `.agents/skills/` 则沿用该目录）
  - 用户级个人技能：`~/.claude/skills/<skill-name>/`
  - 项目常驻规则文件：`CLAUDE.md`（仓库未设 `CLAUDE.md` 时为 `AGENTS.md`）及 `.claude/rules/*.md`

---

## 4. 子智能体派发与并行扇出

所有子智能体均通过 Claude Code 原生 `Agent` 工具派发。严禁向 `Agent` 工具传入 schema 未声明的字段。

### `Agent` 工具参数映射表

| 功能项 | Claude Code `Agent` 调用规范 |
| --- | --- |
| 可写通用子智能体 | `"subagent_type": "general-purpose"`。该类型完整保留文件读写、`Bash` 以及父会话已连接的全部 MCP 服务，适用于 Playbook 代码委托、`arena`、`swarm`、`interrogate`、`/pstack recall` 外部源调查与 `/pstack no-comments`。 |
| 只读探索与评审子智能体 | `"subagent_type": "Explore"`（适用于 `/pstack how`、交叉评审员、`maintain-verification-skill` 源码扫描、决策日志审计）。因 `Explore` 仍具备 `Bash` 执行能力，须在 `prompt` 中明确写入禁止修改任何文件的约束，并在子智能体返回后通过 `git status` 复核工作树干净。 |
| 模型与推理等级 | 按角色配置传入 `"model"`（如 `"opus"`、`"sonnet"`、`"haiku"`、`"fable"`）与 `"effort"`（如 `"xhigh"`、`"high"`、`"medium"`、`"low"`）；配置为 `inherit-parent` 或 `auto` 时省略 `"model"`。 |
| 并行后台扇出 | 在同一条助手响应中并发发出全部 N 个 `Agent` 工具调用。Claude Code 子智能体默认并发后台执行并在完成后自动汇入结果，无需额外传后台标志参数。 |
| 工作树隔离 | 传入 `"isolation": "worktree"`（详见第 5 节）。 |
| 启动提示词（`prompt`） | 传入完整自包含任务说明，待审文件以路径列表形式写入 `prompt`。首行固定为：`Read <pstack-dir>/references/worker.md and <pstack-dir>/env/claude-code.md before anything else.`；Playbook 代码或辅助委托追加：`Read <pstack-dir>/references/delegate.md and <pstack-dir>/SKILL.md in full.`；`/pstack no-comments` 指定读取 `<pstack-dir>/references/comment-sicko.md`。 |

---

## 5. 工作区与分支隔离

- **原生 `isolation: "worktree"`**：当并发子智能体需要修改文件、编写复现实验或独立验证分支时，在 `Agent` 调用中设置 `"isolation": "worktree"`。
- **非默认基线分支处理**：若子智能体须基于特定分支或提交开展工作，在 `prompt` 首部明确要求其在隔离工作树内首先执行 `git checkout <目标分支或SHA>`；若需将主工作树尚未提交的本地改动带入对抗审查（如 `/pstack interrogate`），由父会话先创建工作树并将补丁应用进去，再在 `prompt` 中指定该工作树绝对路径。

---

## 6. 生命周期、追问续接与清理

- **结果自动回传**：`Agent` 调用完成后直接向父会话返回子智能体最终报告与隔离工作树路径/分支信息，父会话无需轮询。
- **无状态续接（新鲜子智能体）**：遵循 `pstack` 默认的新鲜子智能体原则，修复轮次、追问、重试或下一队列项一律发起新的 `Agent` 调用，并在新 `prompt` 中附上原始任务目标、后续修正指令以及前序子智能体产出的分支/工作树路径与结果摘要。
- **工作树回收**：采纳或合并完隔离工作树的提交后，按 `/pstack` `worktree-cleanup` 规范安全移除不再使用的临时工作树。

---

## 7. 任务清单与结构化用户提问

- **任务步骤清单**：若当前会话提供 `TodoWrite`（或 `TaskCreate` / `TaskUpdate`）工具，优先调用该工具同步 Playbook 步骤与各阶段状态；未提供时在每次阶段切换的回复中维护精简 Markdown 清单。
- **用户提问（含 `Step 0` 环境选择与 `/pstack setup` 交互）**：交互式会话优先调用 `AskUserQuestion` 工具提供结构化多选；在 `claude -p` 非交互模式下 `AskUserQuestion` 不存在，交互场景改用纯文本列出选项，无人值守运行则按自主决策规范直接执行可逆选项。

---

## 8. 工作区会话记录审计（`recall`、`automate-me`、`session-pickup`、`eval`、`show-me-your-work`、`worktree-cleanup`）

Claude Code 将每个工作区的会话记录按目录隔离存储在本地 JSONL 文件中：

1. **计算当前工作区目录标识（`<slug>`）**：
   - 将当前工作区绝对路径中的每一个 `/` 与 `.` 替换为 `-`（保留前导 `-`，例如 `/Users/you/my.proj` 映射为 `-Users-you-my-proj`）。
   - 对应记录目录为：`~/.claude/projects/<slug>/`。
2. **定位主会话与子智能体记录**：
   - `~/.claude/projects/<slug>/<session-uuid>.jsonl` 为主会话记录（每行一条 JSON 事件）；按文件真实修改时间（`ls -t`）排序，最新的顶层 `.jsonl` 文件即为当前活跃会话。
   - `~/.claude/projects/<slug>/<session-uuid>/subagents/` 目录存放该主会话派发的全部子智能体 `.jsonl` 记录（可直接用于 `eval` 盲测文件读取核查与 `show-me-your-work` 轨迹审计）。
   - **作用域红线**：仅允许读取当前工作区对应的 `~/.claude/projects/<slug>/` 目录，严禁使用通配符扫描 `~/.claude/projects/*/` 读取其他无关项目的私有会话；调用 `<pstack-dir>/scripts/worktree-audit.sh` 时可传入 `-t ~/.claude/projects/<slug>` 启用最近活跃会话交叉核对。

---

## 9. 后台任务、循环巡检与可视化

- **后台命令与 PR 监控**：通过 `Bash` 工具的后台执行能力运行 `<pstack-dir>/scripts/watch-pr/watch-pr --queued-stack ...` 或本地开发服务，并在验证结束后精确清理本次启动的进程。
- **循环调度与无人值守巡检**：在支持 `/loop` 或定时触发的 Claude Code 会话中，以明确的可检验通过/失败谓词驱动周期巡检（如 `autopilot-full` 的每小时巡检或 `visual-parity` 的零像素差异循环）。
- **图表与图像展示**：架构图、流程拆解与 `/pstack statechart` 产物直接输出为 `mermaid` 代码块，或调用 Pele 渲染为 SVG/PNG 文件并给出产物路径。
