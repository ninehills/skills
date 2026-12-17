# OpenAI Codex 环境适配说明（`env=codex`）

当 `env` 指定为 `codex` 时，每个会话启动后读取本文档一次。本文档定义 `pstack` 在 **OpenAI Codex**（Codex CLI 交互式会话、`codex agents`、Codex Desktop 及 `codex exec`）环境下的子智能体编排、模型与推理等级配置、沙箱与工作树隔离、会话数据库审计及后台监控规范。设 `<pstack-dir>` 为包含根 [`SKILL.md`](../SKILL.md) 的绝对路径，`$CODEX_HOME` 默认为 `~/.codex`。

---

## 1. 调用入口与当前会话识别

- **宿主形态**：Codex CLI（`codex`）、Codex Desktop 应用与 Codex Cloud 会话。
- **技能发现与调用**：技能安装于项目级 `.agents/skills/pstack/` 或用户级 `~/.codex/skills/pstack/`（亦兼容 `~/.agents/skills/pstack/`）；在对话中通过 `$pstack <任务或子命令>`（或 `/pstack <任务或子命令>`）显式激活。激活后直接按相对路径读取 `<pstack-dir>/` 下的 `playbooks/`、`workflows/`、`principles/` 与 `references/` 文件。
- **多智能体能力核验**：
  1. 检查当前会话工具列表中是否暴露原生子智能体工具（`spawn_agent`、`wait`、`send_input`、`close_agent`）。该组工具由 `$CODEX_HOME/config.toml` 或项目 `.codex/config.toml` 中的 `[agents]` 配置块（`enabled = true`、`max_concurrent_threads_per_session = 6`）或 `multi_agent_v2` 特性开关控制。
  2. 若当前会话未暴露 `spawn_agent` 工具（例如未开启多智能体开关或处于受限单线程配置），子任务派发自动切换至 Shell 工具下的非交互式 `codex exec` 子进程模式（详见第 4 节）。

---

## 2. 模型、角色模板与推理等级管理

### 可用目录动态探测（供 `/pstack setup` 与运行时回退使用）

1. **读取本地模型缓存**：解析 `$CODEX_HOME/models_cache.json`，提取 `models[].slug`（精确区分大小写的模型标识符，如 `gpt-6.3-astra`、`gpt-6.2-astra`、`gpt-6.2-sol`、`gpt-6.1-terra`、`gpt-6.1-sol`、`gpt-6-luna` 等）及其 `supported_reasoning_levels`（可选等级通常包含 `minimal`、`low`、`medium`、`high`、`xhigh`、`max`、`ultra`）。
2. **读取配置文件与自定义 Provider**：检查 `$CODEX_HOME/config.toml` 与项目 `.codex/config.toml` 中的默认 `model`、`model_reasoning_effort`、`[agents].default_subagent_model` 以及自定义 `model_providers` 条目。
3. **读取已定义子智能体角色模板**：扫描项目 `.codex/agents/*.toml` 与用户 `$CODEX_HOME/agents/*.toml`，识别已配置专用模型、推理等级与沙箱模式的自定义角色名（`agent_type`）。

### 角色运行器配置语法

在 Codex 角色配置文件中，运行器支持以下两种书写格式：

```text
<model-slug>@<reasoning-effort>
role:<agent-type>
```

- 示例：`gpt-6.3-astra@xhigh`、`gpt-6.3-astra@high`、`gpt-6.1-terra@high`、`gpt-6-luna@medium`，或 `role:poteto_worker`。
- `inherit-parent` 与 `auto` 表示沿用当前父会话的模型与推理等级。
- **推理等级上限与钳位**：`pstack` 角色推理等级上限为 `xhigh`。即使模型支持 `max` 或 `ultra`，角色配置与自动调级最高仅使用 `xhigh`；若目标模型的 `supported_reasoning_levels` 最高低于目标值，则钳位至该模型支持的最高档位。

### 多模型面板与厂商多样性说明

