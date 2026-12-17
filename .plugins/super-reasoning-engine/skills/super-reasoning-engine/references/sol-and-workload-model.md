# 物理上界（SOL）第一性原理与负载建模

## 1. 符号约定与 HF `config.json` 映射

| 符号 | 物理含义 | Hugging Face `config.json` 对应字段 |
| --- | --- | --- |
| `D` | 隐藏层维度 | `hidden_size` / `d_model` |
| `L` | Transformer 层数 | `num_hidden_layers` / `n_layer` |
| `H_q`、`H_kv` | Query 头数、KV 头数 | `num_attention_heads`、`num_key_value_heads`（缺省等于 `H_q`） |
| `d_h` | 单头维度 | `head_dim`（缺省为 `D / H_q`） |
| `I` | 稠密 MLP 中间层维度 | `intermediate_size` |
| `V` | 词表大小 | `vocab_size`（注意即使 `tie_word_embeddings=true`，每步 Decode 仍需完整读取 `V·D` 的 LM Head） |
| `E`、`k`、`I_moe` | MoE 总专家数、每 Token 激活专家数、专家中间维度 | `num_local_experts`/`n_routed_experts`、`num_experts_per_tok`、`moe_intermediate_size` |
| `r_kv`、`d_rope` | MLA 低秩潜在 KV 秩与解耦 RoPE 维度 | `kv_lora_rank`、`qk_rope_head_dim` |
| `N_active`、`W` | 单 Token 激活参数量、常驻显存总参数量 | 稠密模型二者相等；MoE 模型按活跃专家计 `N_active`，按全量专家计 `W` |
| `b_w`、`b_kv`、`b_a` | 权重、KV 缓存、激活值单元素字节数 | 由 `sre/contract.yaml` 精度契约决定 |
| `S`、`ctx`、`B` | Prefill 序列长度、Decode 当前上下文长度、并发批大小 | 由契约负载分布（p50 / p90）决定 |
| `P`、`BW`、`BW_link` | 目标计算精度峰值稠密算力（FLOP/s）、显存带宽（B/s）、卡间单向聚合互联带宽（B/s） | 理论值取自 `assets/hardware.json`，可达值取自微基准实测 |
| `p` | 张量并行（TP）度 | 运行时配置 |

单层参数量（门控 MLP 如 SwiGLU）：
- 注意力层：`D·(H_q·d_h) + 2·D·(H_kv·d_h) + (H_q·d_h)·D`
- 稠密 MLP：`3 · D · I`
- MoE 层：常驻 `E · 3·D·I_moe + D·E`，单 Token 激活 `k · 3·D·I_moe + D·E`（若含共享专家需叠加 `n_shared · 3·D·I_moe`）

## 2. Roofline 模型与单步时间下界

对执行 `F` 次浮点运算、在 HBM 与片上之间搬运 `Q` 字节的算子或步骤：

```text
算术强度：I = F / Q                           (FLOP / Byte)
脊点（Ridge Point）：I* = P / BW              (如 H100 SXM BF16 约为 989 / 3.35 ≈ 295 FLOP/Byte；FP8 翻倍至 ~590)
单算子时间下界：t ≥ max(F / P, Q / BW)
整步时间下界：t_step ≥ max(F_step / P, Q_step / BW, t_comm) + t_fixed
```

- 当 `I < I*` 时受限于显存带宽（Memory-bound），时间下界为 `Q / BW`；当 `I > I*` 时受限于算力（Compute-bound），时间下界为 `F / P`。
- 串行执行的多个算子，其理论总时间下界为**各算子独立下界之和**（大于或等于全局聚合 `max(ΣF/P, ΣQ/BW)`）；仅在通过多流重叠、Programmatic Dependent Launch（PDL）或持久化融合内核隐藏尾延迟时才逼近聚合下界。

## 3. Decode 与 Prefill 分阶段推导

### 3.1 Decode 单步开销（批大小 `B`，上下文 `ctx`）

```text
每 Token KV 字节数：
  MHA / GQA / MQA:  KV_tok = 2 · L · H_kv · d_h · b_kv
  MLA 潜在缓存:      KV_tok = L · (r_kv + d_rope) · b_kv
  滑动窗口 W:        有效上下文取 min(ctx, W)

MoE 批内去重活跃专家数（每层期望）：
  E_unique(B) = E · (1 - (1 - k / E)^B)       (B=1 时读 k 个专家；大 B 时趋近全量 E 个专家)

单步权重读取字节：  Q_w   = N_active_unique(B) · b_w
单步 KV 读取字节：  Q_kv  = B · ctx · KV_tok   (KV 写入 B·KV_tok 占比极小)
单步线性层计算量：  F_lin = 2 · N_active · B
单步注意力计算量：  F_att = 4 · L · H_q · d_h · ctx · B

t_decode(B) ≥ max( (F_lin + F_att) / P , (Q_w + Q_kv) / BW , t_comm ) + t_fixed
```

