# MAKA 论文叶片案例：数字孪生数据生成四阶段执行方案

> 目标：把当前 MAKA 的合成检测数据和 `virtual_machine.py` 解析代理误差场，逐步替换为“同一套四轴机床数字孪生环境”产生的路径误差与虚拟检测数据。
>
> 结论边界：本方案可以生成**数字孪生仿真数据**，不能自动等同于实体机床或 GOM ATOS 实测数据。论文中的路径误差来自 Siemens Run MyVirtual Machine（RMVM），检测偏差来自 16 件叶片的 GOM ATOS 扫描。论文没有公开可执行工程文件，因此第一步必须先做资产门禁，不能跳过。

---

## 0. 论文中已经确定、方案必须沿用的信息

来源：Hoang et al., *Physics-Grounded Multi-Agent Architecture for Traceable, Risk-Aware Human-AI Decision Support in Manufacturing*, arXiv:2605.04003，§3.5、§4.1、§4.2、Fig. 2、Fig. 3、Fig. 7、Table 2、Table 4。

| 项目 | 论文信息 | 本方案中的用途 |
|---|---|---|
| 工件 | Ti-6Al-4V 转子叶片；3 in（76.2 mm）长；由 1 1/4 in（31.75 mm）钛棒加工；CCAT 设计 | 确定 CAD 毛坯和叶片长度，不能用不相关的公开案例代替 |
| 机床 | 4 轴 Trak VMC10si；X/Y/Z/A | LinuxCNC 采用 X/Y/Z/A 四轴配置 |
| CAM | Siemens NX CAM 生成基准刀轨 | 论文没有公开 NX 工程和 G-code，需要获取或重建 |
| 工序 | 共 10 道：Tip Engage、Top Half Rough、Top Half Semi Finish、Bottom Half Rough、Bottom Half Semi Finish、Platform Outer Rough、Platform Outer Finish、Platform Top Finish、Blade Finish、Tip Finish | 阶段一按这 10 道工序拆解验证 |
| 粗/半精刀具 | 4 刃、1/2 in、TiAlN 涂层硬质合金球头立铣刀 | 生成粗/半精刀轨和虚拟加工 |
| 精加工刀具 | 6 刃、1/4 in、整体硬质合金 undercutting end mill | 生成精加工刀轨；阶段一优先跑 Blade Finish |
| 刀具姿态 | 刀具相对零件固定倾角 25° | 在四轴运动学和 G-code 后处理中按固定刀具姿态建模 |
| 检测 | 16 件叶片；GOM ATOS ScanBox；30 个检测点；压力/吸力面配对为 `i+(i+15)`，即 `2+17` 到 `16+31`，共 15 对 | 最终 CSV 的 15×16 数据结构和压力/吸力面语义 |
| 力计算位置 | Fig. 7 给出 Pt.1–Pt.6，对应检测点 4、3、2、17、18、19 | 可用于阶段三/四的局部验证点，不代表全部 30 点 |
| 工艺参数示例 | SFM 60：917 rpm、22.8 ipm、0.0041 in/tooth；SFM 240：3667 rpm、15.4 ipm、0.0007 in/tooth | 阶段一和阶段四至少用这两组参数做对比仿真 |

已验证：论文 PDF 和 arXiv TeX 源文件中没有 STEP、刀具路径、G-code、30 个检测点的三维坐标或伺服/控制器参数。TeX 源文件只有论文正文和插图 PDF。因此，不能把这些“论文没有披露的内容”说成论文已知信息。

**阶段 0 的资产门禁：**

- [ ] 联系作者/CCAT，说明学术复现用途，索取叶片 STEP、NX CAM 工程/G-code、30 个检测点坐标和 16 件的工艺/检测原始数据。
- [ ] 检查论文页面是否有 ancillary files 或 later version；当前 v1 的 TeX 源文件没有 CAD/G-code。
- [ ] 如果拿不到，明确走“论文约束下的重建”路线：CAD、刀轨、检测点由论文的尺寸、图 2/3/7、10 道工序、刀具和 25° 倾角重建，并在所有数据中标记 `reconstructed=true`，不声称是原始 CCAT 工程。

**决策门禁：** 如果老师要求“必须复现原论文的数值”，而原始 CAD/G-code/检测点坐标无法取得，则只能做方法级复现，不能做精确数值复现；这一点要在开工前说清楚。

