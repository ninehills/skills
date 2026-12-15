# 硬件微基准实测与测量科学规范

## 1. 硬件环境采集与规格核查

在开展实测优化前，采集并冻结目标设备的完整运行参数：

```bash
# NVIDIA 平台
nvidia-smi -q | grep -Ei "product name|max clocks|power limit|memory total|bus|link"
nvidia-smi topo -m
nvidia-smi -q -d CLOCK,POWER,PERFORMANCE
nvcc --version

# AMD ROCm 平台
rocm-smi --showproductname --showmeminfo vram --showpower --showclocks
rocminfo | grep -i gfx
```

核查要点：
- **精确 SKU 区分**：同一架构的 SXM、PCIe、NVL 或限功耗版本在 HBM 带宽、TDP 与持续加速频率上差异显著。
- **使用稠密（Dense）算力峰值**：`assets/hardware.json` 记录的均为无结构化稀疏的稠密峰值；禁止使用厂商宣传页中带 2:4 稀疏假定的翻倍算力值。
- **核对累加精度**：部分消费级显卡在 FP16/FP8 输入配合 FP32 累加时算力减半，须以实际内核采用的（计算类型, 累加类型）为准。

## 2. 可达上界（Achievable SOL）微基准实测

数据手册提供理论上限，优化循环以**当前机器在当前功耗墙下实测的可达上限**为分母。可委派 Worker 按 `assets/templates/codex_task.md`（类型 `microbench`）编写微基准程序，由主控智能体亲自运行并将结果写入 `sre/hardware_measured.json`：

| 测量目标 | 微基准构造方式 | 常规可达比例参考 |
| --- | --- | --- |
| HBM 纯读/拷贝带宽 | `≥ 4 GB` 缓冲区向量化 128-bit 读取规约或设备内拷贝（预热后 ≥ 20 轮，设备事件计时） | 理论峰值的 85%–93% |
| 稠密张量峰值算力 | 目标精度下 `M=N=K=8192` 方阵 cuBLASLt / hipBLASLt GEMM，同时监测持续运行时的实际核心频率 | 理论峰值的 70%–90% |
| Decode 瘦长矩阵可达带宽 | 按模型真实层形状扫描 `[B, D] × [D, D_out]`（`B ∈ {1..256}`），折算实际有效带宽曲线 | Decode 阶段的核心实践上界 |
| 内核启动与图重放延迟 | 连续空内核启动耗时 vs 包含 `N` 个空内核的 CUDA/HIP Graph 单次重放耗时 | 单次启动 ~2–5 µs；图重放 < 1 µs/op |
| 多卡集合通信延迟 | `nccl-tests` / `rccl-tests` `all_reduce_perf -b 8K -e 256M -f 2 -g <p>` | 重点记录 Decode 真实消息尺寸（64 KB–2 MB）延迟 |

`sre/hardware_measured.json` 标准结构（供 `sol_calculator.py --measured` 直接读取）：

```json
{
  "gpu": "H100-SXM5-80GB",
  "hbm_bw_Bps": 3.05e12,
  "tensor_flops": {"bf16": 7.6e14, "fp8": 1.45e15},
  "link_bw_Bps": 4.1e11,
  "launch_us": 2.6,
  "graph_replay_us_per_kernel": 0.9,
  "clock_mhz_under_gemm": 1755,
  "power_limit_w": 700
}
```

## 3. 冻结评测线束与正确性门禁

在启动第一轮优化前，先建立并审查两套只读评测组件，提交至基线 Commit 并列入 `sre/protected.txt`：

1. **冻结基准测试（`sre/bench/`）**：
   - 加载与生产一致的权重与数据类型，固定随机种子、固定请求集及固定生成长度（吞吐评测开启 `ignore_eos` 并锁定 `max_tokens`）；
   - 预热 ≥ 3 轮完整推理（覆盖图捕获与算子自调优），计时区间前后显式执行设备同步（如 `torch.cuda.synchronize()`）；
   - 依据**实际输出 Token 数**统计吞吐，禁止直接用请求参数相乘；
   - 单次运行输出一行标准 JSON：
     ```json
     {"metric":"decode_tok_s","value":1235.4,"unit":"tok/s","tokens":32768,"wall_s":26.52,"p50_tpot_ms":25.4,"p99_tpot_ms":28.1,"p99_ttft_ms":310.0,"batch":32,"ctx":2560,"gpu_clock_mhz":1785,"commit":"..."}
     ```
2. **冻结正确性校验（`sre/check/`）**：
   - 对比参考实现（HF Transformers BF16/FP32 或已验证基线版本）在固定测试集上的 Teacher-forced Logits（最大绝对误差、平均 KL 散度、Top-1 一致率）；
   - 涉及量化或近似注意力时，附加契约规定的下游评测集得分校验；
   - 所有阈值从只读的 `sre/contract.yaml` 读取，严禁硬编码在可编辑业务代码中。

## 4. 统计严谨性与环境控制

- **独占设备与频率稳定**：评测期间确认 GPU 无其他计算进程；权限允许时锁定应用频率消除温度漂移对微小收益的干扰，最终报告同时给出默认频率下的复测值。
- **重复次数与噪声基线**：基线阶段对未修改引擎连续运行 10 次，由 `ledger.py init` 标定相对噪声水平（或记录多轮 `--runs`）；后续每个候选版本至少重复 ≥ 5 次取中位数，仅当净提升 `> 3 × 噪声基线` 时才可判定为有效收益；当增益接近阈值时采用 `A, B, A, B...` 交替测量抵消热漂移。

## 5. 剖析与差距瀑布图（Gap Waterfall）

使用 Nsight Systems（`nsys`）、Nsight Compute（`ncu`）、`rocprofv3` 或 PyTorch Profiler 采集单步时间线，将“实测单步耗时”与“可达 SOL 单步下界”之间的差值分解为差距瀑布图并维护于 `sre/waterfall.md`：

```text
可达 SOL 单步时间下界                              (sol_calculator --measured)
+ Σ 各类核心算子距自身算子级 SOL 的差值            (按 GEMM/GEMV、Attention、Norm/Act、Sampling、Comm 分组)
+ 算子间设备空闲间隙                              (内核启动开销、流依赖泡沫)
+ 主机端阻塞停顿                                  (Python 调度、CPU 采样、隐式 Host-Device 同步)
= 实测单步总耗时
```

每轮采纳新补丁后更新 `sre/waterfall.md`，下一轮始终优先攻击剩余占比最大的单项。
