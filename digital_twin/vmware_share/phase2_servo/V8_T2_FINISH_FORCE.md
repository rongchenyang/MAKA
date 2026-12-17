# T2 精加工合成切削力与 CalculiX 让刀场

## 目标

论文没有公开 ThirdWave 内部材料/接触/网格参数，也没有公开 T2 精加工的轴向/径向切深。因此这里使用：

```text
公开 Ti-6Al-4V Kienzle 系数
+ 论文给出的 T2 刀具与转速/进给
+ 明确声明的精加工 ap/ae 假设
= 可复现的合成切削力
```

## 论文已知参数

```text
T2：1/4 in、6 刃、undercutting 端铣刀
转速：3667 rpm
进给：15.4 ipm
```

每齿进给：

```text
fz = 15.4 / (3667 × 6)
   = 0.000700 in/tooth
   = 0.01778 mm/tooth
```

## 公开材料系数

使用文献尺度的 Ti-6Al-4V Kienzle 系数：

```text
kc1.1 = 1370 N/mm²
mc    = 0.22
kc(h) = kc1.1 × h^(-mc)
```

这些是公开文献尺度值，不是本机床/本刀具的实测标定值。

## 精加工 ap/ae 假设

```text
假设径向切深 ae = 0.20 mm
假设轴向切深 ap = 0.20 mm
```

刀具半径：

```text
R = 3.175 mm
```

径向接触角：

```text
phi = acos(1 - ae/R) ≈ 20.45°
```

最大切屑厚度：

```text
h_max = fz × sin(phi)
      = 0.006210 mm
```

Kienzle 比切削力：

```text
kc = 1370 × 0.006210^(-0.22)
   ≈ 4190 N/mm²
```

取单齿有效切削、峰值切屑厚度：

```text
Ft = kc × ap × h_max
   ≈ 5.20 N
```

法向分力采用工程近似：

```text
Fn ≈ 0.5 × Ft ≈ 2.60 N
```

## 载荷工况

```text
载荷点：point 8，pressure，span_u=0.5，chord_fraction=0.5
载荷：2.602 N，压力面法向
```

注：该载荷是合成 Kienzle 代理，不是 ThirdWave 或实测切削力。

## 得到的 CalculiX 结果

从 15 N 局部法向载荷结果按线性比例缩放：

```text
F_ratio = 2.602 / 15
```

输出：

```text
v8_fea_30point_midspan_T2finish.csv
```

最大位移：

```text
约 0.2695 mm
约 0.0106 in
```

最大点仍为 point 28，suction，span_u=0.9，chord_fraction=0.2。

这个量级与论文中约 10⁻² in 的偏差尺度接近，但这只是量级一致性，不是论文级验证。

## 限制

- T2 的 ap/ae 是假设值，论文未公开；
- 法向力系数 0.5×Ft 是工程假设；
- 只施加了法向分量，未施加切向分量；
- 30×30 柔度矩阵已经建立，真正的空间让刀场应使用合适的 30 点载荷向量；
- 当前 2.6 N 结果仍是叶中单个接触点的代表工况，不是完整 30 点工艺场。