---

## 1. 阶段一：建立论文叶片案例的最小四轴加工任务

### 1.1 交付物

- 叶片 STEP 或重建 CAD：
  - Ti-6Al-4V 毛坯直径 31.75 mm。
  - 叶片长度 76.2 mm。
  - 带平台/根部结构，压力面和吸力面分开建模。
- 四轴 G-code：
  - X/Y/Z/A 四轴；刀具相对零件固定 25°。
  - 粗/半精：4 刃 1/2 in 球头刀。
  - 精加工：6 刃 1/4 in undercutting end mill。
  - 至少包含 Blade Finish；目标包含 10 道工序。
- LinuxCNC 机床配置：
  - Debian 12 虚拟机，LinuxCNC 2.9 Simulation。
  - 轴配置：X/Y/Z/A；A 轴旋转方向、行程、单位和回零定义写入配置说明。
- 运行记录：
  - `operation_id, tool_id, gcode_line, x_cmd, y_cmd, z_cmd, a_cmd, spindle_rpm, feed_rate`。

### 1.2 执行步骤

1. **获取或重建 CAD。**
   - 首选作者提供的 STEP。
   - 没有 STEP 时，用 FreeCAD 根据论文图 2/3/7 重建：3 in 长、1.25 in 毛坯，根部平台、压力/吸力面、叶片扭转。
   - 重建时记录：叶片长度、弦长/扭转假设、平台尺寸、坐标系定义、刀具参考点。不能把假设藏起来。

2. **生成 CAM/G-code。**
   - 先做 **Operation 9 – Blade Finish**；确认 A 轴、25° 刀具姿态和三轴联动/四轴联动正确后，再补 Operation 1–8、10。
   - 刀具：粗/半精用 1/2 in 四刃球头刀；精加工用 1/4 in 六刃 undercutting end mill。
   - 如果 FreeCAD Path 的四轴能力不足，改用 Python 生成参数化四轴 G-code（固定 25° 刀具姿态 + A 轴分度/联动），不要为了复刻 NX CAM 卡住。
   - 至少生成两套工艺参数：
     - 参数组 A：917 rpm、22.8 ipm、0.0041 in/tooth。
     - 参数组 B：3667 rpm、15.4 ipm、0.0007 in/tooth。
   - 注意：论文没有给出每道工序的完整 NX 工艺参数；以上两组来自 Fig. 7/Table 5 的示例，不可冒充全部工序的原始设定。

3. **配置 LinuxCNC 四轴仿真。**
   - 新建 Debian 12 虚拟机，安装 LinuxCNC 2.9（Simulation 配置）。
   - 建立 X/Y/Z/A 四轴配置；A 轴按图 2/3 的零件装夹方向定义。
   - 25° 作为固定刀具/夹具姿态建模，不要把“刀具 25°”错误地当成 A 轴角度。
   - 先用慢速空跑，确认各轴限位、单位、旋转方向和刀尖参考点。

4. **执行并导出。**
   - 在 LinuxCNC 中运行 G-code；记录每个伺服周期的指令位置和反馈位置。
   - 至少输出：
     - 指令位置：`x_cmd, y_cmd, z_cmd, a_cmd`。
     - 反馈位置：`x_fb, y_fb, z_fb, a_fb`。
     - 工具/工序元数据：`tool_id, operation_id, spindle_rpm, feed_rate`。
   - 第一轮先不要求非零跟随误差；先把运动学、刀轨和记录链路跑通。

### 1.3 阶段一验收

- [ ] 能在 LinuxCNC 中完整执行至少 Blade Finish，最好执行全部 10 道工序。
- [ ] A 轴参与加工，G-code 中包含刀具 25° 固定姿态的后处理。
- [ ] X/Y/Z/A 指令位置和反馈位置可按时间对齐导出。
- [ ] 刀轨和机床运动可视化与论文 Fig. 3 的工序意图一致。
- [ ] 记录 `reconstructed`、`cad_source`、`gcode_source`、`process_set`、`linuxcnc_version`、`config_hash`。

**阶段一通过后再进入阶段二。不要在没有 G-code/运动学验证的情况下先做虚拟扫描。**

---

## 2. 阶段二：建立路径误差场生成机制

### 2.1 任务

