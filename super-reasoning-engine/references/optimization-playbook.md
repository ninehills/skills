# 大模型推理优化手段目录与防坑指南

所有候选优化必须明确标注其作用类别：
- **下界削减型（Floor-lowering）**：改变物理访存或算力分摊方程中的项（量化降低比特率、批处理跨序列分摊、投机采样跨时间步分摊、架构级 KV 压缩）。
- **开销消除型（Overhead-removing）**：消除物理下界之上的软件与调度损耗（图捕获、消除主机同步、算子融合、提升单算子带宽利用率）。

始终按差距瀑布图（`sre/waterfall.md`）中**单位工程风险期望收益最大**的顺序选型。

## 1. 主机与启动开销消除（开销消除型）

| 优化手段 | 实施要点 | 剖析验证信号 | 常见陷阱 |
| --- | --- | --- | --- |
| Decode 阶段 CUDA / HIP Graph | 按批大小分桶（Bucket）捕获静态缓冲区执行图，通过原地缓冲更新或分桶填充复用 | `nsys` 时间线每步仅单次 Graph Launch，算子间无微秒级主机发射空隙 | 图内包含动态显存分配；为每个精确 `B` 建图导致显存爆炸；隐藏主机同步打断捕获 |
| 消除热路径隐式同步 | 移除推理循环内的 `.item()`、`.cpu()`、设备张量布尔索引及 `torch.nonzero` | `nsys` 中单步内无 `cudaStreamSynchronize` 或 D2H 阻塞拷贝 | 仅将同步调用转移到子函数而未彻底移除 |
| 异步双缓冲调度 | GPU 执行第 `n` 步时 CPU 并发准备第 `n+1` 步元数据与页表（锁页内存环形缓冲） | GPU 步间空闲率 `< 3%` | 页表或槽位状态发生读写竞态 |
| Programmatic Dependent Launch / 持久化内核 | Hopper+ 架构下前序内核尾声提前触发后序内核序言，或多层融合进单持久内核 | 波次尾延迟空隙显著收缩 | 工程复杂度极高，仅在常规图捕获与算子融合耗尽后考虑 |

## 2. 批处理与调度分摊（下界削减型）

| 优化手段 | 实施要点 | 常见陷阱 |
| --- | --- | --- |
| 连续批处理（Continuous Batching） | 按步动态准入新请求并回收已完成序列槽位 | Prefill 抢占导致在线 Decode TPOT 超标 |
| 分页 KV 缓存（Paged KV） | 块大小 16–64 Token，消除外部碎片以抬升 `B_max_mem` | 块过小导致 Attention 收集寻址开销上升；块过大导致内部碎片 |
| 分块预填充（Chunked Prefill） | 将长输入切分为定长块与 Decode 步混合调度，提高算术强度 | 单块 Token 数过大直接击穿在线 TPOT p99 SLO |
| 前缀缓存（Prefix Caching） | 共享系统提示词或多轮历史 KV 块 | 引用计数与驱逐边界错误引发静默精度污染 |

## 3. 访存字节压缩（下界削减型，须符合精度契约）

| 优化手段 | 实施要点 | 剖析验证信号 | 常见陷阱 |
| --- | --- | --- | --- |
| FP8 权重与计算（E4M3 按通道/按块缩放） | Hopper / Blackwell / MI300 原生 Tensor Core 直算 | 契约 KL/任务精度达标；瘦长 GEMM 实测有效带宽提升 | 采用全张量单一缩放因子导致精度崩塌；将反量化写成独立内核 |
| INT4 / FP4 权重量化（融合反量化） | 适用于小批大小访存受限区（`B < B*`），反量化必须在 GEMM/GEMV 寄存器内完成 | 小批吞吐显著提升；大 `B` 处注意提前进入算力受限区 | 独立反量化通道使显存流量翻倍；在大批大小下反比原生 FP8/BF16 更慢 |
| KV 缓存量化（FP8 / INT8 / INT4） | 按头或按 Token 动态缩放，直接削减长上下文主导项 `Q_kv` | 长上下文困惑度/检索精度不退化 | Prefill 与 Decode 缩放路径不一致；未与 FlashDecoding 融合 |
| 预重排内存布局（Pre-swizzled Layout） | KV 按 GQA 头组连续排布，权重加载时预先按 Tensor Core Tile 重排 | `ncu` 内存事务合并度与 L2 命中率提升 | 在每次前向传播中执行运行时 `transpose().contiguous()` |

## 4. 算子融合（开销消除型）

每次融合可省去一次中间激活的 HBM 往返读写（约 `2 · B · D · b_a` 字节）及一次内核启动，按常规收益排序：
1. 残差相加 + RMSNorm + QKV 投影输入准备；
2. QKV 投影尾声融合 RoPE 旋转位置编码与分页 KV 缓存写入；
3. Gate/Up 投影尾声融合 SwiGLU / GeGLU 激活函数；
4. Attention 输出投影 / MLP Down 投影尾声融合残差相加（TP 场景下进一步与 All-Reduce 融合）；
5. LM Head 与 Argmax / Top-k / Top-p 采样融合（避免在显存中物化或向主机拷贝 `B × V` 的完整 FP32 Logits）。

## 5. 核心矩阵与注意力内核调优（开销消除型）

- **瘦长矩阵乘（Skinny GEMM / GEMV）**：Decode 阶段小 `B` 下普通分块无法填满全部 SM，需采用 Split-K 或 Stream-K 提升并行度并配合 128-bit 向量化加载，目标达到实测 HBM 带宽的 85%–90%；`B ≤ 16` 时专用 GEMV 往往优于通用 GEMM。
- **Decode 注意力**：当 `B × H_kv` 较小时必须使用 FlashDecoding（沿上下文序列维度切分 KV 并规约局部 Softmax 统计量），且在 GQA 组内共享加载同一 KV 头。
- **MoE 路由与分组矩阵乘**：将 Token 排序重排（Permute/Unpermute）与 Grouped GEMM 融合，监控热门专家负载倾斜造成的长尾。
- **调优铁律**：先对标当前平台最优成熟算子库（cuBLASLt、CUTLASS、FlashInfer、FlashAttention-3、自动调优 Triton）；禁止在未测明现有库算子距其自身算子级 Roofline 存在显著差距前盲目手写底层内核。

## 6. 投机采样与多卡通信优化

- **投机采样**：草稿模型、EAGLE/Medusa 头或 Prompt N-gram 查找均须在**契约真实负载**上实测接受率 `α`（禁止用玩具短句外推），默认采用无损拒绝采样；当并发批大小升高使 `B·(k+1)` 越过临界批 `B*` 时需动态关闭投机分支。
- **小消息集合通信**：NVLink 环境下 `< 1 MB` 的 Decode All-Reduce 优先采用定制 One-shot / Two-shot 低延迟通信内核并与残差归一化融合；严禁在延迟敏感场景跨无 NVLink 的慢速 PCIe 链路强开高阶张量并行。
