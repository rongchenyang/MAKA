"""Create the final Chinese Word demo report for the digital-twin project."""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

WORK = Path(r"D:\文档\deepseek-harness\default-workspace")
P3 = Path(r"D:\桌面\MAKA\digital_twin\phase3")
DATA = P3 / "data"
DOCS = P3 / "docs"
OUT = WORK / "MAKA_数字孪生环境阶段汇报_20261217.docx"

HEADER_BLUE = "1F4E79"
LIGHT_BLUE = "EAF1F8"
GRAY = "666666"
ORANGE = "C55A11"


def set_cn_font(run, name="Microsoft YaHei", size=None, bold=None, color=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color.replace("#", ""))


def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_margins(table, top=60, start=80, bottom=60, end=80):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for key, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{key}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tblPr.append(mar)


def add_table(doc, headers, rows, widths=None, font_size=8.5, caption=None):
    if caption:
        p = doc.add_paragraph()
        r = p.add_run(caption)
        set_cn_font(r, size=9, bold=True, color=HEADER_BLUE)
        p.paragraph_format.space_after = Pt(3)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_margins(table)
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(str(h))
        set_cn_font(r, size=font_size, bold=True, color="FFFFFF")
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(hdr[i], HEADER_BLUE)
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(value))
            set_cn_font(r, size=font_size)
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if ridx % 2 == 1:
                set_cell_shading(cells[i], LIGHT_BLUE)
    # Keep table rows intact and repeat the blue header when a long table wraps.
    header_trPr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    header_trPr.append(tbl_header)
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
    if widths:
        for i, w in enumerate(widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_cn_font(r, size=9, color=GRAY)
    p.paragraph_format.space_after = Pt(8)


def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix and text.startswith(bold_prefix):
        r = p.add_run(bold_prefix)
        set_cn_font(r, size=10.5, bold=True)
        r2 = p.add_run(text[len(bold_prefix):])
        set_cn_font(r2, size=10.5)
    else:
        r = p.add_run(text)
        set_cn_font(r, size=10.5)
    return p


def add_bullets(doc, items, level=0):
    for item in items:
        p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(item)
        set_cn_font(r, size=10)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(item)
        set_cn_font(r, size=10)


def add_heading(doc, text, level=1):
    p = doc.add_heading(level=level)
    r = p.add_run(text)
    set_cn_font(r, size={1: 16, 2: 13, 3: 11.5}.get(level, 11), bold=True,
                color=HEADER_BLUE)
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("第 ")
    set_cn_font(r, size=9, color=GRAY)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run = p.add_run()
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    r2 = p.add_run(" 页")
    set_cn_font(r2, size=9, color=GRAY)


def add_header(section, text):
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run(text)
    set_cn_font(r, size=8, color=GRAY)


def add_cover(doc):
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("数字孪生环境下的叶片加工误差建模")
    set_cn_font(r, size=24, bold=True, color=HEADER_BLUE)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run("与 MAKA 误差分解 / 补偿验证")
    set_cn_font(r, size=22, bold=True, color=HEADER_BLUE)
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p3.add_run("阶段成果演示汇报")
    set_cn_font(r, size=16, color=GRAY)
    for _ in range(2):
        doc.add_paragraph()
    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p4.add_run("MAKA · 4轴虚拟加工 · 16 叶片 × 30 检测点 · Open3D · Dify/MAKA")
    set_cn_font(r, size=10.5, color=GRAY)
    for _ in range(4):
        doc.add_paragraph()
    info = doc.add_table(rows=4, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    info.autofit = False
    info.style = "Table Grid"
    info_rows = [
        ("汇报对象", "项目组 / 指导教师"),
        ("数据版本", "v14c / v14 / v16"),
        ("日期", "2026 年 12 月 17 日"),
        ("材料性质", "内部汇报 · 虚拟数字孪生数据"),
    ]
    for i, (k, v) in enumerate(info_rows):
        info.rows[i].cells[0].text = k
        info.rows[i].cells[1].text = v
        for j in range(2):
            info.rows[i].cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in info.rows[i].cells[j].paragraphs[0].runs:
                set_cn_font(run, size=10, bold=(j == 0))
    doc.add_paragraph()
    note = doc.add_table(rows=1, cols=1)
    note.alignment = WD_TABLE_ALIGNMENT.CENTER
    note.style = "Table Grid"
    cell = note.rows[0].cells[0]
    set_cell_shading(cell, "FFF2CC")
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(
        "说明：本汇报中的几何为论文尺寸单截面叶片重建；检测数据来自 Open3D 虚拟点云，"
        "不是原始 CCAT 数据，也不是 GOM/ATOS 实测数据。"
    )
    set_cn_font(r, size=9, color="7F6000")


def add_toc(doc):
    add_heading(doc, "目录", 1)
    items = [
        ("1", "项目背景与阶段目标"),
        ("2", "数字孪生环境与数据流"),
        ("3", "几何、G-code 与四轴运动基线"),
        ("4", "伺服响应与路径跟踪模型"),
        ("5", "16 叶片 × 30 检测点与 Open3D 虚拟检测"),
        ("6", "Dify / MAKA 工作流与误差分解"),
        ("7", "补偿链：pair → 刀位 → G-code → LinuxCNC"),
        ("8", "验证结果、问题分析与结论"),
        ("9", "演示流程、讲稿与常见问题"),
        ("附录", "关键文件与参数"),
    ]
    for num, name in items:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(f"{num}. ")
        set_cn_font(r, size=11, bold=True, color=HEADER_BLUE)
        r2 = p.add_run(name)
        set_cn_font(r2, size=11)
    doc.add_paragraph()
    add_body(doc, "本汇报聚焦“数字孪生环境如何产生数据、Dify/MAKA 如何完成误差分解与补偿、以及补偿在 LinuxCNC 中如何验证”，并对已完成与未完成部分作明确区分。")


def add_exec_summary(doc):
    add_heading(doc, "执行摘要", 1)
    add_body(doc, "本项目围绕 MAKA 论文流程，在当前可用的开源工具链上搭建了一个虚拟数字孪生原型环境。目前已经打通的链路包括：几何重建、10 工序 G-code、LinuxCNC 四轴运动、伺服/路径跟踪代理、CalculiX 让刀场、16 叶片 × 30 检测点数据、Open3D 虚拟点云、Dify/MAKA 误差分解，以及 pair → 刀位 → 补偿 G-code → LinuxCNC 复跑的验证流程。")
    add_body(doc, "当前最重要的阶段性结论是：虚拟数据链和补偿执行链已经可以运行，但还没有完成“补偿后表面误差显著降低”的物理闭环验证。第一版 drift 补偿与第二版 uncompensated_total 补偿都在 LinuxCNC 中执行了指令变化，伺服反馈跟随了指令，但跟踪误差并未改善，说明当前验证指标（伺服 cmd-fb）与表面检测误差并不是同一个误差口径。")
    add_table(doc, ["关键数字", "当前结果"], [
        ("叶片 / 零件", "16 个"),
        ("检测点", "30 点 / 叶片"),
        ("配对数", "15 对 / 叶片，Dify 配对键 2+17 ... 16+31"),
        ("Dify 数据行数", "16 × 15 = 240 行"),
        ("原始点级数据", "16 × 30 = 480 行（v14c / v13）"),
        ("四轴配置", "X / Y / Z / A，LinuxCNC 仿真"),
        ("工序数", "10 道工序，T1 用于 1–6，T2 用于 7–10"),
        ("Open3D 点云", "16 个 PLY，每个约 23,048 点"),
        ("pair→刀位映射", "30 个位置，Operation 9 精加工"),
        ("补偿 G-code", "drift 版 + uncompensated_total 版"),
    ], widths=[4.5, 11.5], font_size=9)
    add_body(doc, "剩余的关键工作包括：表面误差复验、材料去除/切削力高保真建模、Dify 长查询稳定性优化，以及真实测量数据标定。")


def add_background(doc):
    add_heading(doc, "1  项目背景与阶段目标", 1)
    add_body(doc, "论文 MAKA（Physics-Grounded Multi-Agent Architecture for Traceable, Risk-Aware Human–AI Decision Support in Manufacturing）研究的是：围绕加工误差数据，由多个智能体完成误差分解、知识检索、补偿建议和人工决策。论文使用 4 轴 Trak VMC10si、Ti-6Al-4V 转子叶片、16 个叶片、30 个检测点、15 对压力/吸力配对，以及 10 道工序和 T1/T2 两把刀具。")
    add_body(doc, "当前复现工作的目标不是重造论文的 NX CAM、ThirdWave 和真实 GOM 系统，而是用现有开源工具搭出一个可运行的虚拟数字孪生原型：")
    add_bullets(doc, [
        "用重建几何和单截面 Rotor37 叶片代替未公开的原始 STEP/NX 数据；",
        "用 LinuxCNC 四轴仿真代替原始机床；",
        "用开源 FEA、代理误差场和 Open3D 替代 ThirdWave 与 GOM 扫描；",
        "用 Dify + MAKA 桥接验证误差分解、补偿建议和人工复核流程。",
    ])
    add_body(doc, "因此，本报告中所有数值都应理解为“数字孪生虚拟环境下的数据”，而不是论文原始测量值或真实加工结果。")


def add_architecture(doc, decomp, comp14, comp16):
    add_heading(doc, "2  数字孪生环境与数据流", 1)
    add_body(doc, "系统的数据流可以概括为：")
    flow = [
        "叶片几何重建",
        "10 工序 G-code",
        "LinuxCNC 四轴运动",
        "伺服 / 路径响应 v0-v3",
        "CalculiX 让刀场",
        "16×30 虚拟检测",
        "Open3D 点云",
        "Dify / MAKA 分解",
        "pair→刀位映射",
        "补偿 G-code",
        "LinuxCNC 复跑",
    ]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, item in enumerate(flow):
        if i:
            r = p.add_run("  →  ")
            set_cn_font(r, size=10, bold=True, color=ORANGE)
        r = p.add_run(item)
        set_cn_font(r, size=9.5, bold=True)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    add_table(doc, ["阶段", "主要产物", "当前状态", "关键说明"], [
        ("阶段 1", "重建叶片、平台、10 工序 G-code、XYZA LinuxCNC", "完成", "几何为单截面重建，不是原始 CCAT"),
        ("阶段 2", "v0 一阶、v2 二阶、v3 虚拟机床路径误差", "完成", "伺服参数为代理场景参数"),
        ("阶段 3", "16 叶片 × 30 点、FEA 齐刀场、Open3D 点云", "完成", "虚拟检测数据，不是 GOM"),
        ("阶段 4", "Dify/MAKA 分解、补偿、pair 映射、LinuxCNC 验证", "进行中", "执行链通过；表面误差复验未完成"),
    ], widths=[1.5, 7.0, 2.0, 5.5], font_size=8.5)
    add_body(doc, "这套环境在软件层面已经连通：FreeCAD / Gmsh / CalculiX / LinuxCNC / Open3D / Dify 各自承担了独立角色；数据以 CSV、JSON、PLY、NG-code 等开放格式传递，便于审计和复核。")


def add_geometry(doc):
    add_heading(doc, "3  几何、G-code 与四轴运动基线", 1)
    add_body(doc, "当前几何使用论文尺寸的单截面 Rotor37 重建叶片，参数如下：")
    add_table(doc, ["参数", "数值"], [
        ("叶展", "3.0 in"),
        ("根弦 / 尖弦", "1.0 in / 0.6 in"),
        ("扭转", "15° → 5°"),
        ("平台尺寸", "1.1 × 0.55 × 0.4 in"),
        ("有效几何文件", "rotor37_paper3in_single_section_bspline.step / .FCStd"),
        ("四轴配置", "X / Y / Z / A；LinuxCNC sim.axis"),
    ], widths=[4.3, 11.7], font_size=9)
    add_body(doc, "10 道工序按照论文命名组织：Tip Engage、Top Half Rough、Top Half Semi Finish、Bottom Half Rough、Bottom Half Semi Finish、Platform Outer Rough、Platform Outer Finish、Platform Top Finish、Blade Finish、Tip Finish。T1 使用 1/2 in 球头刀，T2 使用 1/4 in 精加工刀。")
    add_table(doc, ["刀具", "转速", "进给", "用途"], [
        ("T1（1/2 in）", "917 rpm", "22.8 ipm", "粗加工 / 半精加工（Op 1–6）"),
        ("T2（1/4 in）", "3667 rpm", "15.4 ipm", "精加工（Op 7–10）"),
    ], widths=[3.2, 2.6, 2.6, 7.6], font_size=9)
    add_body(doc, "G-code 使用 G20 英寸单位，基于 X/Y/Z/A 四轴输出；A 轴随叶展变化，用来表达叶片的扭转与压力/吸力面的朝向。原始 10 工序程序约 852 行，后续补偿版本增加 4 行注释，共 856 行。")


def add_servo(doc):
    add_heading(doc, "4  伺服响应与路径跟踪模型", 1)
    add_body(doc, "阶段二建立了三层虚拟响应模型：")
    add_bullets(doc, [
        "v0：四个轴共用的 10 Hz 一阶低通，用于验证采样、反馈和程序行号链路；",
        "v2：X/Y/Z/A 独立二阶 Butterworth 低通，转折频率分别为 20/22/30/15 Hz；",
        "v3：在伺服模型上增加摩擦、反向间隙、轴几何误差等，用于更接近真实机床的动态响应和路径跟踪误差。",
    ])
    add_body(doc, "这些模型是代理模型，而不是 Trak VMC10si 的实测参数。论文使用的 Run MyVirtual Machine 内部参数未公开，因此这里的重点是建立可审计的误差来源，而不是复现实测机床。")
    img = P3.parent / "vmware_share" / "phase2_servo" / "servo_10op_v2_error_history.png"
    if img.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(img), width=Inches(5.9))
        add_caption(doc, "图 1  v2 伺服模型下 10 工序路径跟踪误差历史（虚拟伺服数据）")
    add_heading(doc, "2.1  误差来源分层", 2)
    add_body(doc, "当前误差场按来源分为路径跟踪误差、FEA 让刀偏差、磨损漂移和过程随机项；这些分量在 v14c 中逐点保存。需要强调的是，它们最终合并到名义表面法向，得到虚拟检测偏差，不包含真实材料去除过程。")


def add_inspection(doc, decomp):
    add_heading(doc, "5  16 叶片 × 30 检测点与 Open3D 虚拟检测", 1)
    add_body(doc, "检测点采用“5 个叶展位置 × 3 个弦向位置 × 2 个表面”的结构，共 30 个点；压力面与吸力面配对为 15 对。当前配对键采用论文约定：")
    add_table(doc, ["项目", "定义"], [
        ("压力面点", "i = 2 ... 16"),
        ("吸力面点", "i + 15 = 17 ... 31"),
        ("配对键", "i+(i+15)，例如 2+17、3+18、…、16+31"),
        ("每片叶片", "15 对 = 30 个检测点"),
        ("16 片叶片", "16 × 15 = 240 行 Dify 配对数据"),
    ], widths=[4.0, 12.0], font_size=9)
    add_body(doc, "注意：“pair 2+17”不是叶片 2 和叶片 17，而是同一片叶片压力面点 2 与吸力面点 17 的配对；每片叶片都有 2+17 到 16+31 这 15 对。")
    add_heading(doc, "5.1  FEA 让刀模型", 2)
    add_body(doc, "FEA 使用 Ti-6Al-4V：E = 114000 MPa、ν = 0.34、密度 4430 kg/m³。平台固定，叶身使用 Gmsh 网格和 CalculiX 线性静力求解。当前 T2 精加工代表工况采用代理切削力：Fn = 2.602 N、叶展切向 Ft = 5.204 N；这是公开 Kienzle 代理模型，不是 ThirdWave 的原始结果。")
    add_body(doc, "已建立 30×30 法向与切向柔度矩阵，并实现了法向 + 叶展切向组合让刀场。v12 单点叶中载荷下，最大法向让刀约 0.2667 mm，法向 + 切向组合最大约 0.2724 mm；v14c 逐点数据中最大总偏差约 0.0118 in。")
    add_heading(doc, "5.2  Open3D 虚拟检测", 2)
    add_body(doc, "对 16 个叶片分别生成密集点云。每个点云包含压力面/吸力面的 101×101 网格以及平台表面，共 23,048 点；偏差场由 v14c 的 30 个检测点通过 span/chord 双线性插值生成，再沿表面法向移动名义点。颜色映射为蓝—白—红，分别表示负偏差、零偏差、正偏差。")
    img = DOCS / "open3d_part01_preview.png"
    if img.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(img), width=Inches(5.9))
        add_caption(doc, "图 2  Open3D 虚拟检测点云表面预览（part_01，虚拟数据）")
    img2 = DOCS / "open3d_dashboard_preview.png"
    if img2.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(img2), width=Inches(5.2))
        add_caption(doc, "图 3  Open3D 检测面板：零件、统计、颜色条和切换控件（虚拟数据）")
    add_body(doc, "需要说明：这里的点云是虚拟检测点云，不是 GOM/ATOS 物理扫描。它验证的是数据链和可视化链，不是测量设备精度。")