1. 在 LinuxCNC 的指令位置和反馈位置之间加入伺服/传动模型：
   - 伺服跟随滞后、位置环、速度环可选、传动比、旋转轴误差。
   - 参数必须集中存放并写明来源；没有实机标定的参数一律标 `assumption`。
2. 用正运动学计算：
   - 名义 TCP 轨迹：来自 G-code/名义轴指令。
   - 实际 TCP 轨迹：来自反馈位置 + A 轴旋转 + 固定 25° 刀具姿态。
3. 名义/实际轨迹在同一 CAD/机床坐标系比较。
   - 不要盲目做 ICP；ICP 可能把要测量的系统性路径误差配准掉。
   - 如果必须配准，保留“配准前”和“配准后”两套误差。
4. 定义 30 个检测点的三维坐标：
   - 首选作者提供的坐标。
   - 没有时，从论文 Fig. 2 和 25° 装夹示意数字化，再投影到重建 CAD。
   - 每个点记录 `point_id`、压力/吸力面、配对键 `i+(i+15)`、CAD 法向和坐标来源。
5. 定义 TCP→检测点的映射：
   - 检测点在 CAD 中的法向误差与局部 TCP 路径偏差的投影关系。
   - 明确 `v_k`/`r_k` 是压力/吸力两面的组合厚度偏差，`p_k = r_k/2`。
   - 目前 MAKA 工具接口需要保留 `v_pathing_combined_in` 和 `p_pathing_in` 两个输出。
6. 生成配对级路径误差场：
   - 先输出一个零件、一个配对键。
   - 再扩展到 15 对、16 件。

### 2.2 验收

- [ ] 每个配对键有 `r_k`/`v_k` 和 `p_k`，单位 in。
- [ ] 参数可追溯到 LinuxCNC 配置、伺服模型和 G-code。
- [ ] 误差场不是随机数，能解释为“指令 TCP vs 反馈 TCP”的差异。
- [ ] 与当前解析代理对比：给出差异表，不强行要求数值相等。
- [ ] 一个小样本结果可被 `rb_compute_pathing_dev` 或新的数据提供器读取。

**阶段二验收对象：至少 1 个零件、1 个配对键、完整链路。不要一次承诺 30 点×16 件。**

---

## 3. 阶段三：建立虚拟加工与虚拟检测系统

### 3.1 任务

1. 使用**实际刀具轨迹**，不是名义 G-code，计算材料去除。
2. 建模：
   - 1/2 in 四刃球头刀 + 1/4 in 六刃精加工刀。
   - 毛坯 1.25 in 钛棒。
   - X/Y/Z/A 四轴运动和 25° 刀具姿态。
3. 生成加工后的工件表面网格。
4. 虚拟扫描：
   - 在加工表面网格上采样点云。
   - 用射线求交/法向采样（可用 Open3D）。
   - 与名义 CAD 比较，得到表面偏差。
5. 将点云/表面偏差聚合到 30 个检测点和 15 个配对：
   - 压力面/吸力面分离。
   - 保持 `delta_pressure_in`、`delta_suction_in`、`v_combined_in`、`s_per_surface_in`。
6. 数据来源记录：
   - `twin_run_id`、`gcode_file`、`tool_id`、`servo_model`、`scan_model`、`seed`、`part`、`inspection_point_source`。

### 3.2 分段验收

- **MVP-1（先做）：** 用实际 TCP 轨迹驱动一个简化表面位移模型，生成 30 点偏差；不要求完整材料去除。
- **MVP-2：** 用球头刀扫掠/布尔运算生成加工表面，复现压力/吸力面形貌。
- **MVP-3：** Open3D 虚拟扫描点云，并与名义 CAD 比较。

### 3.3 阶段三验收

- [ ] 输入是实际刀具轨迹，不是名义 G-code。
- [ ] 输出点云具有 `x, y, z`、法向、名义坐标和偏差字段。
- [ ] 15 个配对键可从点云映射得到。
- [ ] 明确指出“虚拟检测数据”不是 GOM ATOS 实测数据。
- [ ] 如果当前老师只需要配对级表，不强制要求完整点云；先保证配对级数据可接 MAKA。

**阶段三风险最高。若阶段一/二未通过，不要直接投入完整材料去除。**

---

## 4. 阶段四：接入 MAKA 数据层

### 4.1 先定义批次协议

论文只说明有 16 件和 GOM ATOS 结果，没有公开每件的刀具磨损、工艺参数变化和原始点云。因此：

