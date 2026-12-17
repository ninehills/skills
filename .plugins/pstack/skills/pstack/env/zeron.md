# Zeron 环境适配说明（`env=zeron`）

当 `env` 指定为 `zeron` 时，每个会话启动后读取本文档一次。本文档定义 `pstack` 在 **Zeron** 环境下的智能体编排、Harness 与模型管理、工作区隔离、会话记录审计、后台命令与内联可视化规范。设 `<pstack-dir>` 为包含根 [`SKILL.md`](../SKILL.md) 的绝对路径。

---

## 1. 调用入口与当前会话识别

Zeron 会话中的所有平台能力均通过 Shell 中的无状态 `zeron` CLI 调用，CLI 自动继承当前会话身份完成鉴权。禁止调用旧版 `mcp__zeron__*` 工具，统一在终端执行 `zeron tool ...` 或 `zeron mcp ...`。

- **工具发现与参数模式查询**：
  - `zeron tool list [--search <关键词>]`
  - `zeron tool schema <工具名>`
- **平台工具调用规范**：
  - 无复杂文本的轻量查询：`zeron tool call whoami '{}'`
  - 包含多行提示词、数组或脚本的调用（`create_chat`、`create_chats`、`send_message`、`send_messages`、`show_visual`）：统一通过标准输入（Heredoc）传入 JSON，避免 Shell 转义破坏内容：
    ```bash
    zeron tool call create_chat --stdin <<'EOF'
    { "harness": "codex", "model": "gpt-6.3-astra", "reasoning": "xhigh", "prompt": "..." }
    EOF
    ```
- **外部 MCP 服务调用**：
  - `zeron mcp servers`
  - `zeron mcp tools [server] [--search <关键词>]`
  - `zeron mcp schema <server> <tool>`
  - `zeron mcp call <server> <tool> --stdin`

### 会话身份与单层派发约束（`whoami`）

会话开始时执行一次身份查询：

```bash
zeron tool call whoami '{}'
```

从返回结果中提取并记录以下状态字段：

| 字段 | 用途与约束 |
| --- | --- |
| `chat.id` | 当前会话唯一标识，用于查询本会话创建的子会话（`list_chats` 的 `parent` 参数）。 |
| `chat.harness` / `chat.model` / `chat.reasoning` | 当前会话所属 Harness、模型与推理等级，用于解析 `inherit-parent` / `auto` 及判定跨厂商评审模型。 |
| `chat.cwd` / `chat.deviceId` / `chat.project` | 当前工作目录、宿主设备 ID 与所属 Zeron 项目（`project.id`、`project.path`）。 |
| `chat.parentChatId` | **单层派发硬约束**：Zeron 的子会话派发仅支持单层（深度为 1）。当 `chat.parentChatId` 非空时，当前会话本身即为子智能体，禁止调用 `create_chat` 或 `create_chats`，所有分配的代码修改与验证任务均在当前子会话自身的工作目录内直接完成。 |

---

## 2. Harness、模型与推理等级管理

Zeron 将**执行器（Harness）**（如 `claude-code`、`codex`、`antigravity`、`grok`、`pi`、`opencode`）与**模型（Model）**及**推理等级（Reasoning）**解耦，支持在同一任务中跨不同 Harness 与不同设备派发子会话。

### 可用目录动态探测（供 `/pstack setup` 与运行时回退使用）

1. **查询在线设备（多设备场景可选）**：
   ```bash
   zeron tool call list_devices '{}'
   ```
   后续调用省略 `device` 参数即默认指向当前本机引擎设备；仅在跨机派发时指定 `"online": true` 的目标设备 ID 或名称。
2. **查询并过滤已连接 Harness**：
   ```bash
   zeron tool call list_harnesses '{}'
   ```
   仅允许向 `"connected": true`（已安装、已启用且处于登录有效态）的 Harness 派发子会话。同时记录各已连接 Harness 的 `accessModes`（支持的权限模式列表）、`reasoningLevels`、`supportsPlan` 与 `steersMidTurn`。
3. **按已连接 Harness 查询可用模型与推理等级**：
   ```bash
   zeron tool call list_models '{"harness":"<harness-id>"}'
   ```
   返回列表中的 `id` 为传入 `create_chat` 的精确 `model` 字符串，`reasoningLevels` 为该模型实际支持的可选推理等级数组。

### 角色运行器配置语法

在 Zeron 角色配置文件中，单个具体运行器的书写格式如下：

```text
<harness>:<model>@<reasoning>
```

