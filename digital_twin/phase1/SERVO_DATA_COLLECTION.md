# 阶段二：伺服滞后模型与路径数据采集

## v0：10 Hz 一阶模型（保留作对照）

理想基线使用：

```text
motor-pos-cmd => motor-pos-fb
```

这样反馈等于指令，路径跟踪误差约为 0，只能用于运动学验证。

最初的伺服模式使用 `hallib/core_sim_servo.hal`：

- 四个轴分别经过一个 10 Hz 一阶低通；
- 低通输出作为 `joint.N.motor-pos-fb`；
- 指令位置和反馈位置同时送入 `sampler`；
- 采样数据还包含当前 G-code 行号。

因为是 10 Hz 单极点，1 ms 伺服周期下的增益为：

```text
gain = 1 - exp(-2*pi*10*0.001) = 0.0609
```

该模型会产生真实的“指令-反馈”滞后，但仍然是仿真误差，不是实际机床测量误差。

## v2 二阶轴独立模型

当前推荐版本已切换到：

```text
hallib/core_sim_servo_v2.hal
```

它使用四个独立的二阶 Butterworth 低通（`biquad`，`Q=0.7071`）：

| 轴 | 转折频率 f0 | Q |
|---|---:|---:|
| X | 20 Hz | 0.7071 |
| Y | 22 Hz | 0.7071 |
| Z | 30 Hz | 0.7071 |
| A | 15 Hz | 0.7071 |

这些数值是 LinuxCNC 代理模型的可审计场景参数，不是 Trak VMC10si 的实测参数；论文使用 Siemens Run MyVirtual Machine，但没有公开其内部参数。

与 v0 相比，v2 的区别是：

- 从一阶响应升级为二阶响应；
- X/Y/Z/A 使用不同带宽，而不是四轴共用 10 Hz；
- 保留指令/反馈/程序行号采样接口；
- 仍使用当前运动控制器的速度/加速度限制，不额外引入真实摩擦、反向间隙或编码器量化。

## 10 Hz 一阶模型的定位

这个 10 Hz 一阶低通模型只是 **v0 链路验证模型**，用于确认：

- 伺服滞后能够产生非零路径跟踪误差；
- `sampler`、`halsampler` 能连续记录四轴指令/反馈；
- 程序行号能够把数据回接到 10 道工序。

它不是论文的原始虚拟加工模型。论文使用的是 **Siemens Run MyVirtual Machine**，通过比较预测执行刀具运动与名义 G-code 轨迹得到路径跟踪偏差场；论文没有公开该虚拟机床的内部伺服参数、带宽或控制器模型。因此当前结果只能作为阶段二代理数据，不能当成 Trak VMC10si 的实测/虚拟机床标定结果。

后续如果要提高物理可信度，需要把一阶滞后升级为更完整的伺服模型，例如：

- 二阶位置响应（自然频率、阻尼比）；
- 各轴独立的速度/加速度/急动度限制；
- 控制器采样周期和插补延迟；
- 静态摩擦、反向间隙、编码器分辨率；
- 刀具长度/半径偏移及 Tool Wear 演化。

论文的完整误差链还包括 ThirdWave 切削力/让刀仿真、GOM ATOS 扫描检测，以及 16 个叶片序列中的磨损漂移；这些不应混入伺服滞后模型，而应作为独立误差源再加进来。

## 切换到伺服模式

在虚拟机中复制更新后的两个文件：

```bash
cp "$HOME/桌面/MAKA-Shared/sim_axis_for_edit/axis.ini" \
   "$HOME/linuxcnc/configs/sim.axis/axis.ini"
cp "$HOME/桌面/MAKA-Shared/sim_axis_for_edit/hallib/core_sim_servo_v2.hal" \
   "$HOME/linuxcnc/configs/sim.axis/hallib/core_sim_servo_v2.hal"
cp "$HOME/桌面/MAKA-Shared/sim_axis_for_edit/hallib/sim_spindle_encoder_servo.hal" \
   "$HOME/linuxcnc/configs/sim.axis/hallib/sim_spindle_encoder_servo.hal"
cp "$HOME/桌面/MAKA-Shared/sim_axis_for_edit/hallib/core_sim.hal" \
   "$HOME/linuxcnc/configs/sim.axis/hallib/core_sim.hal"
```

