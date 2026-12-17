# super-reasoning-engine

面向大语言模型推理性能分析与受控优化的 Agent 技能：基于 Roofline 模型、信息论每步最小访存字节下界与排队论（Little 定律）推导特定模型、加速器与负载下的物理性能上界（Speed-of-Light, SOL），并在冻结质量契约与评测脚本的前提下调度单假设优化循环。

## 目录结构

```text
super-reasoning-engine/
├── SKILL.md                                 # 技能入口、核心约束与渐进式加载路由
├── README.md                                # 技能说明与来源引用
├── agents/
│   └── openai.yaml                          # Codex 禁用隐式触发配置
├── references/
│   ├── sol-and-workload-model.md            # Roofline、信息论访存下界、MHA/GQA/MLA/MoE 与多卡通信公式
│   ├── hardware-and-measurement.md          # 硬件微基准实测、冻结评测线束、噪声基线与差距瀑布图
│   ├── optimization-playbook.md             # 下界削减型与开销消除型七类优化目录及常见陷阱
│   └── worker-loop-and-drift.md             # 隔离 Worktree 派发、准入裁决与 D1–D10 偏航纠偏手册
├── scripts/
│   ├── sol_calculator.py                    # 零第三方依赖 SOL 上界计算器（解析 HF config.json）
│   ├── guard.py                             # 候选补丁保护路径、修改范围与作弊红旗静态守卫
│   ├── ledger.py                            # 实验账本（含超物理上界、噪声阈值与回退校验）
│   ├── codex_task.sh                        # 本地 Codex CLI 隔离任务派发与日志采集封装
│   └── codex_correct.sh                     # 同一 Codex 会话增量纠偏与跟进封装
└── assets/
    ├── hardware.json                        # 主流加速器稠密算力与显存/互联带宽规格表
    └── templates/                           # 性能契约、保护清单、任务单、纠偏单与报告模板
```

## 来源

重构与汉化精炼自：[HappyFox001/Super-Reasoning-Engine](https://github.com/HappyFox001/Super-Reasoning-Engine)（MIT License）。已移除宣传视频、社交预览图及仓库级脚手架，合并精简为三阶段渐进式披露结构。
