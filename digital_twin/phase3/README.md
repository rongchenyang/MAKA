# Phase 3：工艺物理、让刀与虚拟检测

本目录包含阶段三的虚拟数字孪生数据与结果。所有检测数据均为数字孪生环境下的虚拟数据，不是 GOM/ATOS 实测数据。

## 目录结构

```text
phase3/
├─ data/                       # 阶段三 CSV 数据
├─ freecad/                    # v12 FreeCAD FEM 展示模型
├─ open3d_scans/               # 16 个虚拟叶片的密集点云 PLY
├─ scripts/                    # 生成与计算脚本
├─ docs/                       # 阶段三说明文档
├─ dify_ready/                 # 已转换为 Dify/MAKA 格式的检测数据
└─ README.md
```

## 数据说明

### 检测点与叶片数据

- `v4_inspection_points_nominal.csv`：30 个合成检测点的名义坐标和表面法向。
- `v4_inspection_16parts_30points.csv`：早期 16 叶片 × 30 点合成数据。
- `v4_tool_wear_states.csv`：16 个叶片的合成刀具磨损状态。
- `v4b_fea_deflection_16parts_30points.csv`：仅用 FEA 法向让刀替换 deflection 的数据。
- `v4c_fea_normal_span_tangent_16parts_30points.csv`：最终 16 叶片 × 30 点数据，包含 FEA 法向 + 叶展切向让刀场。

### CalculiX FEA

- `v7_fea_compliance_30x30_normal.csv`：30×30 法向柔度矩阵，单位 mm/N。
- `v11_tangential_compliance_chord_normal.csv`：弦向切向柔度矩阵。
- `v11_tangential_compliance_span_normal.csv`：叶展切向柔度矩阵。
- `v11_tangential_compliance_30x30_long.csv`：切向柔度矩阵长表。
- `v8_fea_30point_midspan_T2finish.csv`：T2 精加工叶中单点工况的 FEA 让刀场。
- `v9_fea_T2finish_deflection_30points.csv`：30 点 FEA 让刀场，包含局部、叶中工况和包络。
- `v12_fea_T2finish_midspan_normal_plus_tangent_30points.csv`：法向 + 叶展切向组合的最终 FEA 让刀场。
- `v5_*`、`v6_*`：早期 10 N / 15 N 载荷验证及叶中局部载荷验证数据。

### Open3D 虚拟检测

- `open3d_scans/part_01.ply ... part_16.ply`：16 个虚拟叶片的密集点云。
- `v13_open3d_synthetic_inspection_30points.csv`：Open3D 点云采样的 30 点结果。
- `v13_open3d_scan_summary.csv`：每个叶片的点云数量和偏差统计。

### Dify/MAKA 后端误差分解与补偿（v14）

- `v14_maka_decomposition_15pairs.csv`：15 个配对的路径项、磨损漂移、过程变异、基线系统项、残余项和归因分数。
- `v14_maka_compensation_15pairs.csv`：15 个配对的径向/轴向补偿向量，`source=drift`，目标零件 16，倾角 25°。
- `v14_maka_direct_results_raw.json`：MAKA 后端原始工具输出。
- `docs/V14_MAKA_BACKEND_RESULTS.md`：完整结果表、pair 2+17 明细和口径说明。

这组结果直接调用与 Dify 相同的 MAKA 后端工具库生成，未调用 Dify 界面和 LLM。`p_pathing_in` 使用的是 MAKA 后端默认的 RMVM 路径场，与 v4c 的 `path_component_in` 不是同一个场。

### Dify / MAKA 对接

- `dify_ready/inspection_pairs.csv`：Dify 现有 MCP 工具要求的格式。
- 字段：
  ```text
  pair_key, part, pressure_point, suction_point,
  delta_pressure_in, delta_suction_in,
  v_combined_in, s_per_surface_in,
  level, position_in_level
  ```
- 配对键：`2+17` ... `16+31`（论文约定）。
- 数据规模：16 个零件 × 15 对 = 240 行。
- 该文件也已复制到：
  ```text
  D:\桌面\MAKA\data\processed\inspection_pairs.csv
  ```

### FreeCAD 展示模型

- `freecad/v12_freecad_demo.FCStd`：压力面等效载荷展示。
- `freecad/v12_local_patch_demo.FCStd`：P8 局部加载垫展示。

## 脚本

`scripts/` 中包含：

- `v4_inspection.py`：生成 16×30 合成检测点数据。
- `build_compliance_matrix.py`：30×30 法向柔度矩阵。
- `build_tangential_compliance.py`：弦向/叶展切向柔度矩阵。
- `build_v9_deflection.py`：30 点 FEA 让刀场。
- `combine_tangent_field.py`：法向 + 切向组合。
- `run_tangential_sensitivity.py`：切向敏感性检查。
- `run_midspan_nodal_load.py`：叶中局部节点载荷。
- `build_open3d_synthetic_scan.py`：Open3D 密集扫描生成。
- `setup_v12_local_patch_demo.py`：FreeCAD 局部加载垫展示。
- 其余为验证与辅助脚本。

## 当前状态

阶段三的虚拟数字孪生数据链已经闭合：

```text
16 叶片 × 30 点数据
+ CalculiX 法向/切向让刀场
+ Open3D 16 个密集扫描点云
+ Dify-ready inspection_pairs.csv
```

阶段三完成，但仍不是 GOM/ATOS 物理检测数据，也不是论文原始 ThirdWave/真实机床数据。

## 下一步

1. 重启 MAKA MCP / Dify 工具服务，使新数据生效。
2. 在 Dify 中运行端到端测试问题，例如：
   ```text
   pair 2+17 的 average 和 std deviation 是多少？
   ```
3. 记录 3 组端到端实验，整理阶段四汇报文档。
