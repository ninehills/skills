# 运行环境适配规范（`env/`）

`pstack` 将工程流程与宿主运行环境解耦：[`SKILL.md`](../SKILL.md)、`playbooks/`、`workflows/` 与 `principles/` 仅定义任务分解、验证标准与工程原则；本目录下的 `env/<env>.md` 定义具体宿主环境中的子智能体派发、多执行器（Harness）与模型配置、工作区隔离、会话记录读取、后台监控及可视化输出方式。

调用 `/pstack`（或 `/pstack setup` 及其他涉及子智能体派发、角色配置或会话记录读取的子命令）时，若当前会话尚未指定 `env`，`SKILL.md` 的 `Step 0` 会先列出本目录下的可用环境并等待用户输入 `env`，随后加载对应的 `env/<env>.md` 并在整个会话及下级子智能体中保持一致。

## 可用环境清单

| 环境标识 | 适配文档 | 适用运行环境 |
| --- | --- | --- |
| `zeron` | [`zeron.md`](./zeron.md) | Zeron 多智能体编排环境（通过 `zeron` CLI 管理多 Harness 与模型目录、`create_chat` / `create_chats` 异步子会话派发、`read_chat` 会话记录审计、`run_command` 跨设备与后台命令、`show_visual` / `show_image` 内联可视化）。 |
| `codex` | [`codex.md`](./codex.md) | OpenAI Codex CLI 与 Codex Desktop 环境（`spawn_agent` / `wait` / `send_input` / `close_agent` 原生多智能体与 `codex exec` 子进程隔离、`models_cache.json` 与 `.codex/agents/*.toml` 角色配置、`state_5.sqlite` / `thread_history_1.sqlite` 会话审计）。 |
| `claude-code` | [`claude-code.md`](./claude-code.md) | Anthropic Claude Code CLI 与 IDE 扩展环境（`Agent` 工具 `general-purpose` / `Explore` 派发、`isolation: "worktree"` 隔离、`TodoWrite` / `AskUserQuestion` 交互、`~/.claude/projects/<slug>/` JSONL 会话审计）。 |
| `antigravity` | [`antigravity.md`](./antigravity.md) | Google Antigravity CLI（`agy`）、Antigravity 2.0 桌面端与 IDE 环境（`invoke_subagent` 档位与 `Workspace` 分支隔离、`run_workflow` 动态 Python 编排、可选 `agy-powertools_external` 跨厂商 MCP 委托、`schedule` 定时唤醒与 `brain/<id>` 会话日志审计）。 |
| `herdr-app` | [`herdr-app.md`](./herdr-app.md) | Herdr 多终端团队编排环境（通过 `hc` 启动持久交互式多 CLI 成员终端、`TEAM.md` 静态通讯录与低频回报纪律、`hc wait --children` 按事件等待、跨机执行以及 `herdr-app` 窗口 Tab 命名与帧截图核验）。 |
| `generic` | 下文通用基线 | 尚未提供专用 `env/<name>.md` 的独立 CLI 或 IDE 智能体环境，直接调用宿主原生的子智能体、清单与终端工具。 |

## 通用回退基线（`env=generic`）

当用户选择 `generic` 时，按以下约定执行：

- **角色配置文件路径**：优先读取项目根目录 `.pstack/generic.md`，未配置时读取 `~/.config/pstack/generic.md`；配置值为宿主子智能体工具原生接受的模型标识符，或 `inherit-parent` / `auto`。
- **子智能体派发**：调用宿主原生后台子智能体工具；若宿主无子智能体工具，则在独立 Git Worktree 中按序执行，并在报告中注明跳过了跨厂商模型交叉评审。
- **只读沙箱**：优先启用宿主的只读子智能体模式，同时在任务说明中写明禁止修改文件，并在结束后执行 `git status` 核验。
- **工作区隔离**：存在并发写入或多候选对比时，预先通过 `git worktree add <path> -b <branch> <base>` 为各执行单元创建独立工作树。
- **任务清单与结构化提问**：优先使用宿主提供的步骤清单工具与多选提问工具；宿主未提供时，在回复中维护 Markdown 核对表并以编号选项向用户提问。
- **生成技能目录**：项目级技能默认写入 `.agents/skills/<skill-name>/`（若仓库已有既定 `skills/` 目录则沿用），用户级技能默认写入 `~/.agents/skills/<skill-name>/`。
- **会话记录读取**：仅读取当前工作区作用域内的会话日志；宿主未暴露原始会话记录时，基于 `decisions.tsv`（`/pstack show-me-your-work`）、`git log` 与 PR 记录重建上下文，并说明原始会话记录不可访问。

## 新增环境适配文档契约

新增运行环境 `<name>` 时，在本目录下创建小写短横线命名的 `env/<name>.md`，须包含以下 9 项内容：

1. **调用入口与会话识别**：调用平台管理接口的 CLI、工具或 SDK 方式，以及读取当前会话 ID、工作目录与层级状态的方法。
2. **Harness、模型与推理等级发现**：`/pstack setup` 枚举可用执行器、模型 ID 与推理等级的方法，配置文件中的运行器描述语法，以及跨厂商模型多样性判定规则。
3. **配置与技能路径**：角色配置文件读写路径（默认 `.pstack/<name>.md` 与 `~/.config/pstack/<name>.md`）及项目级、用户级技能生成目录。
4. **子智能体单点派发与批量扇出**：单任务委托与多路并行扇出（`arena`、`swarm`、`interrogate`、`eval`、`recall`）的调用参数、只读与可写沙箱设置以及派发层级上限。
5. **工作区与分支隔离**：本地 Git Worktree（`cwd`）或云端/远端隔离沙箱的创建与绑定方式。
6. **生命周期与唤醒语义**：异步被动唤醒机制、追加消息、阻塞输入响应、任务取消与会话归档方法。
7. **任务清单与用户交互**：步骤进度跟踪工具与结构化多选提问工具的调用约定。
8. **工作区会话记录读取**：按当前项目过滤并读取历史会话与子会话记录的方法，严禁跨项目扫描无关会话。
9. **后台任务、循环调度与可视化**：长时后台进程（如 `watch-pr`）、无人值守定时巡检以及图表与图像内联渲染方式。