- 当目标模型的 `reasoningLevels` 为空数组 `[]` 或使用默认推理等级时，省略 `@<reasoning>`，写为 `<harness>:<model>`。
- 若固定派发至某台在线远端设备，可在末尾附加 `[device=<设备ID或名称>]`。
- **解析规则**：按**第一个**冒号 `:` 切分出 `harness`；再检查剩余字符串的**最后一个** `@`，若 `@` 后缀属于合法推理等级标识（`minimal`、`low`、`medium`、`high`、`xhigh`、`max`），则切分为 `model` 与 `reasoning`，否则整段剩余字符串均为 `model`。该规则可完整兼容模型 ID 内部包含的斜杠 `/`、冒号 `:`、空格与 `[1m]` 标记（例如 `claude-code:openrouter/vendor/model:tag[1m]@high`、`codex:gpt-6.3-astra@xhigh`）。
- **继承父会话别名**：配置值为 `inherit-parent` 或 `auto` 时，在 `create_chat` 中省略 `harness` 与 `model`（或填入 `whoami` 返回的 `chat.harness` 与 `chat.model`），使子会话沿用父会话运行器。
- **推理等级上限与钳位**：`pstack` 角色推理等级上限为 `xhigh`。若目标模型的 `reasoningLevels` 最高仅支持 `"high"`（不含 `"xhigh"`），则自动钳位至 `"high"`；若 `reasoningLevels` 为 `[]`，调用 `create_chat` 时省略 `reasoning` 字段。

### 跨厂商模型多样性判定

执行 `/pstack arena`、`/pstack interrogate` 与 `/pstack show-me-your-work` 的跨厂商交叉评审时，按**底层模型家族**判定厂商归属（同一网关或同一 Harness 代理的不同底层模型按底层厂商区分）：

- **Anthropic**：`claude-*`（含 `fable`、`opus`、`sonnet`、`haiku` 系列）
- **OpenAI**：`gpt-*`、`o1*`、`o3*`、`o4*`、`codex/*`
- **Google**：`gemini-*`
- **xAI**：`grok-*`
- **其他独立厂商**：`deepseek-*`、`glm-*`、`kimi-*`、`minimax-*`、`qwen-*`、`ernie-*` 等

由于 `create_chats` 支持在单次批量请求中混合指定不同 `harness`，评审面板角色（`arena runners`、`interrogate reviewers`）可直接组合多个已连接 Harness（例如同时派发 `claude-code`、`codex`、`antigravity` 与 `grok` 子会话）。

---

## 3. 配置文件与生成技能路径

- **角色配置文件查找顺序**：
  1. 项目级覆盖文件：工作区根目录 `.pstack/zeron.md`
  2. 用户级默认文件（`/pstack setup` 默认写入位置）：`~/.config/pstack/zeron.md`
- **配置文件示例（角色键名保持固定以供各工作流精确解析）**：
  ```markdown
  # pstack model configuration. One line per role. Delete a line to fall back to the skill default.
  # `inherit-parent` or `auto`: run the role on the parent session's harness and model.
  # env: zeron
  # defaults: 4
  # budget: large (xhigh)
  feature, refactoring: codex:gpt-6.3-astra@xhigh
  bug-fix: codex:gpt-6.3-astra@xhigh
  perf-issue: codex:gpt-6.3-astra@xhigh
  hillclimb: codex:gpt-6.3-astra@xhigh
  judgment and prose: antigravity:gemini-4-neon@xhigh
  arena runners: codex:gpt-6.3-astra@xhigh, antigravity:gemini-4-neon@xhigh, grok:grok-4.7@high
  arena cross-judge pool: antigravity:gemini-4-neon@xhigh, codex:gpt-6.3-astra@high, grok:grok-4.7@high
  swarm workers: codex:gpt-6.3-astra@high
  interrogate reviewers: codex:gpt-6.3-astra@xhigh, antigravity:gemini-4-neon@xhigh, grok:grok-4.7@high
  ```
  注：`/pstack setup` 仅从当前设备实测 `"connected": true` 的 Harness 与 `list_models` 返回列表中选取并校验模型；当 `claude-code` 已连接时，同样可配置 `claude-code:claude-opus-5-5@xhigh`、`claude-code:claude-fable-5-2@high` 等条目。
- **项目级与用户级生成技能目录**：
  - 项目级生成技能（如 `/pstack create-verification-skill` 生成的 `verify-<app>`）：默认写入 `.agents/skills/<skill-name>/`（若目标仓库已维护专用 `skills/` 目录则沿用该目录）。
  - 用户级个人技能：默认写入 `~/.agents/skills/<skill-name>/`。

---

## 4. 子智能体派发与并行扇出

- **单个子智能体派发**（Playbook 代码委托、`/pstack how`、`/pstack why`、`/pstack no-comments`、`arena` 交叉评审员）：调用 `zeron tool call create_chat --stdin`。
- **多路并行扇出**（`/pstack arena` 候选生成、`/pstack swarm` 分片或竞速、`/pstack interrogate` 对抗审查、`eval` 盲测、`/pstack recall` 历史分片、`maintain-verification-skill` 源码扫描）：调用 `zeron tool call create_chats --stdin`，传入 `{"requests": [ ... ]}`（单次最多 32 个请求，超出 32 个时分批提交）。