- 当 Codex 仅连接官方 OpenAI 模型目录时，多路评审面板（`arena runners`、`interrogate reviewers`）可组合不同能力特性的模型变体（如 `gpt-6.3-astra@xhigh`、`gpt-6.1-terra@xhigh`、`gpt-6.2-sol@high`）或同一模型的不同设计方向获取独立实现与挑刺视角。由于上述模型同属 OpenAI 单一厂商，`arena` 的 Phase C 跨厂商交叉评审与 `show-me-your-work` 的异构厂商复核须跳过并在报告中如实注明同厂商限制。
- 若 `config.toml` 通过自定义 `model_providers` 或外部 MCP 服务接入了 Anthropic、Google、xAI 等异构厂商模型，则按底层模型家族判定厂商归属并正常执行跨厂商交叉评审。

---

## 3. 配置文件与生成技能路径

- **角色配置文件查找顺序**：
  1. 项目级覆盖文件：工作区根目录 `.pstack/codex.md`
  2. 用户级默认文件（`/pstack setup` 默认写入位置）：`~/.config/pstack/codex.md`
- **配置文件示例**：
  ```markdown
  # pstack model configuration. One line per role. Delete a line to fall back to the skill default.
  # `inherit-parent` or `auto`: run the role on the parent session's model and reasoning effort.
  # env: codex
  # defaults: 4
  # budget: large (xhigh)
  feature, refactoring: gpt-6.3-astra@xhigh
  bug-fix: gpt-6.3-astra@xhigh
  perf-issue: gpt-6.3-astra@xhigh
  hillclimb: gpt-6.3-astra@xhigh
  judgment and prose: gpt-6.3-astra@xhigh
  arena runners: gpt-6.3-astra@xhigh, gpt-6.1-terra@xhigh, gpt-6.2-sol@high
  arena cross-judge pool: inherit-parent
  swarm workers: gpt-6.3-astra@high
  interrogate reviewers: gpt-6.3-astra@xhigh, gpt-6.1-terra@xhigh, gpt-6.2-sol@high
  ```
- **可选 `.codex/agents/*.toml` 角色模板绑定**：
  部分 Codex 版本在 `multi_agent_v2` 严格工具 schema 下会隐藏 `spawn_agent` 的单次 `model` 与 `reasoning_effort` 参数，仅暴露 `agent_type`、`fork_context` 与 `message`。若当前会话的 `spawn_agent` schema 未包含 `model` / `reasoning_effort` 字段，`/pstack setup` 可同步在 `$CODEX_HOME/agents/`（或项目 `.codex/agents/`）生成轻量角色模板文件（如 `pstack_deep.toml`、`pstack_worker.toml`、`pstack_readonly.toml`），在 TOML 中固化 `model`、`model_reasoning_effort` 与 `sandbox_mode`，随后通过 `agent_type` 精确路由：
  ```toml
  name = "pstack_readonly"
  description = "Read-only codebase explorer and verifier for pstack workflows."
  model = "gpt-6.3-astra"
  model_reasoning_effort = "high"
  sandbox_mode = "read-only"
  developer_instructions = "Inspect files and run read-only checks only. Never modify tracked or untracked source files."
  ```
- **生成技能与规则路径**：
  - 项目级生成技能（如 `verify-<app>`）：`.agents/skills/<skill-name>/`
  - 用户级个人技能：`~/.codex/skills/<skill-name>/`（或 `~/.agents/skills/<skill-name>/`）
  - 持久项目规则：仓库根目录及子目录 `AGENTS.md`

---

## 4. 子智能体派发与并行扇出

优先使用原生 `spawn_agent` 工具；当原生工具未启用或任务要求独立进程级 `-C <worktree>` 沙箱根时，使用 `codex exec` 子进程模式。

### 模式 A：原生 `spawn_agent` 派发