def add_dify(doc, decomp, comp14):
    add_heading(doc, "6  Dify / MAKA 工作流与误差分解", 1)
    add_body(doc, "Dify 侧当前使用名为 MAKA 的 advanced-chat 应用，后端由 scripts/serve_maka.py 启动，通过 HTTP 桥接提供模型、工具和知识图谱接口。Dify 数据已替换为 Open3D v13 配对数据，运行时读取：")
    p = doc.add_paragraph()
    r = p.add_run(r"D:\桌面\MAKA\data\processed\inspection_pairs.csv")
    set_cn_font(r, size=10, bold=True)
    add_body(doc, "该文件有 240 行、16 个 part、15 个 pair_key，字段包括 delta_pressure_in、delta_suction_in、v_combined_in、s_per_surface_in、level 和 position_in_level。")
    add_heading(doc, "6.1  Dify 单配对查询验证", 2)
    add_body(doc, "为了避免复杂长查询超时，Dify 演示改为“一次一个配对、一次一个误差”。已验证的单配对查询结果如下：")
    add_table(doc, ["Dify 查询", "工具", "结果"], [
        ("pair 2+17 的 average 与 std", "rb_compute_average / rb_compute_std_dev", "mean = 0.000227 in，std = 0.000082 in"),
        ("pair 2+17 的路径跟踪分量 p", "rb_compute_pathing_dev", "p = 0.001442 in"),
        ("pair 2+17 的磨损漂移 w_d", "rb_compute_wear_drift", "w_d = 0.000066 in，b = 0.000009 in/part"),
        ("pair 2+17 的过程变异 w_eps", "rb_compute_process_variability", "w_eps = 0.000073 in"),
    ], widths=[5.2, 5.0, 6.3], font_size=8.5)
    add_body(doc, "Dify 工作流会经过人工复核节点（human_input_aa）；在界面中点击“通过”后继续生成最终回答。完整 15 配对的多工具长查询在 Dify 前端曾发生超时，因此完整结果改为由相同的 MAKA 后端工具链逐步生成；这与 Dify 调用的是同一套确定性工具。")
    add_heading(doc, "6.2  MAKA 误差分解结果（v14）", 2)
    add_body(doc, "补偿链按论文流程使用：pathing → wear drift → residual systematic → attribution fractions → pair tool compensation。v14 分解结果为 15 个配对，每个配对一行。25° 倾角、target_part=16。")
    add_body(doc, "定义：s = p + c + b(n−1) + ε；w_d = b(n~−1)；补偿向量由固定倾角模型给出。")
    add_table(doc, ["pair", "mean s", "std s", "p_path", "w_drift", "w_eps", "c_base", "φ_p", "φ_c", "φ_d"], [
        (r.pair_key, f"{r.mean_s_in:.6f}", f"{r.std_s_in:.6f}", f"{r.p_pathing_in:.6f}",
         f"{r.w_drift_in:.6f}", f"{r.w_eps_in:.6f}", f"{r.c_baseline_in:.6f}",
         f"{r.phi_pathing:.3f}", f"{r.phi_baseline:.3f}", f"{r.phi_drift:.3f}")
        for r in decomp.itertuples()
    ], widths=[1.4, 1.5, 1.5, 1.6, 1.6, 1.5, 1.6, 1.2, 1.2, 1.2], font_size=7.5,
       caption="表 1  15 个配对的 MAKA 误差分解（单位 in）")
    add_body(doc, f"15 个配对平均归因份额：pathing {decomp.phi_pathing.mean():.2%}、baseline {decomp.phi_baseline.mean():.2%}、drift {decomp.phi_drift.mean():.2%}。路径项和基线项占主导，drift 项只是较小的一部分。")
    add_heading(doc, "6.3  路径场口径说明", 3)
    add_body(doc, "MAKA 后端默认的 p_pathing 来自论文参数预设（FIGURE7/ RMVM 路径场），不是 v14c 中的 path_component_in。两者数值不同：例如 pair 2+17 后端默认 p 约为 0.001442 in，而 v14c 中压力/吸力路径分量平均约为 0.000051 in。本报告中 v14/v16 使用 Dify 后端默认路径场，因此相关数值应理解为“Dify 默认口径”；如果严格采用 v14c 路径分量，需要重新把路径项作为 p_pathing_in 传入。")


