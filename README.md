# Skills

Agent 技能仓库。仓库内全部技能默认标记为仅显式调用（`SKILL.md` 设置 `disable-model-invocation: true`，`agents/openai.yaml` 设置 `allow_implicit_invocation: false`），不占用默认系统提示词配额。

## 技能列表

| 目录 | 说明 | 来源 |
| --- | --- | --- |
| [latex-thesis-writing](latex-thesis-writing/) | 中文学位论文 LaTeX 工程搭建、高校模板适配、TikZ/PGFPlots 矢量图表、去 AI 痕迹润色与盲审定稿复盘 | [zuoliangyu/LaTeX-Thesis-Writing](https://github.com/zuoliangyu/LaTeX-Thesis-Writing)、[jinhui-skills](https://github.com/LSTM-Kirigaya/jinhui-skills) |
| [patent-draft-agent](patent-draft-agent/) | 中国专利技术交底书四阶段渐进式撰写、现有技术对比检索、Mermaid 附图生成与反 AI Slop 静态质检 | 自建重构 |
| [pstack](pstack/) | 通用多环境工程与验证套件（含启动前置 `env` 加载与 `zeron` / `codex` / `claude-code` / `antigravity` / `herdr-app` 中文环境适配、22 个 Playbook、35 个专项工作流与 24 条工程原则） | [cursor/plugins `pstack/skills`](https://github.com/cursor/plugins/tree/main/pstack/skills) |
| [requirement-polish](requirement-polish/) | 将模糊想法或草稿提示词梳理为结构化任务说明与交付前核对表（英文版） | [colaskill.com/zh/requirement-polish](https://colaskill.com/zh/requirement-polish/) |
| [requirement-polish-zh](requirement-polish-zh/) | 将模糊想法或草稿提示词梳理为结构化任务说明与交付前核对表（中文版） | [colaskill.com/zh/requirement-polish](https://colaskill.com/zh/requirement-polish/) |
| [super-reasoning-engine](super-reasoning-engine/) | 大语言模型推理 Roofline / Speed-of-Light 物理性能上界估算与受控单假设优化闭环 | [HappyFox001/Super-Reasoning-Engine](https://github.com/HappyFox001/Super-Reasoning-Engine) |

## 插件市场（Marketplace）安装方式

仓库根目录同时提供多平台插件与市场清单，保持原有根目录技能路径不变：

| 平台 | 清单路径 | 安装粒度 |
| --- | --- | --- |
| Claude Code | `.claude-plugin/marketplace.json` | 单个技能插件或 `ninehills-skills` 全量合集 |
| OpenAI Codex | `.agents/plugins/marketplace.json`、`.codex-plugin/plugin.json` | `ninehills-skills` 全量合集 |
| Google Antigravity (`agy`) | `plugin.json` | `ninehills-skills` 全量合集 |
| Cursor | `.cursor-plugin/marketplace.json`、`.cursor-plugin/plugin.json` | `ninehills-skills` 全量合集 |

### Claude Code

单步安装（Claude Code 2.1.275 及以上版本交互会话内执行）：

```text
/plugin install pstack --marketplace ninehills/skills
/plugin install latex-thesis-writing --marketplace ninehills/skills
/plugin install patent-draft-agent --marketplace ninehills/skills
/plugin install requirement-polish --marketplace ninehills/skills
/plugin install requirement-polish-zh --marketplace ninehills/skills
/plugin install super-reasoning-engine --marketplace ninehills/skills
/plugin install ninehills-skills --marketplace ninehills/skills
```

命令行分步安装：

```bash
claude plugin marketplace add ninehills/skills
claude plugin install pstack@ninehills-skills
```

### OpenAI Codex

```bash
codex plugin marketplace add ninehills/skills
codex plugin add ninehills-skills@ninehills-skills
```

### Google Antigravity (`agy`)

```bash
agy plugin install https://github.com/ninehills/skills
```

### Cursor

在 Cursor 交互会话中执行 `/add-plugin` 并指定仓库 `ninehills/skills`（或本地克隆路径），选择 `ninehills-skills` 安装。

### 独立技能工具与 Magpie

```bash
npx skills add ninehills/skills
```

Magpie Library 可直接按 `ninehills/skills` 仓库根路径下的各技能子目录同步。

## 调用方式

- Claude Code / Cursor / Google Antigravity / VS Code Copilot：`/skill-name`（通过插件安装并出现命名空间前缀时也可使用 `/plugin-name:skill-name`）
- Pi：`/skill:skill-name`
- OpenAI Codex：`$skill-name`（通过插件安装时为 `$ninehills-skills:skill-name`）
