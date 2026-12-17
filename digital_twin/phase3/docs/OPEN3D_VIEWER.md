# Open3D 交互式点云预览

## 专业侧栏版（当前推荐给老师展示）

```powershell
& "C:\Program Files\Python311\python.exe" "D:\桌面\MAKA\digital_twin\phase3\scripts\open3d_inspection_dashboard.py"
```

这个窗口包含：

- MAKA / Phase 3 标题；
- “VIRTUAL DIGITAL-TWIN DATA” 数据性质标识；
- 当前零件号和文件名；
- RMS、最大绝对偏差、均值和点数；
- 蓝-白-红偏差颜色条和数值范围；
- Previous / Next / Reset view 按钮；
- 鼠标操作说明；
- 可滚动侧栏，避免小屏幕截断。

预览截图：

```text
phase3/docs/open3d_dashboard_preview.png
```

## 推荐方式

当前阶段建议使用 **Open3D 自带的桌面交互窗口**：

```text
本地 Python → Open3D Visualizer → 可旋转/缩放/平移/切换零件
```

它不需要开发 Web 前端，适合马上给老师现场展示。

## 启动

在 Windows 终端运行：

```powershell
& "C:\Program Files\Python311\python.exe" "D:\文档\deepseek-harness\default-workspace\open3d_interactive_preview.py"
```

或进入 phase3 目录运行脚本副本：

```powershell
& "C:\Program Files\Python311\python.exe" "D:\桌面\MAKA\digital_twin\phase3\scripts\open3d_interactive_preview.py"
```

脚本默认读取：

```text
D:\桌面\MAKA\digital_twin\phase3\open3d_scans\part_*.ply
```

## 操作

```text
左键拖动：旋转
滚轮：缩放
右键/中键拖动：平移
N：下一片
P：上一片
R：重置视角
```

当前加载 16 个叶片点云，每片约 23,048 个点。

## 实时预览的含义

这里是**已生成点云的交互式实时查看**，即可以实时旋转、缩放、平移和切换零件，不是 LinuxCNC/扫描硬件正在数据流式输入。

如果以后要让点云随真实扫描数据持续更新，需要在循环中更新点云并调用：

```python
vis.update_geometry(pcd)
vis.update_renderer()
vis.poll_events()
```

## 后续可选方案

- **Open3D Web Visualizer**：通过浏览器查看，适合远程演示，但需要 WebRTC/网络配置；
- **Three.js 独立前端**：适合完整数字孪生系统，但开发量较大，当前一天内不建议做。

当前汇报优先使用桌面 Visualizer。