def add_compensation(doc, comp14, comp16, decomp):
    add_heading(doc, "7  补偿链：pair → 刀位 → G-code → LinuxCNC", 1)
    add_body(doc, "补偿链完成的工作包括：")
    add_bullets(doc, [
        "把 15 个配对映射到 Operation 9 Blade Finish 的 30 个刀位（压力面/吸力面）；",
        "把 MAKA 补偿向量写入 G-code 的 Y/Z 坐标；",
        "生成新的四轴 G-code，并在 LinuxCNC 中重新采样；",
        "与原始 v2 基线对比，检查补偿是否执行、反馈是否跟随、跟踪误差是否变化。",
    ])
    add_heading(doc, "7.1  pair → 刀位映射", 2)
    add_body(doc, "每个配对对应 2 个刀位（压力面 + 吸力面），共 30 个；映射到 Operation 9 的 5 个叶展位置（span_u = 0.1/0.3/0.5/0.7/0.9）和 3 个弦向位置（chord = 0.2/0.5/0.8）。G-code 原有 49 点/刀路，补偿后共有 282 条 G1 切削点发生变化。")
    add_body(doc, "对每个配对，补偿曲线在 5 个叶展位置之间做分段线性插值，并在首尾（x=0.1/2.95）归零；补偿后的 G-code 在加工轮廓中执行 Y += t_radial、Z += t_axial。这是简化的机器坐标映射，未做完整的 25° 刀具坐标系变换。")
    add_heading(doc, "7.2  第一版：drift 补偿（v14）", 2)
    add_table(doc, ["pair", "Δ (in)", "t_radial (drift)", "t_axial (drift)"], [
        (r.pair_key, f"{r.Delta_in:.6f}", f"{r.t_radial_in:.6f}", f"{r.t_axial_in:.6f}")
        for r in comp14.itertuples()
    ], widths=[3.0, 4.2, 4.5, 4.5], font_size=8,
       caption="表 2  v14 drift 补偿向量（target_part=16，25°）")
    add_body(doc, "drift 补偿最大径向约 0.000593 in，最大轴向约 0.000277 in；pair 2+17 为 Δ=-0.000066 in、径向 -0.000060 in、轴向 -0.000028 in。")
    add_heading(doc, "7.3  第二版：uncompensated_total 补偿（v16）", 2)
    add_table(doc, ["pair", "Δ (in)", "t_radial", "t_axial", "备注"], [
        (r.pair_key, f"{r.Delta_in:.6f}", f"{r.t_radial_in:.6f}", f"{r.t_axial_in:.6f}",
         "径向上限截断" if r.pair_key in ("11+26", "12+27", "13+28") else "")
        for r in comp16.itertuples()
    ], widths=[2.8, 3.6, 3.6, 3.6, 3.4], font_size=8,
       caption="表 3  v16 uncompensated_total 补偿向量（target_part=16，25°）")
    add_body(doc, "uncompensated_total 补偿的是 s-p 的非路径部分，量级明显更大；11+26、12+27、13+28 三个配对的径向补偿达到 0.005 in 上限并被截断。v16 G-code 最大 Y 指令变化 0.004979 in、最大 Z 指令变化 0.002505 in。")
    add_heading(doc, "7.4  G-code 与 LinuxCNC 复跑", 2)
    add_body(doc, "两个版本都只修改 Operation 9（T2 Blade Finish），不修改粗加工/半精加工、平台加工和 Tip Finish。补偿 G-code 在原程序头部增加了 4 行注释，因此对比时补偿后的 program_line 需要减 4 对齐。")
    add_table(doc, ["版本", "G-code", "补偿来源", "用途"], [
        ("v15", "rotor37_paper10ops_compensated.ngc", "drift", "第一版补偿执行验证"),
        ("v16", "rotor37_paper10ops_compensated_total.ngc", "uncompensated_total", "更大的总非路径补偿验证"),
    ], widths=[1.6, 6.4, 4.0, 4.2], font_size=8.5)
    add_body(doc, "LinuxCNC 采样由 halsampler -t 采集，字段包含 X/Y/Z/A 指令、反馈以及 program_line。基线使用 phase2_servo/servo_10op_v2_path.csv；补偿后分别使用 phase4_compensation/servo_compensated_10op_path.csv（drift）和 servo_compensated_total_10op_path.csv（total）。")


