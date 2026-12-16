# Google Antigravity 环境适配说明（`env=antigravity`）

当 `env` 指定为 `antigravity` 时，每个会话启动后读取本文档一次。本文档定义 `pstack` 在 **Google Antigravity**（Antigravity CLI `agy`、Antigravity 2.0 桌面端与 Antigravity IDE）环境下的原生子智能体（`invoke_subagent`）、动态 Python 工作流（`run_workflow`）、可选跨厂商外部子智能体 MCP（`agy-powertools_external`）、工作区分支隔离、定时唤醒（`schedule`）及会话记录审计规范。设 `<pstack-dir>` 为包含根 [`SKILL.md`](../SKILL.md) 的绝对路径。

---

## 1. 调用入口与当前会话识别

- **宿主形态**：Antigravity CLI（`agy`）、Antigravity 2.0 桌面端与 Antigravity IDE。
- **技能发现与调用**：
  - 工作区级：`.agents/skills/pstack/`（自当前目录向仓库根目录逐级发现）或 `.agents/skills.json` 显式声明。
  - 全局级：`~/.gemini/config/skills/pstack/`（`agy` CLI 同时读取 `~/.gemini/antigravity-cli/skills/` 与 `~/.gemini/skills/`）。
  - 调用语法：在对话中输入 `/pstack <任务或子命令>`（Antigravity 自身包含内置 `/swarm` 命令，执行 `pstack` 的并行分片工作流时统一输入 `/pstack swarm ...` 以避免命名冲突）。
- **当前会话标识与数据目录**：
  - 系统上下文直接注入 `App Data Directory`（`<appDataDir>`：桌面端/IDE 为 `~/.gemini/antigravity`，CLI 为 `~/.gemini/antigravity-cli`，ACP 模式为 `~/.gemini/antigravity-acp`）、`Conversation ID`（`<conversation-id>`）与 `Artifact Directory Path`（`<appDataDir>/brain/<conversation-id>`）。
  - Shell 环境变量注入 `ANTIGRAVITY_CONVERSATION_ID`、`ANTIGRAVITY_PROJECT_ID`、`ANTIGRAVITY_LS_ADDRESS` 与 `ANTIGRAVITY_CSRF_TOKEN`。

---

## 2. 模型档位与跨厂商扩展管理

### 原生模型档位约束（`invoke_subagent` 与 `run_workflow`）

Antigravity 原生 `invoke_subagent` 工具的 `Model` 字段与 `run_workflow` 中 `agent(..., model=...)` **仅接受 4 个固定枚举档位**：

- `"inherit"`（默认项，完整继承当前父会话所选模型）
- `"pro"`（高能力推理与复杂编码档位）
- `"flash"`（均衡高速档位）
- `"flash_lite"`（轻量高吞吐分片档位）

**参数红线**：严禁将 `agy models` 输出的账户具体模型标识符（如 `gemini-4-neon-xhigh`、`claude-opus-5-5-high`）传入 `invoke_subagent` 的 `Model` 参数。具体模型 slug 仅用于 CLI 启动独立会话（`agy --model <slug> --effort <none|low|medium|high|xhigh|max> -i "<prompt>"`）或在用户本人已显式开启内置 `/swarm` 会话时使用。未由用户显式发起 `/swarm` 时，严禁主动调用原生 `swarm` 工具。

### 可选跨厂商扩展（`agy-powertools_external` MCP）

若当前会话已挂载 `agy-powertools_external` MCP 服务，可先调用 `external_list_workers` 检查 `enabled: true` 及可用目标目录：

- 原生本地 Codex CLI 目标：`external:codex::<exact_slug>@<effort>`（或 `external:codex::default`）
- 原生本地 Claude Code CLI 目标：`external:claude::<model>@<effort>`（如 `external:claude::opus@xhigh`）
- Direct-API 协议目标：`external:<providerId>::<model>@<effort>`

