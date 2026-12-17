# 阶段一：论文尺寸叶片基线（Rotor 37 单截面母型）

本目录已清理为当前有效版本。论文没有公开原始 CCAT 的 STEP/NX CAM/G-code/30 个检测点坐标，因此这里使用的是 **NASA Rotor 37 单截面母型 + 论文尺寸** 的重建几何，不能称为原始论文叶片。

## 当前有效几何

```text
output/rotor37_paper3in_single_section_bspline.step
output/rotor37_paper3in_single_section_bspline.FCStd
```

当前几何参数：

- 叶展：3 in（76.2 mm）
- 根弦：1.0 in（25.4 mm）
- 尖弦：0.6 in（15.24 mm）
- 扭转：15° → 5°
- 叶型：Rotor 37 50% 叶展处的 B-spline 截面
- 叶根平台：1.1 in × 0.55 in × 0.4 in
- 当前构造结果：`solids: 1`、`valid: True`

**几何说明：**这是从 Rotor 37 取一个截面重建的干净叶片，不是完整的 Rotor 37 三维转子。它去掉了 Rotor 37 的强后掠、强倾斜和完整展向截面变化；这是满足论文 3 in 叶展和 1 1/4 in 毛坯尺寸所必须的取舍。

## 当前保留的脚本

| 文件 | 作用 |
|---|---|
| `freecad_build_r37_single_section_bspline.FCMacro` | 从已缩放的 Rotor 37 提取 50% 叶展 B-spline 截面，生成 3 in / 1.0 in—0.6 in 的论文尺寸叶片，并添加根部平台 |
| `freecad_export_paper_midspan.FCMacro` | 导出当前有效叶片 50% 叶展截面，供下一步四轴 G-code 使用 |
| `make_blade_finish_gcode_rotor37.py` | 用导出的中截面生成匹配当前几何的四轴 Blade Finish 验证 G-code |
| `make_paper10_gcode.py` | 按论文 10 道工序、T1/T2 分工和 25° 刀具倾角生成运动学重建 G-code |
| `PAPER_WORKFLOW.md` | 论文 10 工序、刀具、检测数据与 LinuxCNC 采集目标说明 |
| `SERVO_DATA_COLLECTION.md` | 阶段二伺服滞后模型、`halsampler` 采集步骤和采样列定义 |

## 当前四轴 G-code

已生成：

```text
output/blade_finish_rotor37.ngc
```

它包含 6 条刀路：上/下表面各 3 条（20%、50%、80% 弦向），X 方向覆盖
0.10–2.95 in，A 轴随叶展扭转反向补偿，刀具 25° 姿态以刀具中心偏移近似。
这是运动学验证程序，不是生产 CAM 程序。

已经生成论文工序顺序的 10 工序运动学重建程序：

```text
output/rotor37_paper10ops_reconstruction.ngc
```

它包含论文的 10 道工序名称和 T1/T2 换刀：T1 用于工序 1–6，T2 用于工序 7–10。当前仍是 Rotor37 单截面母型上的重建路径，不是原始 CCAT/NX CAM 程序。详细的工序、刀具、参数和最终采集数据说明见 `PAPER_WORKFLOW.md`。

理想 10 工序程序已经运行到 `M30`。阶段二当前推荐使用二阶轴独立伺服模型：

```text
hallib/core_sim_servo_v2.hal
```

它用轴独立的二阶 Butterworth 低通模拟指令滞后（X/Y/Z/A 分别为 20/22/30/15 Hz），并用 `sampler` 记录 X/Y/Z/A 的指令、反馈和 G-code 行号。v0 的 10 Hz 一阶模型保留作对照。采样和切换步骤见 `SERVO_DATA_COLLECTION.md`。

运行前请确认 LinuxCNC 已经创建 **XYZA、Inch、Simulation** 配置。