| 功能项 | Codex 原生工具参数规范 |
| --- | --- |
| 启动子线程 | 调用 `spawn_agent`，设置 `"fork_context": false`（保持独立干净上下文），`"message"` 填入完整自包含任务说明。 |
| 角色、模型与推理等级 | 若 `spawn_agent` schema 支持 `"model"` 与 `"reasoning_effort"`，直接按角色配置传入；否则传入匹配的 `"agent_type"`（内置 `"worker"`、`"explorer"`、`"default"` 或 `.codex/agents/<name>.toml` 自定义模板名）。 |
| 只读沙箱 | 使用 `"agent_type": "explorer"` 或 `sandbox_mode = "read-only"` 的自定义模板，并在 `message` 中声明禁止编辑文件，完成后由父会话执行 `git status` 复核。 |
| 可写任务 | 使用 `"agent_type": "worker"`（或对应可写自定义模板），继承工作区写权限与已配置 MCP 服务。 |
| 多路并行扇出 | 在同一回合内连续调用 N 次 `spawn_agent`（注意受 `[agents].max_concurrent_threads_per_session` 并发上限约束，默认 6；超出上限时分批派发并在每批结束后 `close_agent`）。 |
| 启动提示词首行 | `Read <pstack-dir>/references/worker.md and <pstack-dir>/env/codex.md before anything else.`；Playbook 代码或辅助委托追加 `Read <pstack-dir>/references/delegate.md and <pstack-dir>/SKILL.md in full.`；`/pstack no-comments` 指定读取 `<pstack-dir>/references/comment-sicko.md`。 |

### 模式 B：`codex exec` 非交互子进程派发（回退或强隔离场景）

当需要为每个并行候选强制绑定独立的工作根目录（`-C`）、精确模型（`-m`）与操作系统级沙箱（`-s`）时，在 Shell 工具中并行启动后台 `codex exec`：

```bash
codex exec \
  -C "<worktree路径>" \
  -s workspace-write \
  -m "gpt-6.3-astra" \
  -c 'model_reasoning_effort="xhigh"' \
  --ephemeral \
  -o "<结果输出文件路径>" \
  - <<'EOF'
Read <pstack-dir>/references/worker.md and <pstack-dir>/env/codex.md before anything else.
<目标、范围、验收标准与输出格式>
EOF
```

- 只读子任务将 `-s workspace-write` 替换为 `-s read-only`。
- 无需跨轮次恢复的一次性审计、对抗审查或候选生成加上 `--ephemeral` 以避免写入多余会话历史；若后续可能通过 `codex exec resume <session-id>` 追问，则去掉 `--ephemeral` 并附加 `--json` 从事件流提取会话 ID。

---

## 5. 工作区与分支隔离

- **本地 Git Worktree 隔离**：并发写入或多候选生成（`arena`、`interrogate`、`hillclimb`、`autopilot-full`）前，由父会话预先创建独立工作树：
  ```bash
  git worktree add "<wt-path>" -b "<branch>" "<base>"
  ```
  - 注意 Codex 的 `workspace-write` 沙箱（macOS Seatbelt / Linux Landlock / Windows AppContainer）默认仅允许向当前工作区根目录及其子目录写入。若使用原生 `spawn_agent`（共享父会话沙箱边界），应将工作树建在当前工作区内部的 `.worktrees/<slug>/`（确保已加入 `.git/info/exclude`），或在启动父会话时通过 `codex --add-dir <外部工作树根目录>` 放行写权限；若使用 `codex exec -C <wt-path>`，子进程直接以 `<wt-path>` 作为可写根目录，可置于仓库外部临时目录。
- **云端沙箱隔离**：已绑定 Codex Cloud 环境的项目可通过 `codex exec --cloud --env <ENV_ID>` 在独立云端环境中运行任务。

---

## 6. 生命周期、等待、通信与清理

1. **同步等待与事件汇聚**：
   - 原生子线程：派发完一批 `spawn_agent` 后，调用 `wait` 工具等待目标子线程完成并返回输出。
   - `codex exec` 后台进程：在同一后台编排命令中使用 Shell `wait` 等待各子进程退出，随后读取各子进程的 `-o <结果输出文件路径>`。
