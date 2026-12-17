# T2 精加工 FEA 让刀场（柔度矩阵应用）

## 输入

```text
柔度矩阵：v7_fea_compliance_30x30_normal.csv
T2 代表法向力：Fn = 2.602 N
```

`v7` 的每一列是某个检测点施加 1 N 法向力时，30 个检测点的法向位移响应，单位 mm/N。

## 输出字段

`v9_fea_T2finish_deflection_30points.csv` 包含：

| 字段 | 含义 |
|---|---|
| `u_normal_local_mm` | 每个点自身施加 2.602 N 时的法向位移 |
| `u_normal_midspan_P50_mm` | 载荷作用在叶中压力面 point 8 时，30 个点的响应 |
| `u_normal_full_envelope_mm` | 30 个接触位置依次加载时，每点法向位移的包络 |
| `u_normal_pressure_f0.2_mm` 等 | 六个 Blade Finish pass 各自的包络 |

## 结果

```text
local max:        0.8915 mm at point 28
midspan P50 max:  0.2667 mm at point 28
full envelope max:0.8915 mm at point 28
```

六个 pass 的包络最大值都在约 0.86–0.89 mm 的叶尖区域，因为每个 pass 都包含叶尖附近的接触点。

## 解释

- `local` 和 `full envelope` 偏保守：它们包含叶尖单点接触工况；
- `midspan P50` 是一个物理一致的单一接触工况，且最大约 0.0105 in，量级上接近论文的 10^-2 in；
- `full envelope` 不是单一时间点，而是多个接触位置响应的包络，不能当作一个瞬时状态。

## 下一步

需要决定写入 v4 的 `deflection_component_in` 使用哪个 FEA 表示：
1. 推荐：`u_normal_midspan_P50_mm`，作为单点 T2 精加工代表工况；
2. 保守：`u_normal_full_envelope_mm`；
3. 后续可进一步计算切向力分量以及 30 点完整力分布。