确认 `axis.ini` 中的 HAL 行是：

```ini
HALFILE = ./hallib/core_sim_servo_v2.hal
```

`sim_spindle_encoder_servo.hal` 使用 `core_sim_servo_v2.hal` 中已经加载的 `lowpass` 组件，不能再次单独 `loadrt lowpass`，否则会出现 `lowpass: already exists`。

`core_sim.hal` 仍然保留；如果要回到理想基线，把 `HALFILE` 改回 `./hallib/core_sim.hal` 即可。

## 采集步骤

1. 启动 LinuxCNC。
2. 在另一个终端启动采样器：

```bash
mkdir -p "$HOME/桌面/MAKA-Shared/phase2_servo"
halsampler -t "$HOME/桌面/MAKA-Shared/phase2_servo/servo_10op_path.csv"
```

3. 回到 LinuxCNC，上电、回零、打开：

```text
/home/rcy/桌面/MAKA-Shared/rotor37_paper10ops_reconstruction.ngc
```

4. 按 `F4` 并运行，完成 T1/T2 换刀和 10 道工序。
5. 程序到达 `M30` 后，回到采样终端按 `Ctrl+C` 结束 `halsampler`。

采样器在程序未运行时也会写入空闲样本；后处理时保留 `program_line > 0` 的数据即可。

## 采样文件列

`halsampler -t` 输出第一列为样本号，后面依次是：

```text
sample, X_cmd, Y_cmd, Z_cmd, A_cmd,
        X_fb,  Y_fb,  Z_fb,  A_fb,
        program_line
```

对应关系：

| 列 | 内容 | 单位 |
|---|---|---|
| 0 | 样本号 | - |
| 1 | X 指令位置 | inch |
| 2 | Y 指令位置 | inch |
| 3 | Z 指令位置 | inch |
| 4 | A 指令位置 | degree |
| 5 | X 反馈位置 | inch |
| 6 | Y 反馈位置 | inch |
| 7 | Z 反馈位置 | inch |
| 8 | A 反馈位置 | degree |
| 9 | 当前 G-code 行号 | - |

后续分析时应计算：

```text
eX = X_cmd - X_fb
eY = Y_cmd - Y_fb
eZ = Z_cmd - Z_fb
eA = A_cmd - A_fb
```

按 `program_line` 对齐 G-code，再按目标检测点或操作号计算路径跟踪误差场。

## 实时延迟

当前 VMware 环境仍可能出现：

```text
Unexpected realtime delay on task 0 with period 1000000
```

这会导致采样抖动或数据丢失。先运行 Latency Test，尽量降低宿主机负载；如果仍存在，可把 `[EMCMOT] SERVO_PERIOD` 从 `1000000` 调整到 `5000000` 或 `10000000`，但这会改变采样周期，需要在数据中记录。

## 后续 Open3D 检测数据

论文使用 GOM ATOS ScanBox 采集 16 个叶片的表面偏差，并在 30 个检测点上配对压力面/吸力面。后续用 Open3D 替代 GOM ATOS 的计划是：

- 用当前叶片 STEP/FCStd 生成名义网格或点云；
- 在名义几何上采样 30 个检测点，并按压力面/吸力面配对；
- 用 Open3D 生成扫描/检测偏差场；
- 导出与论文对应格式的检测点 CSV；
- 将检测偏差与 LinuxCNC 的路径跟踪偏差分开保存，避免把仿真轨迹误差和扫描几何偏差混在一起。