### `create_chat` / `create_chats` 参数映射表

| 功能项 | Zeron 参数与调用规范 |
| --- | --- |
| 子会话类型 | `"kind": "subagent"`（默认项；除用户显式要求新建独立会话或旁路会话外，禁止设为 `"chat"` 或 `"side"`）。 |
| 运行器与推理等级 | `"harness": "<harness>"`、`"model": "<model>"`、`"reasoning": "<reasoning>"`（`inherit-parent` / `auto` 省略 `harness` 与 `model`；模型不支持推理等级时省略 `reasoning`）。 |
| 异步执行模式 | `"mode": "async"`（默认项），立即返回 `taskId` 与子会话信息；仅在必须同步等待极短前置结果时设为 `"wait"`。 |
| 唤醒屏障策略 | 多路并行汇聚场景（`arena`、`interrogate`、`swarm` 全量覆盖 / `rank all` / `best-of`、`recall`）统一设为 `"wake": "all"`，待本轮派发的全部子任务完成后一次性唤醒父会话；单任务派发或 `swarm` 的 `first pass` 竞速场景设为 `"wake": "each"`。 |
| 只读沙箱 | 只读任务（`/pstack how`、交叉评审员、源码漂移扫描、决策日志审计员）设为 `"sandbox": "read-only"`，并在 `prompt` 中写明禁止修改文件。 |
| 可写沙箱 | 代码编写与复现实验任务设为 `"sandbox": "workspace-write"`（默认项，实际权限上限受父会话自身沙箱约束）。 |
| 权限审批模式 | 默认省略 `"access"`，自动继承父会话权限并适配目标 Harness 支持的上限；若显式传入 `"access"`，须先确认该值存在于 `list_harnesses` 对应 Harness 的 `accessModes` 列表中。 |
| 本地工作树隔离 | 并发写入或多候选对比时，先在父会话执行 `git worktree add <worktree路径> -b <分支名> <基线>` 创建目录，再向子会话传入 `"cwd": "<worktree路径>"` 与 `"branch": "<分支名>"`。 |
| 云端或远端设备隔离 | 当前处于 Cloud 会话或项目已关联 GitHub 仓库且需独立云机环境时，可传 `"cloud": true`；需派发至其他在线主机时传 `"device": "<设备ID或名称>"`；其余场景保持 `"cloud": false` 并通过本地 Git Worktree（`cwd`）隔离。 |
| 启动提示词（`prompt`） | 放入完整自包含任务说明。首行固定为：`Read <pstack-dir>/references/worker.md and <pstack-dir>/env/zeron.md before anything else.`。若为 Playbook 代码或辅助委托，追加：`Read <pstack-dir>/references/delegate.md and <pstack-dir>/SKILL.md in full.`；若为 `/pstack no-comments`，指定读取 `<pstack-dir>/references/comment-sicko.md`。 |
| 侧边栏标题 | 传入简明 `"title"`（如 `"[arena:1] storage boundary"`、`"[verify] PR #128"`），便于区分并发子会话。 |

---

## 5. 子会话生命周期、被动唤醒与清理

1. **被动唤醒机制（禁止轮询）**：通过 `create_chat` 或 `create_chats` 提交异步子任务后，完成当前回合剩余的独立准备工作即可**直接结束当前回合**。父会话状态自动转为 `waiting`，Zeron 会在子任务结束时按 `wake` 策略自动唤醒父会话并注入结果。禁止对自身子会话循环调用 `task_status`、`get_chat` 或 `wait_for_turn`。
2. **追加指令与状态延续（`send_message` / `send_messages`）**：
   - 默认遵循新鲜子会话原则，对修复轮次、重试或下一队列项新建 `create_chat` 子会话。
   - 当子会话持有高迁移成本状态（未提交更改、运行中进程，或对 `steersMidTurn: true` 的 Harness 进行回合中引导）时，调用：
     ```bash
     zeron tool call send_message --stdin <<'EOF'
     { "chat": "<子会话ID>", "text": "...", "mode": "async" }
     EOF
     ```
   - 除用户明确指定操作外部会话外，禁止设置 `"peer": true` 操作非自身创建的会话。
3. **状态检查与阻塞问题响应**：
   - `zeron tool call task_status '{}'` 查看已委派子任务状态（`queued`、`running`、`awaitingInput`、`completed`、`failed`、`cancelled`）。
   - 子会话处于 `awaitingInput` 时，通过 `zeron tool call get_chat '{"chat":"<子会话ID>"}'` 读取待决问题，对可逆执行决策通过 `zeron tool call respond_to_input --stdin` 直接答复。
