# LinuxCNC 阶段一运行文件

本目录是给 LinuxCNC 虚拟机使用的共享文件。

## 需要运行的文件

```text
blade_finish_rotor37.ngc
```

这是阶段一的四轴 Blade Finish 运动学验证程序，不是生产加工的 G-code。当前版本没有换刀指令。

## 其他文件

- `paper_blade_midspan_section.csv`：50% 叶展截面坐标，用于生成 G-code。
- `rotor37_paper3in_single_section_bspline.step`：当前有效的论文尺寸叶片 STEP。
- `rotor37_paper3in_single_section_bspline.FCStd`：当前有效的 FreeCAD 文件，需用 FreeCAD 打开。

## LinuxCNC 配置

```text
Machine Units: Inch
Axis Configuration: XYZA
Simulation
```

## 运行步骤

1. 在 LinuxCNC 中打开 `blade_finish_rotor37.ngc`。
2. `Machine → Power On`。
3. `Machine → Home All`。
4. 切换到 `Auto` 模式。
5. 点击 `Run`。

观察 X/Y/Z/A 四轴运动，特别是 A 轴随叶展从约 -15° 到 +175° 的补偿运动。

如果出现 A 轴超程、A 轴未配置、跟随误差等错误，请发送报错截图。
