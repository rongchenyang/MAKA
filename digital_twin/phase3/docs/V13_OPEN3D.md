# Open3D 合成检测数据

## 环境

- Python: 3.11
- Open3D: 0.20.0（已安装）
- 输入：重建叶片单截面几何 + `v4c_fea_normal_span_tangent_16parts_30points.csv`

Open3D 不需要单独安装桌面软件，使用 Python 包即可：

```bash
python -m pip install open3d
```

## 生成内容

```text
open3d_scans/part_01.ply ... part_16.ply
v13_open3d_synthetic_inspection_30points.csv
v13_open3d_scan_summary.csv
```

每个点云包含：

- 叶片压力面/吸力面：101 × 101 × 2 个点；
- 平台表面点；
- 共 23,048 个点/叶片。

偏差场来自 v4c 的 30 个检测点，通过 p/span、chord 双线性插值生成密集偏差场，再沿表面法向移动名义点。点云颜色：蓝 = 负偏差，白 = 0，红 = 正偏差。

## 重要说明

这是数字孪生环境中的**虚拟检测点云**，不是 GOM/ATOS 物理测量数据。当前生成使用的是重建叶片几何和合成检测偏差。

## 可视化预览

已使用 Open3D 离屏渲染生成 part 01 的表面预览：

```text
phase3/docs/open3d_part01_preview.png
```

颜色表示法向偏差：

```text
红 = 正偏差
白 = 接近 0
蓝 = 负偏差
```

预览中的灰色块是平台；叶片表面上的白色/红色区域是虚拟检测偏差场。
该图是由点云重构的表面可视化，用于检查点云和偏差分布。

## Dify/MAKA 对接

已生成 Dify 所需格式：

```text
dify_ready/inspection_pairs.csv
```

并已复制到 MAKA 运行时默认数据路径：

```text
D:\桌面\MAKA\data\processed\inspection_pairs.csv
```

该文件：

- 16 个零件；
- 15 个配对键：`2+17` ... `16+31`；
- 字段：`pair_key, part, pressure_point, suction_point, delta_pressure_in, delta_suction_in, v_combined_in, s_per_surface_in, level, position_in_level`；
- 240 行。

需要重启 MAKA MCP / Dify 工具端点后，新的 `inspection_pairs.csv` 才会被重新加载。若现有服务启动时加载了旧的合成数据，需重启它。

## 下一步

1. 重启 MAKA MCP/Dify 工具服务；
2. 在 Dify 中运行端到端问题，例如：
   - `pair 2+17 的 average 和 std 是多少？`
   - `分析 pair 8+23 的偏差并给出补偿建议。`
3. 保存运行截图、日志和最终报表。