**临界批大小 `B*`（忽略长上下文 KV 项时，Decode 由访存受限转为算力受限的转折点）**：

```text
B* = (P / BW) · (b_w / 2)
```

需按**实际（存储精度, 计算精度）组合**计算 `B*`：例如 H100 上权重 INT4 存储、反量化至 BF16 计算时，`B* ≈ 295 × 0.25 ≈ 74`，即权重低比特量化在低批大小下收益显著，而在高批大小下会提前进入算力瓶颈。此外，各序列独立读取各自的 KV 缓存，`Q_kv` 无法随批大小 `B` 分摊；长上下文场景在任意批大小下均可能保持 KV 访存受限。

### 3.2 Prefill 阶段开销（输入长度 `S`）

```text
F_prefill = 2 · N_active · S + 2 · L · H_q · d_h · S^2     (因果掩码取全矩阵一半)
t_prefill ≥ F_prefill / P
TTFT ≥ t_prefill + 排队等待耗时 + 首个 Decode 步耗时
```

当 `S` 超过数百 Token 后 Prefill 处于算力受限区；采用 IO 感知注意力内核（FlashAttention 系列）在 Hopper/Blackwell 架构上的合理可达目标为稠密算力峰值的 70%~80%。

## 4. 信息论每 Token 访存下界

在给定质量失真容限 `D` 下，单输出 Token 必须跨显存总线传输的最小字节数为：

```text
Q_token ≥ [ R_w(D) · N_active_unique(B) / (B · E[tokens]) ] + [ ctx · KV_tok(R_kv) ]
```

突破单流朴素带宽墙的物理途径仅有三类（其余内核融合、CUDA Graph、调度优化均属于削减下界之上的工程开销）：
1. **降低编码率 `R`**：权重量化与 KV 量化（必须在 GEMM/GEMV/Attention 内部融合反量化，独立反量化内核会加倍访存）、GQA/MQA 头共享、MLA 低秩潜在压缩、稀疏/窗口注意力。
2. **跨序列分摊 `B`**：连续批处理（Continuous Batching）在受控延迟内增大有效并发批大小。
3. **跨时间步分摊 `E[tokens]`**：投机采样（Speculative Decoding）。设草稿长度 `k`、单步接受率 `α`，单次目标模型验证步期望产出 `E[tokens] = (1 - α^(k+1)) / (1 - α)` 个 Token；有效加速比约为 `E[tokens] / (1 + c·k)`（`c` 为草稿单步相对开销），生效前提为 `B·(k+1) < B*`（验证步仍处于访存受限区）。

## 5. 排队论与 SLO 约束下的最优工作点

由 Little 定律，Decode 吞吐量 `X(B) = B / t_step(B)`，单 Token 生成延迟 `TPOT = t_step(B)`。兼顾显存容量与延迟 SLO 的最优工作批大小 `B_op` 为：

```text
B_max_mem = (HBM_bytes · u - W · b_w - workspace) / (ctx_avg · KV_tok)    (显存可用率 u ≈ 0.90)
B_op      = min( B_max_mem , max { B : t_step(B) ≤ TPOT_SLO } )
```

在线服务存在随机到达排队效应，当系统利用率 `ρ > 0.80~0.85` 时等待延迟按 `ρ / (1 - ρ)` 急剧上升；报告中须分别列出离线满载 SOL 与满足在线 TPOT/TTFT p99 SLO 的受限 SOL。

## 6. 多卡张量并行（TP）通信下界

`p` 卡张量并行将单卡权重访存降至 `1/p`，但每层引入两次 All-Reduce（Attention 输出投影后与 MLP 输出后），单次消息体积为 `B · D · b_a`：

```text
t_allreduce_layer ≈ 2 · [ 2·(p - 1)/p · (B · D · b_a) / BW_link + 2·(p - 1) · α_hop ]
```

小批 Decode 消息体积通常在百 KB 量级，跳间延迟项 `α_hop` 占主导；仅在单卡显存无法容纳模型+目标批 KV 或单卡无法满足延迟 SLO 时才增大 `p`，超出后优先采用数据并行副本扩展总吞吐。

## 7. 标准 SOL 结论陈述格式

每次完成 SOL 推导后，在 `sre/SOL.md` 末尾给出单句定量基线陈述：

> 在 `<契约配置>` 下，`<模型>` 运行于 `<GPU × 数量>`（Decode `B=<B_op>`, `ctx=<ctx>`）受限于 `<显存带宽 | 算力 | 互联延迟>`；理论 SOL 为 `<X>` tok/s，微基准实测可达 SOL 为 `<Y>` tok/s；当前引擎实测 `<Z>` tok/s（达可达 SOL 的 `<Z/Y>%`），当前最大差距项为 `<瓶颈项名称>`。