def add_validation(doc):
    add_heading(doc, "8  验证结果、问题分析与结论", 1)
    add_table(doc, ["指标", "drift 版（v15）", "total 版（v16）"], [
        ("补偿修改 G1 点数", "282", "282"),
        ("最大 Y 指令变化", "0.000591 in", "0.004979 in"),
        ("最大 Z 指令变化", "0.000275 in", "0.002505 in"),
        ("30 个目标处指令执行", "约 99% 级别", "平均约 99.3%；范围 92%–108%"),
        ("Y 跟踪误差变化", "约 +0.61%（略变差）", "约 +3.93%（变差）"),
        ("Z 跟踪误差变化", "约 -0.52%（略改善）", "约 +8.21%（变差）"),
        ("表面误差复验", "未完成", "未完成"),
    ], widths=[4.2, 5.9, 5.9], font_size=8.5,
       caption="表 4  两个补偿版本的 LinuxCNC 验证对比")
    add_heading(doc, "8.1  为什么补偿后跟踪误差没有改善", 2)
    add_body(doc, "第一，当前比较的是 LinuxCNC 的 cmd-fb 路径跟踪误差，而不是加工后表面误差。第二，drift 补偿只覆盖误差归因中约 6% 的漂移项，路径项和基线项合计约 94%；第三，即使换成 uncompensated_total，它仍然只补偿非路径项 s-p，路径项 p 仍在；第四，补偿量和伺服动态误差不在同一个量级和同一个物理来源上。")
    add_body(doc, "此外，当前补偿映射使用的是简化机器坐标映射（Y += t_radial，Z += t_axial），未做完整 25° 工具坐标系变换；补偿后的 G-code 也没有重新进入材料去除或表面检测模型。因此，没有证据可以声称补偿降低了加工表面误差。")
    add_heading(doc, "8.2  采集数据注意事项", 2)
    add_bullets(doc, [
        "两个补偿采样文件首行都出现 halsampler 的 overrun 提示；程序仍运行到结尾并覆盖完整程序段。",
        "total 版在程序行 22 出现 A 轴初始位置差异：基线约 0°，补偿运行约 175°；该行位于首次切削之前，不是 G-code 补偿本身造成的。",
        "基线 phase2_servo 使用 v2 伺服配置；补偿运行对比必须保持相同 HAL 配置，否则跟踪误差不可比。",
    ])
    add_heading(doc, "8.3  当前可以下的结论", 2)
    add_bullets(doc, [
        "已完成：几何、10 工序、四轴运动、伺服模型、FEA 让刀、16×30 虚拟检测、Open3D 点云。",
        "已完成：Dify/MAKA 单配对查询、15 配对误差分解、补偿向量生成和人工复核流程。",
        "已完成：pair→刀位映射、补偿 G-code 生成、LinuxCNC 指令执行和反馈跟随验证。",
        "未完成：补偿后加工表面误差的复验；真实材料去除/切削力模型；真实 GOM 数据。",
        "不能声称：补偿后表面误差或伺服跟踪误差已经显著降低。",
    ])
    add_heading(doc, "8.4  建议的下一步", 2)
    add_numbered(doc, [
        "统一路径场口径：明确使用 MAKA 默认 RMVM 路径场，还是 v14c 的路径分量；后续结果必须标注来源。",
        "建立补偿后的表面复验：把新 G-code 或对应轨迹重新送入表面/检测模型，量化表面误差变化。",
        "如需要更高物理可信度：增加材料去除、动态切削力/让刀耦合和真实测量标定。",
        "优化 Dify 长查询稳定性：保持一次一个配对、一次一个误差的查询方式，或由后端批量生成 15 配对结果。",
        "把补偿来源和目标误差明确绑定：drift、总非路径项和路径跟踪误差不能在报告里混用。",
    ])