2. **追加指令与状态恢复**：
   - 默认遵循新鲜子智能体原则，修复轮次与重试优先新建子智能体。
   - 确需复用已有上下文时，原生子线程调用 `send_input` 发送补充说明并再次 `wait`；`codex exec` 持久会话调用 `codex exec resume <session-id> "<补充指令>"`。
3. **释放并发槽位（`close_agent`）**：
   - 原生子智能体结果验收完毕后，**立即调用 `close_agent` 关闭该子线程**，避免占满 `max_concurrent_threads_per_session` 配额导致后续 `arena` / `swarm` 派发阻塞。

---

## 7. 任务清单与结构化用户提问

- **任务步骤清单**：调用 Codex 原生 `update_plan` 工具维护 Playbook 或多阶段工作流的步骤进度；若当前运行模式未暴露 `update_plan`，在阶段切换回复中输出精简 Markdown 核对表。
- **用户提问（含 `Step 0` 环境选择与 `/pstack setup` 交互）**：当会话暴露 `request_user_input` 工具时优先调用；若当前模式未启用 `request_user_input`（如常规执行模式或 `codex exec`），在交互对话中直接列出简洁编号选项等待用户输入，无人值守运行则按自主执行规则直接决策。

---

## 8. 工作区会话记录审计（`recall`、`automate-me`、`session-pickup`、`eval`、`show-me-your-work`、`worktree-cleanup`）

Codex 将会话元数据、父子派发边与回合明细统一存储在 `$CODEX_HOME`（默认 `~/.codex`）下的 SQLite 数据库与压缩归档中：

1. **定位当前工作区会话与子线程（只读查询 `state_5.sqlite`）**：
   - 使用只读 URI（`file:$HOME/.codex/state_5.sqlite?mode=ro`）查询 `threads` 表（核心字段：`id`、`cwd`、`project_id`、`title`、`model`、`reasoning_effort`、`git_branch`、`rollout_path`、`updated_at_ms`、`archived`）。
   - **严格作用域过滤**：`WHERE cwd = '<当前工作区路径>' OR cwd LIKE '<当前工作区路径>/%'`（或匹配同一 `project_id`），按 `updated_at_ms DESC` 排序；严禁读取其他无关项目的线程。
   - **追溯子智能体**：查询 `thread_spawn_edges` 表（`parent_thread_id`、`child_thread_id`、`status`），即可精确获取某次主会话派发的所有子智能体线程 ID（用于 `eval` 盲测污染审计与 `show-me-your-work` 轨迹核对）。
2. **读取回合消息与工具调用轨迹**：
   - 以只读方式查询 `$CODEX_HOME/thread_history_1.sqlite` 的 `thread_turns` 与 `thread_items` 表（按 `thread_id` 与 `rollout_ordinal` 升序读取 `item_type`、`item_json`），或使用 `zstd -dc <rollout_path>` 解压读取 `$CODEX_HOME/sessions/YYYY/MM/DD/*.zst`（旧版为 `.jsonl`）中的完整事件流。
   - 审计报告中统一使用 `threads.id` 引用会话证据。

---

## 9. 后台任务、循环巡检与可视化

- **后台命令与 PR 队列监控**：通过持久命令会话或后台进程启动 `<pstack-dir>/scripts/watch-pr/watch-pr --queued-stack ...` 或本地验证服务，在退出时清理自身启动的后台进程。
- **循环调度与无人值守运行**：在 Codex Desktop 中可结合内置定时 Automations 执行周期巡检；在 CLI 会话中通过后台 watcher 子进程等待 CI / PR 状态变更并在同一会话内推进迭代，直至满足可检验完成条件。
- **图表与图像产物**：架构图、依赖图与 TLA+/Lean 4 状态图输出为标准 `mermaid` 代码块，或按 `references/statechart-render.md` 渲染为 SVG/PNG 文件并给出本地路径；UI 视觉对比与验证截图保存至持久产物路径并在回复中引用。
