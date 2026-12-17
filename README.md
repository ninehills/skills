# Skills

Agent 插件与技能仓库。仓库内全部技能默认标记为仅显式调用（`SKILL.md` 设置 `disable-model-invocation: true`，`agents/openai.yaml` 设置 `allow_implicit_invocation: false`），不占用默认系统提示词配额。

仓库采用实体根目录加插件镜像结构：
- 仓库根目录 `<name>/` 存放全部技能实体文件，直接兼容 Magpie（GitHub 同步与本地目录扫描）、直接 `git clone` 作为 `skills` 目录及 `npx skills add`，不引入根目录软链接。
- 隐藏目录 `.plugins/<name>/` 按 [Agent Plugins 1.0.0](https://agent-plugins.org) 规范提供各独立插件的 `plugin.json`（含 `$schema`）、平台扩展清单与 `skills/<name>/` 镜像副本，供 ETA、Claude Code、OpenAI Codex、Cursor 与 Antigravity 插件市场按单插件独立检出与安装；隐藏前缀 `.plugins/` 使各类技能扫描器在直接克隆仓库时不产生重复加载。
- 维护规范：修改根目录 `<name>/` 内容后，执行 `python3 .plugins/sync.py` 同步至 `.plugins/<name>/skills/<name>/`（可用 `python3 .plugins/sync.py --check` 校验一致性）。

## 技能与插件列表

| 名称 | 说明 | 来源 |
| --- | --- | --- |
| [latex-thesis-writing](latex-thesis-writing/) | 中文学位论文 LaTeX 工程搭建、高校模板适配、TikZ/PGFPlots 矢量图表、去 AI 痕迹润色与盲审定稿复盘 | [zuoliangyu/LaTeX-Thesis-Writing](https://github.com/zuoliangyu/LaTeX-Thesis-Writing)、[jinhui-skills](https://github.com/LSTM-Kirigaya/jinhui-skills) |
| [patent-draft-agent](patent-draft-agent/) | 中国专利技术交底书四阶段渐进式撰写、现有技术对比检索、Mermaid 附图生成与反 AI Slop 静态质检 | 自建重构 |
| [pstack](pstack/) | 通用多环境工程与验证套件（含启动前置 `env` 加载与 `zeron` / `codex` / `claude-code` / `antigravity` / `herdr-app` 中文环境适配、22 个 Playbook、35 个专项工作流与 24 条工程原则） | [cursor/plugins `pstack/skills`](https://github.com/cursor/plugins/tree/main/pstack/skills) |
| [requirement-polish](requirement-polish/) | 将模糊想法或草稿提示词梳理为结构化任务说明与交付前核对表（英文版） | [colaskill.com/zh/requirement-polish](https://colaskill.com/zh/requirement-polish/) |
| [requirement-polish-zh](requirement-polish-zh/) | 将模糊想法或草稿提示词梳理为结构化任务说明与交付前核对表（中文版） | [colaskill.com/zh/requirement-polish](https://colaskill.com/zh/requirement-polish/) |
| [super-reasoning-engine](super-reasoning-engine/) | 大语言模型推理 Roofline / Speed-of-Light 物理性能上界估算与受控单假设优化闭环 | [HappyFox001/Super-Reasoning-Engine](https://github.com/HappyFox001/Super-Reasoning-Engine) |

## 安装方式

### 1. ETA 插件市场（Git 目录）

在 ETA「设置 → 插件」中添加以下任一 `raw.githubusercontent.com` 目录地址（域名须保持 `raw.githubusercontent.com`；如需 GitHub 代理，请在 ETA 插件设置中的 GitHub Proxy 字段单独配置代理前缀）：

```text
https://raw.githubusercontent.com/ninehills/skills/main/.claude-plugin/marketplace.json
```

（等价分支引用地址 `https://raw.githubusercontent.com/ninehills/skills/refs/heads/main/.claude-plugin/marketplace.json` 或 Cursor 格式地址 `https://raw.githubusercontent.com/ninehills/skills/HEAD/.cursor-plugin/marketplace.json` 均可使用；更新清单后点击右上角「清除缓存」刷新目录即可按单插件预览并安装。）

### 2. Claude Code

单步安装（Claude Code 2.1.275 及以上版本交互会话内执行）：

```text
/plugin install pstack --marketplace ninehills/skills
/plugin install latex-thesis-writing --marketplace ninehills/skills
/plugin install patent-draft-agent --marketplace ninehills/skills
/plugin install requirement-polish --marketplace ninehills/skills
/plugin install requirement-polish-zh --marketplace ninehills/skills
/plugin install super-reasoning-engine --marketplace ninehills/skills
```

命令行分步安装：

```bash
claude plugin marketplace add ninehills/skills
claude plugin install pstack@ninehills-skills
```

### 3. OpenAI Codex

```bash
codex plugin marketplace add ninehills/skills
codex plugin add pstack@ninehills-skills
```

### 4. Google Antigravity (`agy`)

按单插件子路径安装（将末尾 `pstack` 替换为目标插件名）：

```bash
agy plugin install https://github.com/ninehills/skills/tree/main/.plugins/pstack
```

### 5. Cursor

在 Cursor 交互会话中执行 `/add-plugin` 并输入 `ninehills/skills`（或配置市场地址 `https://raw.githubusercontent.com/ninehills/skills/HEAD/.cursor-plugin/marketplace.json`），按需选择单个插件安装。

### 6. 直接克隆作为 `skills` 目录、Magpie 与 `npx skills`

直接克隆为全局或工作区技能目录：

```bash
git clone https://github.com/ninehills/skills.git ~/.agents/skills
```

或按需软链单个技能：

```bash
git clone https://github.com/ninehills/skills.git ~/workspace/skills
ln -s ~/workspace/skills/pstack ~/.claude/skills/pstack
```

也可通过 `skills` CLI 安装，或在 Magpie Library 中添加 `ninehills/skills`（GitHub 源）或本地克隆路径 `~/workspace/skills`：

```bash
npx skills add ninehills/skills
```

## 调用方式

- Claude Code / Cursor / Google Antigravity / ETA / VS Code Copilot：`/skill-name`（部分平台插件命名空间下也可使用 `/plugin-name:skill-name`）
- Pi：`/skill:skill-name`
- OpenAI Codex：`$skill-name`（通过插件安装时为 `$plugin-name:skill-name`）