def add_demo(doc):
    add_heading(doc, "9  演示流程、讲稿与常见问题", 1)
    add_heading(doc, "9.1  建议演示顺序", 2)
    add_numbered(doc, [
        "打开 Open3D 检测面板，展示 16 个虚拟叶片点云、颜色条和统计信息；",
        "打开 Dify 的 MAKA 应用，选择单配对查询（建议 pair 2+17）；",
        "展示 Dify 的 average / std、路径项、磨损项等单配对结果，并说明人工复核节点；",
        "展示 v14 的 15 配对误差分解表和补偿表；",
        "展示 pair→刀位映射、两版补偿 G-code 和 LinuxCNC 采样的对比结果；",
        "最后说明当前完成的是“补偿执行链验证”，表面误差复验和高保真材料去除仍是后续工作。",
    ])
    add_heading(doc, "9.2  三分钟口头讲稿", 2)
    add_body(doc, "各位老师，我汇报的是数字孪生环境下的叶片加工误差建模和 MAKA 补偿验证。当前使用重建的 Rotor37 叶片几何、10 道工序的 G-code、LinuxCNC 四轴运动、伺服路径响应、CalculiX 让刀场和 Open3D 虚拟检测，形成了 16 个叶片、每个叶片 30 个检测点、15 对配对的虚拟数据。Dify 中使用 MAKA 应用，数据已经替换为 Open3D 的配对检测数据，单配对查询可以返回平均偏差、标准差、路径项、磨损项等结果；完整 15 配对的误差分解由同一套 MAKA 后端工具逐步生成。补偿部分把 15 个配对映射到 Operation 9 的 30 个刀位，生成补偿 G-code，并在 LinuxCNC 中重新运行。结果是指令补偿已经执行、反馈能够跟随；但伺服跟踪误差没有明显下降，原因是当前比较的是伺服路径跟踪误差，而补偿来源是表面检测误差，二者不是同一个误差口径。因此本阶段完成的是“数据链、分解链、补偿执行链”的验证；加工表面误差降低的复验还没有完成，材料去除和真实 GOM 数据也仍是后续工作。")
    add_heading(doc, "9.3  常见问题与建议回答", 2)
    add_table(doc, ["问题", "建议回答"], [
        ("这是真实 GOM 数据吗？", "不是。当前是数字孪生环境下的虚拟检测数据；几何是论文尺寸重建，点云由 Open3D 生成。"),
        ("为什么补偿后误差没有下降？", "当前测的是 LinuxCNC 的伺服跟踪误差，而补偿来源是表面检测分解项；两者不是同一个误差口径。表面误差复验还没完成。"),
        ("为什么不使用原始 CCAT 几何/G-code？", "论文没有公开原始 STEP、NX CAM 和 G-code；当前使用论文尺寸的重建几何和重建 G-code。"),
        ("pair 2+17 是叶片 2 和 17 吗？", "不是。它表示同一片叶片的压力面点 2 和吸力面点 17；每片叶片都有这 15 对点。"),
        ("补偿为什么只改了 Operation 9？", "当前演示把补偿目标限定在 T2 Blade Finish 精加工表面；粗加工、半精加工和平台工序未改动。"),
        ("材料去除做在哪里？", "当前没有做完整材料去除/扫掠体积；表面是名义几何 + 路径/让刀/磨损/过程偏差的误差场。"),
        ("Dify 为什么是单配对查询？", "复杂长查询会因多工具/多轮推理超时；单配对查询已验证可用，完整结果由同一后端分批生成。"),
        ("下一步要做什么？", "表面误差复验、材料去除/切削力模型、真实数据标定，以及补偿闭合迭代。"),
    ], widths=[5.0, 11.0], font_size=8.5)


