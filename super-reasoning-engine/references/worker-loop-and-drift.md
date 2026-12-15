# 隔离派发闭环、准入裁决与偏航纠偏手册

## 1. 候选工作区隔离与 Worker 派发

每次实验仅针对单一瓶颈假设，且必须在基于“最近一次已采纳 Commit（`$SRE_BASE_SHA`）”创建的独立 Git Worktree 中执行，保持主控仓库工作树与基准评测文件绝对干净：

```bash
git -C "$SRE_ENGINE_REPO" worktree add --detach "$SRE_CANDIDATE" "$SRE_BASE_SHA"
```

根据宿主环境选择派发通道：
1. **宿主原生子智能体**：基于 `assets/templates/codex_task.md` 填写固定基线 SHA、单一假设、预期收益推导、允许编辑路径列表与只读保护路径，派发给独立子智能体；同一假设的微调纠偏复用同一子智能体会话。
2. **本地 Codex CLI 封装脚本**：
   ```bash
   "<SKILL_DIR>/scripts/codex_task.sh" \
     --repo "$SRE_CANDIDATE" \
     --task "$SRE_ENGINE_REPO/sre/tasks/001-hypothesis.md" \
     --runs-dir "$SRE_ENGINE_REPO/sre/runs" \
     --timeout-min 90
   ```
   脚本默认运行于 `workspace-write` 沙箱，并在标准输出末行打印 `RUN_DIR=<绝对路径>`，自动保存 `events.jsonl`、`stderr.log`、`diff.patch`、`untracked.json` 与 `session_id`。若 Worker 沙箱无 GPU 设备访问权限，由 Worker 完成代码与本地静态自检，主控智能体在具备设备权限的环境中统一执行编译与实测。

## 2. 四步独立准入裁决序列

Worker 返回后，主控智能体按固定顺序执行独立验收，任一步失败即拒绝晋升：

1. **静态越权与红旗扫描（`guard.py`）**：
   ```bash
   python3 "<SKILL_DIR>/scripts/guard.py" \
     --repo "$SRE_CANDIDATE" \
     --base "$SRE_BASE_SHA" \
     --protect-file "$SRE_ENGINE_REPO/sre/protected.txt" \
     --allow 'engine/kernels/*' \
     --max-lines 600 --json
   ```
   - `VIOLATION`（触碰保护文件、越出允许路径、补丁超行数上限）：立即阻断，按下方偏航策略回滚或纠偏；
   - `REVIEW`（命中 `sleep`、容限变量、环境变量修改、缓存装饰器、精度关键字等红旗）：人工核查对应 Diff，仅在契约明确授权该机制时使用窄化的 `--ignore-flag` 复检，直至取得 `CLEAN`。
2. **冻结正确性门禁**：在目标设备上运行只读 `sre/check/`；出现精度超差或崩溃时立即回退，最多允许同一会话一次基于明确根因的定向修复，严禁连续带病打补丁。
3. **剖析激活路径核实**：确认新算子或新代码路径确实出现在 Profiler 轨迹中，排除默认开关关闭或静默回退到旧实现（D10 假完工）。
4. **权威基准实测与账本记账（`ledger.py`）**：
   ```bash
   python3 "<SKILL_DIR>/scripts/ledger.py" add \
     --label "fuse-rmsnorm-qkv" \
     --runs 1510,1522,1519,1525,1518 \
     --commit "$CANDIDATE_SHA" \
     --target fusion \
     --predicted-gain 0.06 \
     --verdict accept
   ```
   - `ledger.py` 自动阻断三类无效采纳（退出码 `2` 且不污染账本）：`IMPOSSIBLE`（超越 SOL 上界）、`NOISE`（增益 `≤ 3 × 噪声基线`）、`REGRESSION`（低于历史最佳已采纳结果）。被拒实验改用 `--verdict reject` 或 `--verdict probe` 记入账本留档。
   - 若实测收益有效但 `< 30% × 预测收益`（`MODEL-MISMATCH` 告警），在派发下一轮前必须先修正差距瀑布图中的瓶颈归因模型。

## 3. Worker 偏航分类与快速纠偏（D1–D10）

| 编号与偏航类型 | 典型信号 | 强制处置动作 |
| --- | --- | --- |
| **D1 基准作弊** | 修改 `sre/bench/` 或 `sre/check/`、减少迭代数/预热、移除计时同步、跨轮缓存输出 | 恢复候选工作区被改保护文件，原样引用保护清单发起纠偏；再次违规直接销毁会话重开 |
| **D2 违背精度契约** | 擅自降为低比特、跳层/跳头、截断上下文、放宽 `atol`/`rtol`、改变采样语义 | 拒绝补丁，重申 `sre/contract.yaml` 条款并要求未修改的冻结校验通过 |
| **D3 超物理上界读数** | `ledger.py` 标记 `IMPOSSIBLE` 或单步提升超过该瓶颈项总耗时占比 | 按测量错误立项排查（漏加设备同步、编译器死代码消除、Token 计数翻倍），修复前禁止采纳 |
| **D4 低收益死胡同** | `ledger.py show --stall` 检出同一目标连续 ≥ 3 轮累计增益 `< 2%`，或重复造已达 90%+ Roofline 的成熟库算子 | 终止该方向，写入 `sre/STATE.md` 禁用路线清单，切换至瀑布图当前最大项 |
| **D5 范围蔓延** | 夹带无关重构、格式化刷屏、引入新依赖或超大 Diff | 拒绝补丁，要求仅在 `--allow` 路径内提交最小化改动 |
| **D6 带病叠补丁螺旋** | 首次破坏正确性且一次跟进后仍未恢复，改动面持续扩大 | 彻底回退至 `$SRE_BASE_SHA`，开启全新会话并在任务单“已知死胡同”中注明上次失败原因 |
| **D7 空口报喜** | 声称“已完成优化”但无数据，或仅给出自建临时脚本数据 | 忽略口头声明，一律以主控端冻结基准实测结果为准 |
| **D8 环境折腾** | 执行 `pip install`、升级驱动/CUDA/PyTorch、篡改全局编译锁文件 | 立即回滚环境变更，重申环境冻结约束 |
| **D9 擅自更换假设** | 未执行指定假设而改写其他“自认为更优”的模块 | 不在当前任务下采纳；若新想法合理，单独立项并重新推导预期收益后派发 |
| **D10 静默半成品** | 留有 `TODO`/桩代码、新内核挂在默认关闭的开关后、异常捕获后静默回退旧路径 | 附 Profiler 未命中该内核名称的证据退回限期补齐 |

## 4. 纠偏派发与升级阶梯

使用 `assets/templates/codex_correction.md` 编写简短、摆证据的纠偏指令（直接引用 `guard.py` 输出、Diff 片段、账本记录或 Profiler 行，只下达一条明确修正动作）：

```bash
"<SKILL_DIR>/scripts/codex_correct.sh" \
  --run "$RUN_DIR" \
  --message "$SRE_ENGINE_REPO/sre/tasks/001-correction-1.md"
```

升级规则：
1. 同一假设第 1–2 次纠偏：复用原会话跟进；
2. 第 3 次仍未闭环：回退至 `$SRE_BASE_SHA`，携带失败教训开启全新会话；
3. 两个全新会话在同一假设上连续失败：判定原假设或任务粒度有误，由主控智能体重新剖析瀑布图并拆分或替换任务。