当 `agy-powertools_external` 可用时，`/pstack arena`、`/pstack interrogate` 与 `/pstack show-me-your-work` 可混合使用原生 `invoke_subagent`（当前会话 Gemini/Claude 模型）与 `external_worker_run`（本地 Codex OpenAI 模型、本地 Claude 模型或外部 Provider），实现真实跨厂商多模型面板与异构交叉评审；若未安装或未启用 `agy-powertools_external`，则全部子任务使用原生档位（`inherit` / `pro` / `flash` / `flash_lite`），并在 `arena` Phase C 与 `show-me-your-work` 中说明原生档位不锁定异构厂商、跳过厂商依赖的交叉评审。

---

## 3. 配置文件与生成技能路径

- **角色配置文件查找顺序**：
  1. 项目级覆盖文件：工作区根目录 `.pstack/antigravity.md`
  2. 用户级默认文件（`/pstack setup` 默认写入位置）：`~/.config/pstack/antigravity.md`（亦兼容读取 `~/.agents/pstack-models.md`）
- **配置文件示例（纯原生档位模式）**：
  ```markdown
  # pstack model configuration. One line per role. Delete a line to fall back to the skill default.
  # Native Antigravity tiers: `inherit` (or `inherit-parent` / `auto`), `pro`, `flash`, `flash_lite`.
  # Optional external MCP targets (when agy-powertools_external is enabled): `external:codex::<slug>@<effort>`, `external:claude::<model>@<effort>`.
  # env: antigravity
  # defaults: 4
  # budget: large (xhigh)
  feature, refactoring: inherit
  bug-fix: inherit
  perf-issue: inherit
  hillclimb: inherit
  judgment and prose: inherit
  arena runners: inherit, pro, pro
  arena cross-judge pool: inherit-parent
  swarm workers: flash
  interrogate reviewers: inherit, pro, pro
  ```
  注：当 `/pstack setup` 探测到 `agy-powertools_external` 已启用时，可将 `arena runners`、`interrogate reviewers` 与 `arena cross-judge pool` 映射为 `inherit, external:codex::<slug>@xhigh, external:claude::opus@high` 等跨厂商组合。
- **生成技能与规则路径**：
  - 项目级生成技能（如 `verify-<app>`）：`.agents/skills/<skill-name>/`
  - 全局级个人技能：`~/.gemini/config/skills/<skill-name>/`
  - 常驻规则文件：工作区 `AGENTS.md` / `GEMINI.md` 或 `.agents/rules/*.md`；全局 `~/.gemini/config/AGENTS.md` 或 `~/.gemini/config/rules/*.md`

---

## 4. 子智能体派发、动态工作流与批量扇出

### 方式 A：原生 `invoke_subagent` / `define_subagent`（单任务委托与中小型并发面板）

| 功能项 | Antigravity 原生工具规范 |
| --- | --- |
| 可写全功能子智能体 | `invoke_subagent` 设 `TypeName: "self"`（完整继承父会话文件写入、命令执行、MCP 服务与系统配置），填写具有区分度的 2–5 词 `Role` 标题与 `Prompt`。 |
| 只读本地探索子智能体 | `invoke_subagent` 设 `TypeName: "research"`（运行在无网络访问的只读沙箱中，适合 `/pstack how`、纯本地源码漂移扫描与日志审计）。 |
| 需网络或 MCP 的只读调查员 | 调用 `define_subagent`（`EnableWriteTools: false`、`EnableMCPTools: true`）在当前会话定义临时只读类型后再调用 `invoke_subagent`；或直接使用 `TypeName: "self"` 并在 `Prompt` 中禁止修改文件，返回后执行 `git status` 复核。 |
| 空间示意图生成 | `invoke_subagent` 设 `TypeName: "image-generator"`（适用于 `/pstack teach` 的渐进式空间示意图生成）。 |
| 模型档位参数 | `Model` 设为 `"inherit"`、`"pro"`、`"flash"` 或 `"flash_lite"`（`inherit-parent` / `auto` 对应 `"inherit"`）。 |
| 启动提示词（`Prompt`） | 首行固定为：`Read <pstack-dir>/references/worker.md and <pstack-dir>/env/antigravity.md before anything else.`；Playbook 代码或辅助委托追加：`Read <pstack-dir>/references/delegate.md and <pstack-dir>/SKILL.md in full.`；`/pstack no-comments` 指定读取 `<pstack-dir>/references/comment-sicko.md`。 |

