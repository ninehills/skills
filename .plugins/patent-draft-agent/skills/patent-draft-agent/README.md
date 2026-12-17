# patent-draft-agent

面向中国专利实务的专利技术交底书撰写与审查技能：采用四阶段渐进式披露流程，内置严格的专利法语体约束与确定性反 AI Slop 静态质检脚本，消除时代宏大叙事、凑字数注水、虚构量化百分比、同义词轮换及自限保护范围等常见大语言模型撰写缺陷。

## 目录结构

```text
patent-draft-agent/
├── SKILL.md                                   # 技能入口、五条实务红线与四阶段按需加载路由
├── README.md                                  # 技能说明与来源说明
├── agents/
│   └── openai.yaml                            # Codex 禁用隐式触发配置
├── references/
│   ├── anti-slop-patent-style.md              # 专利交底书反 AI Slop 语体规范与禁用表达对照表
│   ├── stage-1-intake-and-title.md            # 技术要素完备性核验、≤25 字发明名称与检索词矩阵
│   ├── stage-2-prior-art-search.md            # 现有技术检索规程（mcporter 与内置搜索双通道回退）
│   └── stage-3-disclosure-drafting.md         # 交底书三章标准结构、算法/装置展开规范与 Mermaid 附图准则
├── scripts/
│   ├── check_env.sh                           # 非阻塞检索通道探测脚本（识别 mcporter / Exa / 内置回退）
│   └── audit_disclosure.py                    # 交底书标题、结构、附图标记一致性与反 AI Slop 静态质检工具
└── assets/
    └── mcporter.json                          # 可选的 google-patents-mcp 与 exa MCP 服务配置
```

## 来源

在本地自建 `patent-draft-agent` 流水线与企业软件/算法类专利技术交底书模板基础上彻底重构：废除机械字数配额与六子代理冗余提示词，重写为四阶段渐进式披露架构与 `audit_disclosure.py` 自动化反 AI Slop 门禁。
