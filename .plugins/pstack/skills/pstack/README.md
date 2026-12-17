# pstack（单一整合技能版）

源自 `cursor/plugins` 仓库 [`pstack/skills`](https://github.com/cursor/plugins/tree/main/pstack/skills) 的通用多环境工程与验证技能。全库原 60 个拆分技能已整合为单一 `pstack` 技能（仅保留根 [`SKILL.md`](./SKILL.md) 一个技能注册入口），统一通过 `/pstack ...` 调用，彻底移除了特定编辑器绑定，并通过 [`env/`](./env/README.md) 目录按宿主环境加载智能体管理与模型配置规范。

## 安装与调用

将本 `pstack/` 目录置于 `skills/` 技能仓库或软链接至目标智能体的技能目录，智能体仅加载并注册一个技能：`pstack`（默认设置 `disable-model-invocation: true` 与 `agents/openai.yaml` `allow_implicit_invocation: false`，仅在显式调用时激活）。

### 调用语法

- **配置当前环境的 Harness、模型与推理预算**：
  ```text
  /pstack setup
  /pstack env=zeron setup
  ```
- **执行严谨工程任务（默认进入 Poteto Mode，自动匹配 22 个 Playbook）**：
  ```text
  /pstack 修复滚动在空闲时每 750ms 漂移一次的缺陷，先复现再修复并给出运行证据
  /pstack env=zeron 为存储层新增批量写入接口并完成端到端验证
  ```
  启动消息未指定 `env=<name>` 时，`Step 0` 会先列出 `env/` 下可用环境（`zeron`、`codex`、`claude-code`、`antigravity`、`herdr-app` 及 `generic`），等待用户输入 `env` 后加载 `env/<env>.md` 再进入执行流程。
- **调用内置专项工作流（35 项）或工程原则（24 项）**：
  ```text
  /pstack help
  /pstack how 任务取消链路如何工作，是否存在 N+1 查询？
  /pstack why 这个特性开关为何尚未默认开启？
  /pstack teach 结合图表讲清当前状态机改造方案
  /pstack architect 先敲定跨模块边界的类型与签名
  /pstack arena 对该解析器并行生成多套候选方案并交叉评审融合
  /pstack swarm 对 packages/ 下每个子包并行执行校验并汇总单份报告
  /pstack interrogate 对当前分支差异执行多模型对抗审查，仅保留实测复现的问题
  /pstack no-comments
  /pstack ketchup
  /pstack statechart ...
  ```

## 目录结构

```text
pstack/
├── SKILL.md                      # 唯一技能入口：/pstack 命令路由、Step 0 环境输入、Poteto Mode 核心规范
├── README.md                     # 中文使用与结构说明
├── LICENSE                       # MIT 许可证
├── agents/
│   └── openai.yaml               # 禁用隐式自动触发配置
├── env/                          # 运行环境适配说明目录（中文）
│   ├── README.md                 # 环境加载规范、generic 通用基线与新增环境适配契约
│   ├── zeron.md                  # Zeron 多 Harness/模型编排与会话审计规范
│   ├── codex.md                  # OpenAI Codex CLI / Desktop 子智能体与模型配置规范
│   ├── claude-code.md            # Anthropic Claude Code Agent 工具与工作树隔离规范
│   ├── antigravity.md            # Google Antigravity 子智能体、动态工作流与跨厂商扩展规范
│   └── herdr-app.md              # Herdr（hc + herdr-app）多终端 Agent 团队编排规范
├── playbooks/                    # Poteto Mode 的 22 个任务执行剧本
├── workflows/                    # 35 个按需加载的专项工作流模块（setup、help、arena、swarm、interrogate 等）
├── principles/                   # 24 个按需加载的工程原则模块
├── references/                   # 子智能体契约（worker、delegate、comment-sicko）、自动评审分流与提示词模板
└── scripts/                      # PR 队列监控（watch-pr）、Worktree 审计、决策日志写入与 TLA+/Lean4 状态图脚本
```
