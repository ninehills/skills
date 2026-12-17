---
name: super-reasoning-engine
description: "基于 Roofline 模型、信息论访存下界与排队论估算大语言模型（LLM）推理的物理性能上界（Speed-of-Light, SOL），并在冻结质量契约与基准测试的前提下监督单假设推理内核及服务优化循环。适用于 Prefill/Decode 吞吐、TTFT/TPOT 延迟建模、GPU 微基准实测与受控性能优化。"
disable-model-invocation: true
---

# 大模型推理物理上界与受控优化引擎

本技能通过物理上界（Speed-of-Light, SOL）建模与监督—执行分离机制开展大模型推理性能分析及迭代优化。设 `<SKILL_DIR>` 为本 `SKILL.md` 所在绝对路径，目标推理引擎仓库为工作目录。

## 核心约束

1. **物理上界硬校验**：任何超过已测定 SOL 上界的吞吐或延迟结果一律视为测量缺陷（如缺失设备同步、Token 计数错误或缓存跳算），在定位原因前禁止采纳。
2. **评测与实现职责分离**：主控智能体（Supervisor）独占冻结的正确性校验脚本、权威基准测试与实验账本（`sre/ledger.jsonl`）；执行智能体（Worker，原生子智能体或 `codex` CLI）仅在隔离 Git Worktree 中修改授权文件，其自报性能数据仅作线索，不得直接作为采纳依据。
3. **冻结工作负载契约**：模型配置、权重与 KV 精度、误差容限（KL 散度 / Logit 误差 / 任务精度）、输入输出长度分布、并发策略与延迟 SLO 在启动优化循环前固化于 `sre/contract.yaml`；未经用户显式批准，不得放宽精度或修改测试集。
4. **单轮单假设可归因**：每次派发仅针对差距瀑布图（Gap Waterfall）中的单一瓶颈项并给出预期收益推导；拒绝将多处无关改动捆绑在同一补丁中。
5. **全量账本留痕**：每次基线测量与候选验证均通过 `scripts/ledger.py` 追加记录，确保跨上下文恢复时状态可追溯，采纳门槛为净收益超过 3 倍实测噪声基线。

## 运行模式与渐进式加载路由

**禁止一次性加载全部参考文档。** 先判定用户诉求属于“静态上界估算”还是“实测迭代优化”，再按当前所处阶段读取对应的单个参考文件：

| 运行阶段 / 任务类型 | 按需读取的参考文档 | 调用的脚本与模板资源 |
| --- | --- | --- |
| **模式一：静态 SOL 上界估算**（无需 GPU 与 Worker） | `references/sol-and-workload-model.md` | `scripts/sol_calculator.py`、`assets/hardware.json`、`assets/templates/sol_report.md` |
| **阶段 A–B：契约固化、硬件微基准实测与噪声标定** | `references/hardware-and-measurement.md` | `assets/templates/contract.yaml`、`assets/templates/protected.txt`、`assets/templates/AGENTS.md` |
| **阶段 C–D：SOL 推导、基线剖析与差距瀑布图构建** | `references/sol-and-workload-model.md`、`references/hardware-and-measurement.md` | `scripts/sol_calculator.py`、`scripts/ledger.py` |
| **阶段 E（选型）：针对最大差距项选择优化手段** | `references/optimization-playbook.md` | — |
| **阶段 E–F（闭环）：隔离派发、越权守护、偏航纠偏与收敛报告** | `references/worker-loop-and-drift.md` | `scripts/codex_task.sh`、`scripts/codex_correct.sh`、`scripts/guard.py`、`scripts/ledger.py`、`assets/templates/codex_task.md`、`assets/templates/codex_correction.md`、`assets/templates/final_report.md` |

## 快速执行命令速查

### 1. 估算理论或实测可达 SOL

```bash
python3 "<SKILL_DIR>/scripts/sol_calculator.py" \
  --model path/to/config.json \
  --gpu H100-SXM5-80GB \
  --weight-bits 16 --kv-bits 16 --tp 1 \
  --prompt-len 2048 --gen-len 512 \
  --batch-sweep 1,8,32,64,128,256 --tpot-slo-ms 30 \
  --json sre/sol.json
```

完成硬件微基准实测后，追加 `--measured sre/hardware_measured.json` 获取实测可达上界。

### 2. 初始化与写入实验账本

```bash
python3 "<SKILL_DIR>/scripts/ledger.py" init --sol sre/sol.json --metric decode_tok_s --target-frac 0.85
python3 "<SKILL_DIR>/scripts/ledger.py" add --label baseline --runs 1230,1233,1235,1236,1239 \
  --commit "$(git rev-parse HEAD)" --verdict baseline
```

### 3. 校验候选补丁边界

```bash
python3 "<SKILL_DIR>/scripts/guard.py" \
  --repo "$CANDIDATE_WORKTREE" \
  --base "$BASE_SHA" \
  --protect-file sre/protected.txt \
  --allow 'csrc/kernels/*' \
  --max-lines 600 --json
```

## 收敛与终止条件

满足以下任一条件时停止派发并基于 `assets/templates/final_report.md` 输出 `sre/REPORT.md`：
1. **达到目标比例**：实测指标达到 `sre/contract.yaml` 设定的可达 SOL 目标占比（常规 Decode 目标 ≥ 85%，Prefill 目标 ≥ 75%）；
2. **进入渐近平台**：连续 3 次被采纳迭代的单次收益均 `< 1%`，且差距瀑布图中无剩余单项占比 `> 3%`；
3. **触及契约边界**：下一步有效手段需降低精度、变更采样语义、调整 SLO 或增加设备数（须用 SOL 计算量化收益后交由用户决策）；
4. **耗尽预算**：达到用户指定的最大迭代轮数或墙钟时间上限。
