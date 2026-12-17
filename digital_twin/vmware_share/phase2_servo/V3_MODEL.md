# v3 虚拟机床模型

## 架构

v3 不再把 PID、摩擦、反向间隙和轴几何误差硬塞进 LinuxCNC 的反馈环，而是采用和论文中 Siemens Run MyVirtual Machine 类似的分层方式：

```text
LinuxCNC：产生指令轨迹
        ↓
v3 virtual machine：
  PID 位置控制
  + 二阶电机/负载对象
  + 库仑/粘性摩擦
  + 反向间隙
  + 轴几何误差表
        ↓
模拟执行轨迹、路径误差和分量误差
```

LinuxCNC 仍然负责运动规划、G-code 解释、回零、A 轴补偿、换刀和指令采样；v3 只接收 LinuxCNC 的指令轨迹，不改变 LinuxCNC 的实时反馈。

## 输入、输出

输入：

```text
servo_10op_v2_path.csv
```

参数：

```text
v3_params.json
```

输出：

```text
v3_actual_path.csv
v3_error_summary.csv
```

`v3_actual_path.csv` 中每一行包含：

```text
sample, time_s, program_line,
X/Y/Z/A 的 cmd、servo、load、actual、err
```

## 参数说明

### PID + 二阶对象

每个轴使用离散 PID 位置控制：

```text
u = Kp*e + Ki*∫e dt + Kd*de/dt
```

对象是归一化的二阶质量-阻尼模型，PID 增益由目标自然频率 `f0` 和阻尼比 `zeta` 计算：

```text
Kp = (2*pi*f0)^2
Kd = 2*zeta*(2*pi*f0)
Ki = ki_factor*(2*pi*f0)^3
```

### 摩擦

```text
friction = fc*tanh(v/vs) + fv*v
```

### 反向间隙

在伺服位置和负载位置之间使用 deadband/hysteresis operator，宽度为 `backlash`。

### 几何误差

使用简化的轴几何误差表：

```text
Xg = (1+sx)X + kxy Y + kxz Z + qx X² + cx
Yg = (1+sy)Y + kyx X + kyz Z + qy Y² + cy
Zg = (1+sz)Z + kzx X + kzy Y + qz Z² + cz
Ag = (1+sa)A + cyclic*sin(A) + ca
```

## 参数来源

当前 `v3_params.json` 明确标记为：

```text
parameter_source = synthetic_uncalibrated
```

所有增益、摩擦、间隙和几何误差数值都是用于链路验证的合成参数，**不是 Trak VMC10si 的实测标定值**。论文没有公开 Run MyVirtual Machine 的内部参数。

## 运行

在 LinuxCNC 虚拟机中：

```bash
cd "$HOME/桌面/MAKA-Shared/phase2_servo"
python3 v3_virtual_machine.py
```

当前输入文件是 v2 采样数据，它的 G54 偏移已写入 `v3_params.json`。如果以后处理 G54 已清零的新采样文件，应把 `work_offset` 改成 0。

## 结果

当前原型结果：

| 轴 | 伺服+摩擦 RMS | 反向间隙 RMS | 几何误差 RMS | 总误差 RMS |
|---|---:|---:|---:|---:|
| X | 0.001625 in | 0.000238 in | 0.000050 in | 0.001582 in |
| Y | 0.000319 in | 0.000163 in | 0.000025 in | 0.000327 in |
| Z | 0.000732 in | 0.000143 in | 0.000028 in | 0.000715 in |
| A | 0.018143° | 0.002429° | 0.002052° | 0.017877° |

这些结果仍然只是合成模型的量级，不代表实际机床精度。

上述汇总包含 G0 快速移动。如果只统计 G1 进给段：

| 轴 | v3 G1 总误差 RMS | v3 G1 最大绝对值 |
|---|---:|---:|
| X | 0.000248 in | 0.006366 in |
| Y | 0.000167 in | 0.005284 in |
| Z | 0.000150 in | 0.002662 in |
| A | 0.003343° | 0.130602° |

v3 的 G1 误差比 v2 小，是因为 v2 是开环位置滤波，而 v3 使用了带位置反馈的 PID/plant；v2 和 v3 不是同一结构的模型，不能只按“谁误差更大”判断谁更接近论文。
