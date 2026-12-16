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

## 调用方式

- Claude Code / Cursor / VS Code Copilot：`/skill-name`
- Pi：`/skill:skill-name`
- OpenAI Codex：`$skill-name`