def add_appendix(doc):
    add_heading(doc, "附录 A  关键文件", 1)
    add_table(doc, ["文件", "内容"], [
        ("phase3/data/v14c_fea_normal_span_tangent_16parts_30points.csv", "16×30 最终虚拟检测数据（路径、让刀、磨损、过程）"),
        ("phase3/data/v13_open3d_synthetic_inspection_30points.csv", "Open3D 30 点采样数据"),
        ("phase3/open3d_scans/part_01..16.ply", "16 个虚拟检测点云"),
        ("phase3/dify_ready/inspection_pairs.csv", "Dify/MAKA 15 配对 × 16 part = 240 行"),
        ("phase3/data/v14_maka_decomposition_15pairs.csv", "15 配对误差分解"),
        ("phase3/data/v14_maka_compensation_15pairs.csv", "drift 补偿向量"),
        ("phase3/data/v16_maka_compensation_total_15pairs.csv", "uncompensated_total 补偿向量"),
        ("vmware_share/v15_pair_to_gcode_mapping.csv", "drift 版 pair→刀位映射"),
        ("vmware_share/v16_pair_to_gcode_mapping.csv", "total 版 pair→刀位映射"),
        ("vmware_share/rotor37_paper10ops_compensated_total.ngc", "total 补偿 G-code"),
        ("phase3/docs/V15_COMPENSATION_VALIDATION.md", "drift 补偿验证报告"),
        ("phase3/docs/V16_TOTAL_COMPENSATION_VALIDATION.md", "total 补偿验证报告"),
    ], widths=[9.0, 7.0], font_size=8.2)
    add_heading(doc, "附录 B  核心参数与术语", 1)
    add_table(doc, ["名称", "含义"], [
        ("v14c", "16 叶片 × 30 检测点的最终逐点虚拟检测数据（由 v4c 更名）"),
        ("v13", "从 Open3D 密集点云采样的 30 点数据"),
        ("v14", "15 配对 MAKA 误差分解 / drift 补偿"),
        ("v16", "15 配对 uncompensated_total 补偿"),
        ("pair_key", "压力/吸力点配对键 i+(i+15)"),
        ("program_line", "LinuxCNC 采样中的 G-code 行号"),
        ("s", "逐面偏差 (δp+δs)/2"),
        ("p", "MAKA 路径跟踪项"),
        ("c", "基线系统项"),
        ("w_d", "漂移代理"),
        ("w_eps", "过程变异代理"),
    ], widths=[4.0, 12.0], font_size=8.8)
    add_heading(doc, "参考", 1)
    add_body(doc, "MAKA: Physics-Grounded Multi-Agent Architecture for Traceable, Risk-Aware Human–AI Decision Support in Manufacturing, arXiv:2605.04003。")
    add_body(doc, "LinuxCNC、CalculiX、Gmsh、Open3D、Dify 官方文档及项目内阶段说明文档。")
    add_body(doc, "本报告中的数值均来自当前项目的虚拟孪生数据与 LinuxCNC 采样文件；详细原始数据见附录 A。")


def main():
    decomp = pd.read_csv(DATA / "v14_maka_decomposition_15pairs.csv")
    comp14 = pd.read_csv(DATA / "v14_maka_compensation_15pairs.csv")
    comp16 = pd.read_csv(DATA / "v16_maka_compensation_total_15pairs.csv")

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.1)
    section.right_margin = Cm(2.1)
    section.different_first_page_header_footer = True
    add_header(section, "MAKA 数字孪生环境 · 阶段成果汇报")
    add_page_number_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

    add_cover(doc)
    doc.add_page_break()
    add_toc(doc)
    add_exec_summary(doc)
    add_background(doc)
    add_architecture(doc, decomp, comp14, comp16)
    add_geometry(doc)
    add_servo(doc)
    add_inspection(doc, decomp)
    add_dify(doc, decomp, comp14)
    add_compensation(doc, comp14, comp16, decomp)
    add_validation(doc)
    add_demo(doc)
    add_appendix(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