4. **任务取消与中断**：
   - 在 `pause-safely`、`autopilot-full` 暂停指令，或 `swarm` 的 `first pass` 竞速已有胜出者时，调用 `zeron tool call cancel_task '{"task":"<taskId>"}'` 终止剩余子任务并取消其后续唤醒；仅需停止当前运行回合且保留子会话归属时调用 `interrupt_chat`。
5. **临时子会话归档**：
   - 汇总完一次性子会话（如 `arena` 淘汰候选、`swarm` 分片工人、`eval` 实验组）的产物后，可调用以下命令将其归档以保持侧边栏整洁：
     ```bash
     zeron tool call archive_chat '{"chat":"<子会话ID>","archived":true}'
     ```

---

## 6. 任务清单与结构化用户提问

- **任务步骤清单**：优先调用当前宿主 Harness 提供的原生步骤清单工具（如 `update_steps`、`TodoWrite`）同步 Playbook 或工作流阶段状态；当前 Harness 未提供该类工具时，在阶段切换回复中维护精简 Markdown 清单。
- **用户提问（含 `Step 0` 环境选择与 `/pstack setup` 交互）**：优先调用当前宿主 Harness 的结构化多选提问工具（如 `ask_question`、`AskUserQuestion`）；未提供时在对话中给出简洁编号选项并等待用户回复。

---

## 7. 工作区会话记录审计（`recall`、`automate-me`、`session-pickup`、`eval`、`show-me-your-work`、`worktree-cleanup`）

Zeron 通过 `list_chats` 与 `read_chat` 统一管理所有 Harness 的会话记录：

1. **查询当前项目历史会话**（用于 `/pstack recall`、`/pstack automate-me`、`session-pickup`、`worktree-cleanup`）：
   - 先从 `whoami` 获取 `chat.project.id`（或 `chat.cwd`）与当前 `chat.id`。
   - 严格限定 `project` 参数列出当前项目的会话（按最近活跃时间倒序）：
     ```bash
     zeron tool call list_chats '{"project":"<project-id>","limit":50}'
     ```
   - 除用户显式要求跨项目检索外，禁止省略 `project` 参数扫描其他项目会话；过滤掉当前 `chat.id` 自身及无关测试噪声。
2. **审计当前会话派发的子会话**（用于 `eval` 盲测污染核查、`/pstack show-me-your-work` 轨迹核对、`autopilot-full` 巡检）：
   ```bash
   zeron tool call list_chats '{"parent":"<当前chat.id>","limit":100}'
   ```
3. **读取会话记录正文与工具调用轨迹**：
   ```bash
   zeron tool call read_chat '{"chat":"<目标会话ID>","limit":80,"include_tools":true}'
   ```
   返回内容按消息窗口展示，并将每次工具调用浓缩为单行摘要（可直接核查实际打开的文件、执行的命令及是否存在跨目录读取）；长会话通过 `"offset": 80, 160, ...` 向前翻页。报告中统一使用 Zeron 会话 ID 引用证据。

---

## 8. 命令执行、后台监控、循环巡检与内联可视化

- **本地、后台与跨设备命令（`run_command`）**：
  - 常规本地命令直接使用当前 Harness 原生 Shell 工具；需要在其他在线设备执行（`"device": "<设备ID或名称>"`）或启动绑定当前会话生命周期的常驻后台进程（`"background": true`）时，调用 `zeron tool call run_command`。
  - 使用 `"background": true` 启动 `<pstack-dir>/scripts/watch-pr/watch-pr` 或本地开发服务器后，通过 `command_output` 增量读取输出、`list_commands` 查看运行列表、`stop_command` 停止进程。
- **循环调度与无人值守巡检（`autonomous-run`、`autopilot-full`、`shipping`、`visual-parity`）**：
  - 优先使用当前宿主 Harness 原生的定时/周期调度工具；无原生调度器时，启动后台监控命令（`run_command` 设 `"background": true`）或派发异步监控子会话（`create_chat`）等待目标事件完成后唤醒主会话。
- **内联图表与图像展示（`/pstack ketchup`、`/pstack teach`、`/pstack statechart`、`prototype`、`visual-parity`、`benchmark-checklist`）**：
  - 会话内首次调用 `show_visual` 前，先执行 `zeron tool schema show_visual` 读取完整的 Luau UI、图表、画布、3D 场景与主题色令牌规范。
  - 在输出最终文字回复前，通过 `zeron tool call show_visual --stdin` 内联渲染交互式图表、对比表格、架构/状态图或指标面板；通过 `zeron tool call show_image '{"path":"<图像路径>"}'` 内联展示截图、像素对比图或渲染后的 PNG/WebP/JPEG 文件。
  - 最终文字回复中直接补充结论与待决策项，避免重复描述内联图表或图像已呈现的信息。