- 16 件虚拟叶片不能用同一 G-code 简单重复 16 次后声称有 `b_drift` 和 `sigma`。
- 必须在数字孪生中定义批次变量：
  - 刀具磨损参数随件数变化。
  - 工艺参数在论文两组参数之间变化。
  - 装夹/伺服/环境噪声。
  - 16 个 `part_id` 和随机种子。
- 如果无法定义磨损/过程变化模型，只能得到“同件重复”的数据；这时不能把 `b_drift` 解释为磨损。
- 每件工艺参数和磨损状态都必须记录，不能事后写死 `c_baseline`、`b_drift`、`sigma`。

### 4.2 数据生成和接入

1. 数字孪生生成每件的 30 点偏差。
2. 聚合成 15 个配对：
   ```text
   δP, δS → v = δP + δS → s = v/2
   ```
3. 输出与 MAKA 兼容的 CSV，字段保持：
   ```text
   pair_key, part, pressure_point, suction_point,
   delta_pressure_in, delta_suction_in, v_combined_in, s_per_surface_in,
   level, position_in_level
   ```
4. **不要直接生成 `p_pathing, c_baseline, b_drift, sigma` 后喂给 MAKA。**
   正确路线是：
   ```text
   孪生原始偏差 → MAKA 现有分解/统计工具 → 估计 c_baseline, b_drift, sigma
   ```
   `p_pathing` 来自阶段二；`c_baseline/b_drift/sigma` 应由原始多件数据估计，保持论文的分解口径。
5. 替换 `data/processed/Inspection_Aggregated.csv` 的数据来源，保留字段名和 15×16 维度。
6. 用原论文问题回归，例如：
   ```text
   load './Inspection_Aggregated.csv' and give me compensation for parts 4 to 16
   ```
   输出会变化，因为数据来源变成数字孪生；这是预期，不要为了对上 Table 4 手工调参。
7. 更新数据来源记录，增加：
   - `generator: linuxcnc_digital_twin`
   - `cad_source`
   - `gcode_source`
   - `inspection_point_source`
   - `servo_model`
   - `batch_protocol`
   - `not_measured: true`

### 4.3 验收

- [ ] 16 件、15 对、30 点数据结构完整。
- [ ] MAKA 原有工具链和智能体流程不需要改接口即可读取新数据。
- [ ] 路径误差来自阶段二，检测偏差来自阶段三，批次变化可追溯。
- [ ] 论文 Table 4/6/7 的对比结果重新计算并注明差异。
- [ ] 所有数据标注为数字孪生仿真数据，不写成 GOM ATOS/真实机床实测。

---

## 5. 建议的推进顺序

1. **今天到第 1 周：** 阶段 0 资产确认；获取/重建叶片 STEP；搭建 Debian 12 + LinuxCNC。
2. **第 2 周：** 跑通 Blade Finish，最好跑通 10 道工序；导出指令/反馈位置。
3. **第 3 周：** 伺服模型、TCP 轨迹、一个配对键的 `v_k/p_k`（阶段二）。
4. **第 4–6 周：** 简化虚拟检测（阶段三 MVP-1），生成配对级数据。
5. **之后：** 四轴材料去除、完整点云、16 件批次和阶段四。
6. **停止条件：**
   - 原始 STEP/G-code 无法获得，且老师不接受重建：阶段 1 暂停，先解决资产。
   - 无法接受“数字孪生仿真数据”：项目边界需重新确认。
   - 阶段二一个配对键都做不出来：不要继续阶段三。

---

## 6. 关键事实和参考

- 论文：arXiv:2605.04003v1，§3.5、§4.1、§4.2；Fig. 2（叶片/10 道工序/30 点）、Fig. 3（25° 装夹和 10 道工序）、Fig. 7（两组工艺参数和力计算位置）
- 项目当前路径误差场：`src/maka/physics/virtual_machine.py`（解析代理，不含 G-code）
- 项目当前合成数据：`src/maka/data/synthetic.py`（`p_pathing + c_baseline + b_drift + eps`）
- 当前配对几何：`src/maka/physics/geometry.py`（15 对；30 点编号 2–16 与 17–31）
- 当前 MAKA CSV 字段：`src/maka/data/paper_reference.py` 的 `INSPECTION_CSV_COLUMNS`
