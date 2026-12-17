# 论文制造流程与阶段一数据目标

参考论文：*Physics-Grounded Multi-Agent Architecture for Traceable, Risk-Aware Human–AI Decision Support in Manufacturing*（MAKA，arXiv:2605.04003，实验 4.1 节）。

## 论文中的 10 道工序

论文使用 **4 轴 Trak VMC10si** 加工 Ti-6Al-4V 转子叶片。原始毛坯为直径 **1 1/4 in** 的钛棒，叶片长度 **3 in**。

| 工序 | 名称 | 论文刀具 |
|---|---|---|
| 1 | Tip Engage（叶尖切入） | T1，1/2 in 四刃球头刀 |
| 2 | Top Half Rough（上半粗加工） | T1 |
| 3 | Top Half Semi Finish（上半半精加工） | T1 |
| 4 | Bottom Half Rough（下半粗加工） | T1 |
| 5 | Bottom Half Semi Finish（下半半精加工） | T1 |
| 6 | Platform Outer Rough（平台外侧粗加工） | T1 |
| 7 | Platform Outer Finish（平台外侧精加工） | T2，1/4 in 六刃 undercutting 刀 |
| 8 | Platform Top Finish（平台顶面精加工） | T2 |
| 9 | Blade Finish（叶片精加工） | T2 |
| 10 | Tip Finish（叶尖精加工） | T2 |

论文还说明：从 10 道工序中选中了 4 个 test cuts 做刀具使用和刀路的调整，但正文没有给出这 4 个 test cuts 的完整路径或 NX CAM 工程。论文中的两个转速/进给参数组为：

- SFM 60：`917 rpm`、`22.8 ipm`；
- SFM 240：`3667 rpm`、`15.4 ipm`。

## 当前重建程序的定位

当前程序：

```text
output/rotor37_paper10ops_reconstruction.ngc
```

使用当前 **Rotor37 单截面母型 + 论文 3 in/1 1/4 in 毛坯约束** 生成的叶片，按照论文 10 道工序名称、T1/T2 分工和 25° 刀具倾角生成。它不是原始 CCAT 的 NX CAM 程序，也不包含原始毛坯去除过程；它是阶段一可运行的**10 工序运动学重建**。

当前近似约定：

- Operation 2/3 的 “Top Half” 对应压力面，Operation 4/5 对应吸力面；
- 粗加工留量 `0.040 in`，半精加工留量 `0.015 in`；
- T1 使用 `917 rpm / 22.8 ipm`，T2 使用 `3667 rpm / 15.4 ipm`；
- 平台外侧路径和平台顶面路径采用简化矩形/栅格；
- T1/T2 在工具表中的 Z 长度偏置暂时为 0，真实加工前需要按实际刀具和对刀结果设置。

## 论文最终使用的数据

论文最终并不是只保存运行截图，而是把制造过程、检测和仿真数据组织成以下证据链：

1. **制造与检测数据**：16 个叶片，GOM ATOS ScanBox 表面扫描，检测数据与名义 CAD 配准；
2. **30 个检测点**：分布在叶片表面，按压力面/吸力面配对，论文使用类似 `i + (i+15)` 的 pair-key；
3. **路径跟踪偏差场**：虚拟加工执行轨迹与名义 G-code 轨迹的差；
4. **切削力/变形场**：ThirdWave 仿真得到压力面和吸力面的让刀/挠曲；
5. **漂移/磨损代理**：16 个叶片序列中固定检测点上的系统性偏差演化；
6. **过程变异/残差**：用于稳定性评估和补偿边界。

## LinuxCNC 在数字孪生中的角色

在本项目中，LinuxCNC 替代论文中的 **Siemens Run MyVirtual Machine / 虚拟加工** 这一部分，提供：

- 每道工序的**指令轨迹**；
- 每道工序的**实际反馈轨迹**；
- 指令与反馈的逐时刻差值；
- 刀具号、刀具更换、转速、进给、G-code 行号；
- 多叶片重复运行时的轨迹数据。

建议的采样表头：

```text
part_id, op_id, tool_id, line, time_s,
X_cmd, Y_cmd, Z_cmd, A_cmd,
X_fb, Y_fb, Z_fb, A_fb
```

后续可增加：

```text
eX, eY, eZ, eA, feed, spindle, motion_type
```

其中：

- 位置单位为 inch，A 轴单位为 degree；
- `cmd` 为 G-code/运动控制器指令；
- `fb` 为 LinuxCNC 关节/伺服反馈；
- `e = cmd - fb` 是路径跟踪误差的原始量；
- 需要映射到检测点时，再按名义几何和 30 个检测点坐标进行配对。

## 不能从 LinuxCNC 单独得到的数据

- 压力面/吸力面检测偏差：需要扫描仪或检查测量数据；
- 切削力造成的让刀和挠曲：需要 ThirdWave/有限元/切削力模型；
- 刀具磨损：需要跨叶片序列的检测漂移或独立磨损模型；
- 30 个检测点的真实坐标：论文未公开原始 NX/CAD/检测点坐标，当前只能用重建几何和替代检测点；
- 原始四组 test cuts 的具体刀路：论文未给出完整 CAM 工程。

## GOM ATOS 的替代方案

后续用 **Open3D** 替代论文中的 GOM ATOS ScanBox 检测数据：用当前叶片 STEP/FCStd 生成名义网格或点云，在压力面/吸力面采样 30 个配对检测点，再用 Open3D 合成扫描点云和检测偏差场。该数据与 LinuxCNC 采集的路径跟踪数据分开保存，最后再与路径偏差、变形和磨损分量对齐。

## 下一步

1. 运行 `rotor37_paper10ops_reconstruction.ngc`，验证 T1→T2 换刀和 10 道工序序列；
2. 在 LinuxCNC 中记录 `X/Y/Z/A` 的指令反馈对；
3. 引入带惯性/跟随误差的伺服模型，得到非零的路径跟踪偏差；
4. 建立 16 个叶片/运行序列的配对数据集；
5. 与 30 个检查点和检测偏差/变形场对齐，进入 MAKA 误差分解。
