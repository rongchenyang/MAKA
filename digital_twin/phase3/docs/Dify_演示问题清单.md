# Dify/MAKA 演示问题清单

> 演示原则：一次一个配对、一次一个误差。复杂长问题容易超时。
> Dify 工作流出现“人工复核”时点击“通过”。

## 1. 已验证、适合现场直接问的问题

这些问题已经在 Dify 中验证过，结果来自 MAKA 后端工具，不是 LLM 编造。

| 问题 | 调用工具 | 当前结果 |
|---|---|---|
| `pair 2+17 的 average 和 std deviation 是多少？` | rb_compute_average / rb_compute_std_dev | average = 0.000227 in，std = 0.000082 in |
| `pair 2+17 的路径跟踪分量 p 是多少？` | rb_compute_pathing_dev | p = 0.001442 in |
| `pair 2+17 的磨损漂移 w_d 是多少？` | rb_compute_wear_drift | w_d = 0.000066 in，b = 0.000009 in/part |
| `pair 2+17 的过程变异 w_eps 是多少？` | rb_compute_process_variability | w_eps = 0.000073 in |

Dify 返回的结果后面通常会带 MAKA 审计链，说明工具调用、证据和评审结果。

## 2. 其他统计类问题

这些问题的工具能力存在，但建议演示前先单独试一次，避免现场超时。

| 问题 | 预期答案 / 说明 |
|---|---|
| `pair 3+18 的 average 和 std deviation 是多少？` | 可由 16 叶片配对数据计算；v14 中 mean = 0.000401 in，std = 0.000220 in |
| `pair 15+30 的 average 和 std deviation 是多少？` | v14 中 mean = 0.000731 in，std = 0.000440 in |
| `pair 2+17 的压力面和吸力面平均偏差分别是多少？` | 可让工具按 delta_pressure / delta_suction 字段计算 |
| `pair 2+17 的 RMS 偏差是多少？` | 可调用 rb_compute_values，aggregate=rms |
| `pair 2+17 位于哪个叶展层和层内位置？` | level 1，position_in_level 1 |

## 3. 误差分解问题

这些对应 v14 的 MAKA 分解结果。Dify 单配对工具查询可以逐项问，但补偿链路涉及 5 个工具时耗时会变长。

| 问题 | v14 后端结果 |
|---|---|
| `pair 2+17 的基线系统项 c 是多少？` | c = -0.001281 in |
| `pair 2+17 在 part 16 的残余系统误差是多少？` | 0.000145 in |
| `pair 2+17 的路径/基线/漂移归因分数是多少？` | phi_p = 0.517，phi_c = 0.459，phi_d = 0.024 |
| `pair 2+17 的漂移斜率 b 和漂移幅值 w_d 是多少？` | b = 0.000009 in/part，w_d = 0.000066 in |
| `pair 12+27 的路径跟踪分量 p 是多少？` | 0.007366 in（当前 15 个配对中最大） |
| `pair 15+30 的磨损漂移 w_d 是多少？` | 0.000655 in（当前 15 个配对中最大） |
| `pair 8+23 在 part 16 的残余系统误差是多少？` | 0.000322 in（当前最大） |

注意：`p` 是 Dify 后端默认 RMVM/FIGURE7 路径场，不是 v14c 的 `path_component_in`。两者数值不同。

## 4. 补偿专题问题

### 4.1 单配对漂移补偿

建议现场问法：

```text
只针对 pair 2+17，按 25° 固定倾角和 target_part=16，计算 drift 补偿的径向和轴向分量。
```

已知结果：

```text
Delta     = -0.000066 in
t_radial  = -0.000060 in
t_axial   = -0.000028 in
Trc       = 0.000060 in
Tlc       = 0.000028 in
```

其他可问的问题：