### 方式 B：`run_workflow` 动态 Python 编排（大规模分片、阶段流水线与强 Schema 聚合）

当 `/pstack swarm`、`/pstack recall` 或大批量文件核验需要按列表动态并发映射、多阶段串联（Discover → Fan-out → Aggregate）或强制校验 JSON Schema 返回结构时：

1. 先读取内置 `run-workflow` 技能说明，将 Python 编排脚本写入 `<appDataDir>/brain/<conversation-id>/scratch/<task>.py` 并传入 `run_workflow(ScriptPath="...", Description="...")`。
2. 在脚本中使用 `phase()`、`agent(prompt=..., schema=..., role=..., type_name="self", workspace=..., model=...)`、`parallel(items, fn)`、`pipeline(items, fn)` 与 `trajectory()`，使所有子任务的中间读取与输出留在主会话上下文之外，仅通过 `finish` 返回结构化结果。

### 方式 C：`agy-powertools_external` 跨厂商委托（可选扩展）

当角色配置指向 `external:*` 目标时，通过 `call_mcp_tool` 调用 `agy-powertools_external` 的 `external_worker_run`（并行可写任务开启 `isolateWorktree: true, async: true`），随后调用一次 `external_wait_workers({ members: [...], until: "all", waitMs: 0 })` 挂载合并唤醒屏障并立即结束当前回合。

---

## 5. 工作区与分支隔离

- **`invoke_subagent` 原生 `Workspace` 模式**：
  - `"inherit"`（默认）：与父会话共享同一工作目录（用于只读任务或串行单写手）。
  - `"branch"`：为子智能体创建独立克隆/分支工作区（适用于 `arena`、`interrogate` 及并行修改）。
  - `"share"`：创建共享底层 Git 对象存储的独立工作副本。
- **隔离工作区生命周期红线**：
  1. 调用 `manage_subagents(Action="kill"|"kill_all")` 终止子智能体时，系统会**同步删除其 `"branch"` 或 `"share"` 隔离工作区**；因此在调用 `kill` 前，必须先将所需改动合并回主工作副本或提取补丁与证据产物。
  2. `run_workflow` 中的 `workspace="branch"` 与 `workspace="share"` 在 `await agent(...)` 结束时自动销毁，子 agent 必须在调用 `finish` 前提交推送或将补丁/产物通过返回值交回。
  3. 需要跨多阶段长期保留在磁盘供人工审阅的工作树，由父会话在 `run_command` 中显式执行 `git worktree add <wt-path> -b <branch> <base>` 并配合 `Workspace: "inherit"` 操作该路径。

---

## 6. 生命周期、被动唤醒与智能体通信

1. **原生被动唤醒（禁止轮询）**：`invoke_subagent`、`run_workflow`、后台化的 `run_command`（配合 `NotificationTimeoutSeconds`）、`schedule` 定时器以及 `external_wait_workers`（`wakeArmed: true`）均采用事件驱动唤醒。发起异步任务且无其他独立前置工作时，**直接停止调用工具并结束当前回合**；子智能体回报或后台任务完成时系统会自动恢复执行。严禁循环调用 `manage_subagents(Action="list")`、`manage_task(Action="status")` 或在终端执行 `sleep`。
2. **智能体间消息续接（`send_message`）**：默认优先启动新鲜子智能体；确需复用已有子智能体（保留其独立 `"branch"` 工作区未提交状态或运行中进程）时，调用 `send_message(Recipient="<conversationId>", Message="...")`。`send_message` 仅用于智能体间通信，向用户汇报直接输出可见正文。
3. **子智能体查询与回收**：使用 `manage_subagents(Action="list")` 查看直属活跃子智能体及其 `conversationId`；工作整合完毕后调用 `manage_subagents(Action="kill", ConversationIds=[...])` 清理。

---

## 7. 任务清单与结构化用户提问