**最终目标仍是有换刀的。** 论文使用两把刀：粗/半精为 4 刃 1/2 in 球头刀，精加工为 6 刃 1/4 in undercutting end mill。当前 Blade Finish 单刀验证程序暂不加 `T1 M6`，是为了首次运动验证减少变量；完成轴运动验证后，会加入 T1/T2 工具表和 `T1 M6`/`T2 M6`，再扩展到多工序十道工序程序。

旧的 NACA 原型、整片 Rotor 37 缩放、多截面放样、无效中间几何和旧 G-code 已删除。

## 源数据

下载的 LAVA Rotor 37 项目保留在：

```text
LAVA_ NASA Rotor 37/rotor37-master/
```

其中 `cad/cad.step` 是原始 Rotor 37 叶片 CAD。该 CAD 文件存在单位比例问题：数值按毫米写入但 STEP 声明为米，因此需要在 FreeCAD 中缩放 0.001 后使用。

## 下一步

### 已完成：导出中截面坐标

在当前有效的 `Rotor37PaperBSpline` 文档中运行：

```python
exec(open(r"D:\桌面\MAKA\digital_twin\phase1\freecad_export_paper_midspan.FCMacro", encoding="utf-8").read())
```

输出：

```text
output/paper_blade_midspan_section.csv
```

这一步已经完成；新的四轴 Blade Finish G-code 已生成在 `output/` 中。

### 现在：在 LinuxCNC 中运行四轴程序

当前已有 LinuxCNC 虚拟机。先确认配置向导创建的是：

```text
Machine Units: Inch
Axis Configuration: XYZA
Simulation
```

然后把 Windows 上的以下文件复制到 LinuxCNC 虚拟机：

```text
D:\桌面\MAKA\digital_twin\phase1\output\blade_finish_rotor37.ngc
```

在 LinuxCNC 的 Axis 界面中：

1. `File → Open` 打开 `blade_finish_rotor37.ngc`；
2. `Machine → Power On`；
3. `Machine → Home All`；
4. 切到 `Auto` 模式；
5. 点击 `Run`；
6. 当前单刀验证程序已去掉 `T1 M6`，不需要换刀确认；刀具半径偏移已写入坐标。最终多工序版本会恢复换刀指令。
7. 10 工序重建程序已经恢复 `T1 M6` 和 `T2 M6`，运行前确认工具表 T1=1/2 in、T2=1/4 in。

运行时观察 X/Y/Z/A 是否全部运动，尤其注意 A 轴是否随叶展扭转变化。当前 G-code 是运动学验证程序，不会进入真实切削。

### 后续：准备 LinuxCNC 虚拟机（如尚未安装）

建议直接使用 LinuxCNC 官方 Live/Install ISO：

<https://linuxcnc.org/downloads/>

在 VMware Workstation 16 Player 中新建虚拟机：

- 类型：Linux / Debian 12 64-bit
- 内存：至少 4 GB，建议 8 GB
- CPU：2 核以上
- 磁盘：40 GB 以上
- 网络：NAT
- 启动盘：LinuxCNC ISO

安装到虚拟机磁盘后启动 LinuxCNC，配置向导选择：

- Machine Name：`paper_blade`
- Machine Units：`Inch`
- Axis Configuration：`XYZA`（4-axis mill）
- Simulation 配置

CentOS 7 继续保留即可，不作为 LinuxCNC 主环境。

## 阶段一验收

- [x] Rotor 37 单截面母型几何已生成
- [x] 当前实体 `solids: 1`、`valid: True`
- [x] 导出 50% 叶展截面坐标
- [x] 重写匹配当前几何的四轴 G-code
- [x] T1/T2 工具表和换刀测试
- [x] 生成论文 10 工序运动学重建 G-code
- [ ] LinuxCNC 成功加载并运行四轴程序
- [ ] X/Y/Z/A 四轴实际运动并导出日志
- [ ] LinuxCNC 运行完整 10 工序并完成换刀
- [ ] 伺服滞后模型和路径跟踪数据采集
- [ ] 记录几何来源：`NASA Rotor 37 (single mid-span section, paper envelope)`