| 问题 | 预期结果 |
|---|---|
| `pair 5+20 的 drift 补偿向量是多少？` | Δ=-0.000397 in，t_r=-0.000360 in，t_a=-0.000168 in |
| `pair 15+30 的 drift 补偿向量是多少？` | Δ=-0.000655 in，t_r=-0.000593 in，t_a=-0.000277 in |
| `pair 12+27 的 drift 补偿向量是多少？` | Δ=-0.000616 in，t_r=-0.000558 in，t_a=-0.000260 in |
| `pair 15+30 的径向补偿是不是最大？` | 是；当前 15 对中 drift 径向最大约 -0.000593 in |
| `pair 2+17 的 Trc 和 Tlc 是多少？` | Trc=0.000060 in，Tlc=0.000028 in（paper_text 约定） |

### 4.2 补偿来源 / 替代来源

当前 Dify 工作流默认补偿链使用：

```text
source = drift
```

另外，后端还生成了 `source = uncompensated_total` 的更大补偿版本：

| 问题 | 结果 |
|---|---|
| `pair 2+17 如果改用 uncompensated_total，补偿量是多少？` | Δ=0.001293 in，t_r=0.001172 in，t_a=0.000546 in |
| `哪些配对的 uncompensated_total 补偿达到径向上限？` | 11+26、12+27、13+28，径向被截断到 0.005 in |
| `pair 11+26 的 uncompensated_total 补偿是多少？` | Δ=0.005964 in（被截断），t_r=0.005000 in，t_a=0.002520 in |

### 4.3 补偿效果 / 验证问题

| 问题 | 建议回答 |
|---|---|
| `补偿为什么没有降低跟踪误差？` | 当前比较的是 LinuxCNC 的 cmd-fb 路径跟踪误差，不是加工表面误差；drift 只占误差归因约 6%，路径项和基线项约占 94%。 |
| `补偿后跟踪误差有改善吗？` | 没有显著改善。drift 版 Y 约变差 0.61%、Z 约改善 0.52%；total 版 Y 约变差 3.93%、Z 约变差 8.21%。 |
| `补偿后表面误差降低了吗？` | 还没有验证。当前没有把补偿后的轨迹重新进入表面检测模型，不能量化表面误差变化。 |
| `补偿量占误差多少？` | 按误差归因，drift 平均只占约 6.03%；按 LinuxCNC 跟踪误差，当前补偿效果接近 0%。 |
| `为什么 total 补偿更大，跟踪误差反而更大？` | 补偿来源是表面检测的非路径项 s-p，不是伺服动态跟踪误差；补偿量增大后伺服滞后误差并不会被消除。 |

## 5. 知识图谱 / 背景问题

这些问题可以让 Dify 调用知识图谱检索：

```text
Ti-6Al-4V 干切削时切削温度升高的机制是什么？请引用文献依据。
```

```text
刀具磨损的主要机制有哪些？它们会如何影响加工表面偏差？
```

```text
切削力与薄壁叶片加工变形之间的关系是什么？
```

```text
为什么论文要把路径跟踪、让刀、磨损漂移和残余系统误差分开建模？
```

## 6. 不建议现场直接问的问题

这些问题工具上可能能做，但 Dify 前端容易超时或返回不稳定：

```text
把 15 个配对全部做误差分解。
把 15 个配对的补偿全部算出来。
给出所有零件的 average、std、补偿和归因结果。
给我完整的误差分解表。
```

如果要展示全量结果，直接打开：

- `phase3/data/v14_maka_decomposition_15pairs.csv`
- `phase3/data/v14_maka_compensation_15pairs.csv`
- `phase3/data/v16_maka_compensation_total_15pairs.csv`
- `phase3/docs/V14_MAKA_BACKEND_RESULTS.md`

## 7. 建议的现场演示顺序

1. `pair 2+17 的 average 和 std deviation 是多少？`
2. `pair 2+17 的路径跟踪分量 p 是多少？`
3. `pair 2+17 的磨损漂移 w_d 是多少？`
4. `pair 2+17 的过程变异 w_eps 是多少？`
5. 打开 v14 表，展示 15 个配对的完整分解和补偿；
6. 打开 pair→刀位映射和 LinuxCNC 验证结果；
7. 说明已完成补偿执行链验证，表面误差复验尚未完成。