- **任务步骤清单（`update_steps`）**：当任务包含 3 至 12 个有序步骤时，调用原生 `update_steps` 工具（祈使句短标题，当前执行项标 `in_progress`，每步完成后标 `done` 并在全部完成时最后调用一次全 `done`）；步骤数不在 3–12 范围时在回复正文中维护 Markdown 清单。
- **结构化提问（`ask_question`）**：在 `Step 0` 环境选择、`/pstack setup` 预算与角色确认及 `/pstack automate-me` 访谈中，调用原生 `ask_question` 工具（无需自行添加题号与“其他”选项，推荐项置首并加 `(Recommended)` 前缀）；在 `agy -p` 无头打印模式下退化为纯文本提问。

---

## 8. 工作区会话记录审计（`recall`、`automate-me`、`session-pickup`、`eval`、`show-me-your-work`、`worktree-cleanup`）

1. **读取指定会话与子会话轨迹**：
   - 会话日志固定位于：`<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`（紧凑版）与 `transcript_full.jsonl`（完整版）。
   - 先读取 `transcript.jsonl`；仅当某行包含 `truncated_fields` 且审计需要完整工具输出时，按相同行号读取 `transcript_full.jsonl`。
   - 追溯某次主会话派发的全部子智能体：在主会话 `transcript.jsonl` 中用 `rg invoke_subagent` 提取子会话 `conversationId`，再按 `<appDataDir>/brain/<child-conversation-id>/.system_generated/logs/transcript.jsonl` 逐一核查。
2. **按当前项目枚举历史会话**：
   - 在终端执行 `agy conversations` 子命令，或通过本地 `ConversationService` Connect HTTP+JSON 接口按当前 `$ANTIGRAVITY_PROJECT_ID`（或 `$ANTIGRAVITY_CONVERSATION_ID`）精确过滤，严禁跨项目读取无关会话：
     ```bash
     curl -sS -X POST \
       "http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/ListConversations" \
       -H "Content-Type: application/json" \
       -H "Connect-Protocol-Version: 1" \
       -H "x-antigravity-csrf-token: $ANTIGRAVITY_CSRF_TOKEN" \
       -d '{"projectId": "'"$ANTIGRAVITY_PROJECT_ID"'", "pageSize": 30, "includeArchived": false}'
     ```
   - 报告中引用会话时使用 `[<标题或ID>](conversation://<conversation-id>)` 或会话 UUID。

---

## 9. 后台任务、定时循环与可视化产物

- **后台命令（`run_command` + `manage_task`）**：常驻开发服务器设 `IsDaemon: true` 与 `WaitMsBeforeAsync: 500`；`<pstack-dir>/scripts/watch-pr/watch-pr` 等预期会结束的监控命令设 `IsDaemon: false` 并配置 `NotificationTimeoutSeconds`，通过 `manage_task` 查看状态、发送输入或终止进程。
- **定时与循环巡检（`schedule`）**：`autonomous-run`、`autopilot-full`（如每小时巡检 `CronExpression: "0 * * * *"`）及延时重检统一调用原生 `schedule` 工具（单次设 `DurationSeconds` 与可选 `TimerCondition`，周期设 `CronExpression` 与 `MaxIterations`），任务结束后通过 `manage_task` 取消活跃调度。
- **可视化、Artifact 与浏览器验证**：
  - 长篇报告与架构拆解可写入 `<appDataDir>/brain/<conversation-id>/` 下的 Markdown Artifact（原生支持 Mermaid `flowchart`、`sequenceDiagram`、`stateDiagram-v2`、`classDiagram`、`erDiagram`、`xychart-beta` 与 `carousel` 轮播；嵌入本地图片前须先将图片复制至该会话的 Artifact 目录）；若处于 CLI 终端视图（`cli_overrides`），不使用桌面端专属 UI 指引，直接给出可点击 `file://` 链接；若会话挂载了 `magpie` HTML Artifact 发布工具，亦可发布自包含交互页。
  - Web UI 实测与截图验证优先读取并调用 `ego-browser` 技能（或内置浏览器自动化工具）。
