"""生成两份 Word 文档并输出 Markdown 版核心方案。

输出：
  - 操作系统课程设计方案_分页管理三阶段实施版.docx
  - 课程设计计划书_分页管理三阶段实施版.docx

运行（工作区根目录）：
  python os-page-replacement-lab/设计报告/build_docs.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "输出"
OUT.mkdir(exist_ok=True)
IMAGES = ROOT / "images"
PROTOTYPE = ROOT.parent / "docs" / "ui-dashboard.png"
TODAY = "2026 年 12 月 26 日"
TITLE = "分页管理系统页面置换算法设计与实现"
SUBTITLE = "——V1 基础闭环 · V2 全量达标 · V3 多道程序 PFF 创新"
TEACHERS = "李贤善、赵逢达、穆运峰、景荣、汪梅婷、杜国栋"

INK = RGBColor(23, 35, 55)
MUTED = RGBColor(94, 109, 130)
BLUE = RGBColor(37, 99, 235)
DARK_BLUE = RGBColor(30, 64, 175)
GREEN = RGBColor(4, 120, 87)
ORANGE = RGBColor(194, 65, 12)
BLACK = RGBColor(0, 0, 0)


# ---------------------------------------------------------------------------
# low-level formatting helpers
# ---------------------------------------------------------------------------

def set_run_font(run, size=10.5, bold=False, color=BLACK, east="宋体",
                 latin="Times New Roman", italic=False):
    run.font.name = latin
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:cs"), latin)
    return run


def set_style_font(style, east, latin, size, bold=False, color=BLACK):
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = color
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:cs"), latin)


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=90, bottom=80, end=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    tr_pr.append(el)


def add_page_field(paragraph, field_name: str):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " " + field_name + " "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(t)
    run._r.append(fld_end)
    set_run_font(run, 9, color=MUTED)


def enable_update_fields(doc):
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


def configure_document(header_text="燕山大学 · 操作系统课程设计 · 三阶段设计方案"):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.9)
    section.right_margin = Cm(2.7)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    styles = doc.styles
    normal = styles["Normal"]
    set_style_font(normal, "宋体", "Times New Roman", 10.5)
    normal.paragraph_format.line_spacing = Pt(18)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    # 正文字体按照指导书：宋体五号、行间距最小值 18 磅。
    body_style = styles.add_style("正文-方案", WD_STYLE_TYPE.PARAGRAPH)
    body_style.base_style = normal
    set_style_font(body_style, "宋体", "Times New Roman", 10.5)
    pf = body_style.paragraph_format
    pf.first_line_indent = Cm(0.74)
    pf.line_spacing = Pt(18)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.widow_control = True

    for name, size, east, before, after in [
        ("Heading 1", 16, "黑体", 14, 8),
        ("Heading 2", 14, "黑体", 10, 5),
        ("Heading 3", 12, "黑体", 8, 4),
    ]:
        st = styles[name]
        set_style_font(st, east, "Times New Roman", size, bold=(name == "Heading 1"))
        st.font.color.rgb = BLACK
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.line_spacing = 1.2
        st.paragraph_format.left_indent = Cm(0)
        st.paragraph_format.first_line_indent = Cm(0)

    caption = styles.add_style("图表题", WD_STYLE_TYPE.PARAGRAPH)
    caption.base_style = normal
    set_style_font(caption, "宋体", "Times New Roman", 9, color=MUTED)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(3)
    caption.paragraph_format.space_after = Pt(8)
    caption.paragraph_format.keep_with_next = False

    table_caption = styles.add_style("表题", WD_STYLE_TYPE.PARAGRAPH)
    table_caption.base_style = normal
    set_style_font(table_caption, "宋体", "Times New Roman", 9, color=MUTED)
    table_caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    table_caption.paragraph_format.space_before = Pt(7)
    table_caption.paragraph_format.space_after = Pt(3)
    table_caption.paragraph_format.keep_with_next = True

    code = styles.add_style("代码-方案", WD_STYLE_TYPE.PARAGRAPH)
    code.base_style = normal
    set_style_font(code, "宋体", "Consolas", 8.5)
    code.paragraph_format.left_indent = Cm(0.6)
    code.paragraph_format.line_spacing = Pt(13)
    code.paragraph_format.space_before = Pt(3)
    code.paragraph_format.space_after = Pt(4)

    # 页眉页脚：封面不显示，正文页显示。
    section.different_first_page_header_footer = True
    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header_p.text = ""
    run = header_p.add_run(header_text)
    set_run_font(run, 8.5, color=MUTED)
    ppr = header_p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "CBD5E1")
    pbdr.append(bottom)
    ppr.append(pbdr)

    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run("第 ")
    set_run_font(run, 9, color=MUTED)
    add_page_field(footer_p, "PAGE")
    run = footer_p.add_run(" 页 / 共 ")
    set_run_font(run, 9, color=MUTED)
    add_page_field(footer_p, "NUMPAGES")
    run = footer_p.add_run(" 页")
    set_run_font(run, 9, color=MUTED)
    enable_update_fields(doc)
    return doc


def body(doc_or_cell, text: str, style="正文-方案", bold=False, color=INK, size=10.5,
         align=None, first_indent=True, keep_with_next=False):
    p = doc_or_cell.add_paragraph(style=style)
    if style != "正文-方案":
        first_indent = False
    if not first_indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "left":
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.keep_with_next = keep_with_next
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)
    return p


def bullets(doc, items: Iterable[str], level=0, style="正文-方案"):
    for item in items:
        p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
        p.paragraph_format.left_indent = Cm(0.74 + 0.55 * level)
        p.paragraph_format.first_line_indent = Cm(-0.35)
        p.paragraph_format.line_spacing = Pt(18)
        p.paragraph_format.space_after = Pt(1)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        # 去掉默认列表的蓝色
        p.paragraph_format.keep_together = True
        run = p.add_run(item)
        set_run_font(run, size=10.5, color=INK)


def numbered(doc, items: Iterable[str]):
    bullets(doc, items)


def code_block(doc, text: str):
    lines = text.strip("\n").splitlines()
    for i, line in enumerate(lines):
        p = doc.add_paragraph(style="代码-方案")
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(4 if i == 0 else 0)
        p.paragraph_format.space_after = Pt(5 if i == len(lines) - 1 else 0)
        p.paragraph_format.keep_together = True
        p.paragraph_format.keep_with_next = i < len(lines) - 1
        run = p.add_run(line if line else " ")
        set_run_font(run, size=8.5, east="宋体", latin="Consolas", color=RGBColor(30, 41, 59))
        # 浅灰底纹
        ppr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "F3F6FA")
        ppr.append(shd)


def add_table(doc, headers: Sequence[str], rows: Sequence[Sequence[str]],
              widths: Sequence[float] | None = None, font_size=8.8,
              header_fill="1E3A5F", header_color="FFFFFF",
              first_col_fill: str | None = None, center_cols: Sequence[int] = (),
              table_caption: str | None = None, zebra=True):
    if table_caption:
        cp = doc.add_paragraph(style="表题")
        r = cp.add_run(table_caption)
        set_run_font(r, size=9, color=MUTED)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.style = "Table Grid"
    table.allow_autofit = False
    # 页边距 16cm 内可用；宽度默认按 16cm 等比分配。
    if widths is None:
        widths = [16.0 / len(headers)] * len(headers)
    else:
        total = sum(widths)
        widths = [w * (16.0 / total) for w in widths]
    header_row = table.rows[0]
    set_repeat_header(header_row)
    set_row_cant_split(header_row)
    for j, h in enumerate(headers):
        cell = header_row.cells[j]
        cell.width = Cm(widths[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell, 70, 70, 70, 70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.05
        run = p.add_run(str(h))
        set_run_font(run, size=font_size, bold=True, color=RGBColor.from_string(header_color))
    for i, row in enumerate(rows):
        tr = table.add_row()
        set_row_cant_split(tr)
        fill = ("F3F7FC" if i % 2 == 0 else "FFFFFF") if zebra else "FFFFFF"
        for j, value in enumerate(row):
            cell = tr.cells[j]
            cell.width = Cm(widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, 60, 70, 60, 70)
            if j == 0 and first_col_fill:
                set_cell_shading(cell, first_col_fill)
            else:
                set_cell_shading(cell, fill)
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.08
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.keep_together = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (j in center_cols or j == 0) else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(value))
            set_run_font(run, size=font_size, color=INK, bold=(j == 0 and first_col_fill is not None))
    # 表格后留一点空隙
    sp = doc.add_paragraph()
    sp.paragraph_format.line_spacing = Pt(4)
    sp.paragraph_format.space_after = Pt(0)
    return table


def add_picture(doc, path: Path, width_cm=15.5, caption: str | None = None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    # Normal 样式是“固定 18 磅行距”；图片所在段落必须改成单倍/自动行高，
    # 否则图片会被固定行距裁切成一条细线。
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    if caption:
        cp = doc.add_paragraph(style="图表题")
        run = cp.add_run(caption)
        set_run_font(run, size=9, color=MUTED)


def page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)


def heading(doc, text: str, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(text)
    set_run_font(run, size={1: 16, 2: 14, 3: 12}[level], bold=(level == 1),
                 east="黑体", latin="Times New Roman", color=BLACK)
    return p


def note_box(doc, title: str, text: str, fill="EFF6FF", title_color=BLUE):
    """用 1x1 表格做浅色提示框。"""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell = t.rows[0].cells[0]
    cell.width = Cm(15.8)
    set_cell_shading(cell, fill)
    set_cell_margins(cell, 110, 160, 110, 160)
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = Pt(17)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(title + "　")
    set_run_font(run, size=10, bold=True, color=title_color)
    run = p.add_run(text)
    set_run_font(run, size=10, color=INK)
    # 去掉表格外框，保留底纹
    tbl_pr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)
    sp = doc.add_paragraph()
    sp.paragraph_format.line_spacing = Pt(4)
    return t


def new_document_with_cover(kind: str) -> Document:
    doc = configure_document("燕山大学 · 操作系统课程设计 · 三阶段计划书" if kind == "plan"
                             else "燕山大学 · 操作系统课程设计 · 三阶段设计方案")
    # 顶部留白
    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = Pt(16)
        p.paragraph_format.space_after = Pt(0)
    cover_title = "燕山大学课程设计说明书" if kind == "report" else "燕山大学课程设计计划书"
    for text, size, bold, before, after in [
        (cover_title, 20, True, 0, 8),
        ("《操作系统课程设计》", 20, True, 0, 10),
        ("题目：" + TITLE, 16, True, 0, 6),
        (SUBTITLE, 12.5, False, 0, 8),
        ("年级：2024 级", 14, False, 0, 12),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        set_run_font(run, size=size, bold=bold, east="黑体" if bold else "宋体",
                     color=INK)

    # 照片占位框
    photo = doc.add_table(rows=1, cols=1)
    photo.alignment = WD_TABLE_ALIGNMENT.CENTER
    photo.autofit = False
    cell = photo.rows[0].cells[0]
    cell.width = Cm(12.2)
    set_cell_shading(cell, "F8FAFC")
    set_cell_margins(cell, 420, 120, 420, 120)
    tr_pr = photo.rows[0]._tr.get_or_add_trPr()
    tr_height = OxmlElement("w:trHeight")
    tr_height.set(qn("w:val"), "2200")
    tr_height.set(qn("w:hRule"), "atLeast")
    tr_pr.append(tr_height)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run("项目组近期照片\n（粘贴处，可在 Word 中替换）")
    set_run_font(run, size=10.5, color=MUTED)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.1

    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.35
    run = p.add_run("开发小组名称：" + " " * 22 + "            小组负责人：")
    set_run_font(run, size=10.5, color=INK)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.25
    run = p.add_run("课题组成员：")
    set_run_font(run, size=10.5, color=INK)

    headers = (["姓名", "学号", "班级", "分工", "自我评分", "签字"]
               if kind == "report" else ["姓名", "学号", "班级", "分工"])
    rows = [["待填写", "待填写", "24 级  班", "待填写", "待填写", "待填写"] for _ in range(4)]
    if kind != "report":
        rows = [["待填写", "待填写", "24 级  班", "待填写"] for _ in range(4)]
    add_table(doc, headers, rows, widths=[2.1, 2.4, 2.5, 4.8, 1.9, 1.9] if kind == "report"
              else [2.2, 2.6, 2.7, 8.2], font_size=9, header_fill="DCE6F1",
              header_color="172337", zebra=False)

    for gap in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = Pt(13)
    for text in [f"指导教师：{TEACHERS}", "2026.12.25-2027.1.6",
                 "河北省一流课程《操作系统》实践环节"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        set_run_font(run, size=11 if text.startswith("指导教师") else 10.5, color=INK)
    page_break(doc)
    return doc


def add_manual_toc(doc, entries: Sequence[tuple[str, str]]):
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("目　录")
    set_run_font(run, size=16, bold=True, east="黑体", color=BLACK)
    for title, desc in entries:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = Pt(19)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(title)
        set_run_font(run, size=10.5, bold=True, color=INK)
        run = p.add_run("　　" + desc)
        set_run_font(run, size=10.5, color=MUTED)
    page_break(doc)


# ---------------------------------------------------------------------------
# 主报告：设计方案（V1 / V2 / V3）
# ---------------------------------------------------------------------------

def build_report():
    doc = new_document_with_cover("report")

    # 文档信息
    add_table(doc, ["项目", "内容"], [
        ["文档名称", "分页管理系统页面置换算法设计与实现——三阶段设计方案"],
        ["文档性质", "课程设计总体设计方案（可在实际开发中持续维护）"],
        ["当前基线", "V0.5 可运行原型：单进程、五算法同步、Swing 界面、CSV 导出"],
        ["目标版本", "V1 基础闭环版 → V2 全量达标版 → V3 创新冲优版"],
        ["唯一创新点", "多道程序共享内存与 PFF 自适应驻留集管理（PFF-WS）"],
        ["开发环境", "JDK 17+、Java Swing/AWT；目标平台 Windows / Linux，无第三方运行时依赖"],
        ["编制日期", TODAY],
    ], widths=[3.2, 12.8], font_size=9.2, header_fill="1E3A5F", first_col_fill="EAF1F8",
        table_caption="表 0-1  文档信息")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    run = p.add_run("摘　要")
    set_run_font(run, size=16, bold=True, east="黑体", color=BLACK)
    body(doc, "本方案面向操作系统课程设计题目“分页管理系统页面置换算法设计与实现”，提出一个可运行、可验证、可复现的三阶段增量实施方案。基础目标是用多线程同时模拟 FIFO、LRU、LFU、OPT 等页面置换算法，完成地址变换、TLB、缺页处理、物理地址与访问时间的统一建模，并用中文图形界面展示每一步状态；完整目标是把指导书的十项基本要求逐条闭环，并支持实验档案的保存、查询与重放；创新目标聚焦一个亮点——多个模拟进程共享有限物理帧，并采用 PFF（Page Fault Frequency，缺页频率）动态调整各进程驻留集，比较固定配额、全局置换和自适应配额在缺页、访问代价、公平性与抖动方面的差异。")
    body(doc, "方案坚持“正确性优先、核心与界面解耦、每版可运行、唯一亮点做深”的原则。V1 建立单进程实验主线；V2 补齐功能与质量门，做到需求追踪矩阵 10/10；V3 在 V2 不回归的前提下，把“多线程模拟实现”与“多道程序被模拟对象”区分开，形成真正的多道程序共享内存实验。本文同时给出架构、关键数据结构、时间模型、接口边界、测试口径、团队分工、12 天开发计划及风险应对，可直接作为课程设计计划书、说明书撰写和答辩准备的母稿。")
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(4)
    run = p.add_run("关键词：")
    set_run_font(run, size=10.5, bold=True, color=INK)
    run = p.add_run("请求分页；TLB；页面置换；多道程序；工作集；PFF；驻留集；Java Swing")
    set_run_font(run, size=10.5, color=INK)

    page_break(doc)
    add_manual_toc(doc, [
        ("摘要", "方案定位、目标、唯一创新点"),
        ("1  项目概述", "题目背景、项目主线、设计原则、现有基础"),
        ("2  三阶段迭代总体方案", "V1 / V2 / V3 的范围、质量门与回退策略"),
        ("3  需求分析与追踪矩阵", "十项基本要求、非功能需求与验收口径"),
        ("4  总体设计", "系统架构、模块职责、线程模型、关键数据与时间公式"),
        ("5  关键模块详细设计", "地址变换、置换模型、TLB、界面、档案、实验分析"),
        ("6  V1 / V2 实施与验收", "基础闭环与十项要求完整交付"),
        ("7  V3 创新 A：多道程序 PFF", "数据模型、调度、帧分配、实验与验收"),
        ("8  测试与质量保障", "单元、线程、界面、档案、实验与风险"),
        ("9  团队分工与开发计划", "角色、12 天计划、交付物与配置管理"),
        ("10  预期成果与总结", "三版成果、创新点与答辩表述"),
        ("参考文献", "课程指导书及操作系统经典资料"),
        ("附录 A  术语表", "关键术语的简短解释"),
        ("附录 B  提交前填写清单", "个人信息、照片、文件名与最终检查"),
    ])

    # 1 ---------------------------------------------------------------------
    heading(doc, "1  项目概述", 1)
    heading(doc, "1.1  题目与背景", 2)
    body(doc, "题目要求模拟一个请求分页管理系统。系统按字节编址，逻辑地址和物理地址均为 16 位，其中高 6 位为页号、低 10 位为页内偏移；一次内存访问 100 ns、一次 TLB 访问 10 ns、处理一次缺页平均 2000 ns；TLB 初始为空且容量足够大，驻留集初始固定为 3 页。地址转换时先查 TLB，未命中再查页表；缺页处理后返回原指令重新执行，即重新访问 TLB。")
    body(doc, "这个题目表面上是在比较几种页面置换算法，实际上覆盖了操作系统内存管理的一条完整链路：虚拟地址空间、页表、TLB、缺页处理、页面置换以及访问代价。题目中的多线程要求，是让不同算法各自在一个工作线程中推进，并同步显示结果；它是程序的并发实现手段，不等于被模拟系统已经具备多道程序。理解这一点，是后续确定创新方向的前提。")
    heading(doc, "1.2  项目到底要表达什么", 2)
    body(doc, "本项目的核心命题可以写成一句话：虚拟内存让进程“以为自己拥有独立而宽敞的地址空间”，但物理内存只有有限帧；硬件与操作系统通过页表和 TLB 把逻辑地址翻译为物理地址，内存不足时通过页面置换回收旧页，并通过帧分配策略在多个进程之间平衡资源。")
    code_block(doc, """程序访问逻辑地址
    ↓
TLB 快速翻译；未命中 → 查页表（可能再花一次内存访问）
    ↓
页在内存：得到物理帧 → 访问数据
页不在：缺页 → 按置换算法选受害者 → 装入新页 → 返回指令重执行
    ↓
多个进程共享物理帧时：每进程分多少帧？淘汰谁的页？
    ↓
工作集、驻留集、公平性、抖动、PFF 自适应调整（创新 A）""")
    body(doc, "因此，项目不是“四个算法谁缺页少”的单点比较，而是一个用可视化、可计量方式展示“地址空间—物理内存—缺页—置换—分配—公平性”关系的实验系统。V1/V2 建立的是单进程、多算法对照的主干；V3 的创新 A 则把研究对象从“一个地址流”扩展为“多个进程共享一个物理帧池”，让多道程序的内存竞争成为可观察、可量化的核心现象。")
    heading(doc, "1.3  设计目标与设计原则", 2)
    bullets(doc, [
        "正确性优先：所有结果先经过手算和自动化断言验证，再进入界面和花式展示；缺页、TLB 命中、物理地址、时间拆分必须自洽。",
        "增量交付：V1、V2、V3 每一版都是可运行、可演示的完整系统，不以“最后一口气集成”为策略。",
        "核心与界面分离：算法和模拟器不依赖 Swing，可在无界面环境做回归测试；界面只负责收集输入和展示快照。",
        "唯一亮点：只把多道程序 + PFF 自适应驻留集作为创新；不在同一版堆叠脏页感知、ARC、KSM、压缩等多个互不相关的新功能。",
        "可复现：固定输入、固定随机种子、固定算法并列规则；实验报告报告均值、标准差与样本数，而不是挑选一张截图。",
    ])
    heading(doc, "1.4  现有基础：V0.5 可运行原型", 2)
    body(doc, "目前已经存在一个可运行原型，作为本方案的起点和验证样例。原型采用 Java 17+ 的纯 JDK Swing/AWT，五套算法各自在独立工作线程中执行，每一步由 CyclicBarrier 对齐后刷新界面；已有手动输入、随机/工作集/顺序负载生成、可调帧数与时间参数、TLB 开关、暂停/继续、逐次明细、汇总柱状图、自动结论与 CSV 导出。")
    add_picture(doc, PROTOTYPE, 15.4, "图 1  现有 V0.5 原型运行界面（默认实验，用于说明基础与界面风格，不是最终验收截图）")
    add_table(doc, ["现有能力", "状态", "在三阶段中的定位"], [
        ["FIFO / LRU / LFU / OPT / CLOCK 单进程模拟", "已有", "V1 的核心验证对象；V2 再次回归"],
        ["TLB 开关、逐次时间拆分、物理地址", "已有", "V1 核心；V2 完善展示与导出"],
        ["五算法工作线程 + 步进屏障 + 暂停/继续", "已有", "V1 基础界面与 V2 稳定性测试"],
        ["随机/工作集/顺序负载生成", "已有初版", "V2 完善数量、范围、种子的可配置与可复现"],
        ["CSV 导出（配置 + 汇总 + 明细）", "已有初版", "V2 扩展为历史实验库、查询与重放"],
        ["单次自动结论", "已有初版", "V2 扩展为多样本/多参数实验与统计结论"],
        ["多道程序共享帧 + PFF", "未实现", "V3 的唯一创新 A"],
        ["程序内历史库重新载入/一键重放", "未实现", "V2 必须补齐（对应要求 9）"],
    ], widths=[6.3, 2.2, 7.5], font_size=8.8, first_col_fill="EAF1F8",
        table_caption="表 1-1  当前原型与三阶段的关系")
    note_box(doc, "文档口径：", "本报告是“设计方案”，不是最终结果报告。V3 的收益数值属于验收目标或待测问题，不会冒充已经完成的实验数据；现有原型的自检值只用于说明基线模型已能复现。")
    heading(doc, "1.5  范围边界与简化假设", 2)
    body(doc, "本课设不修改真实 Linux 内核，不要求真实硬件设备，也不实现文件系统或真实磁盘驱动。缺页处理时间 2000 ns、内存访问 100 ns、TLB 访问 10 ns 是题目给定的抽象时间常量；程序只在离散事件层面统计访问代价，不模拟流水线、缓存一致性或真实中断现场保存。V3 的 PFF 是操作系统内存管理离散事件模拟器的扩展，其结论用于比较策略趋势，不等同于真实机器上的绝对性能。")
    body(doc, "题目正文的 16 位地址设定与示例 2 的 5 位十六进制地址存在不一致。方案默认严格执行 16 位模式（6 位页号、10 位偏移）；另设 20 位扩展模式（10 位页号、10 位偏移）仅用于兼容示例 2 和讨论，并在说明书中声明这不是题目本意之外的偷偷改参。")

    # 2 ---------------------------------------------------------------------
    heading(doc, "2  三阶段迭代总体方案", 1)
    body(doc, "项目管理采用增量式迭代与阶段质量门。每个版本都保持“可构建、可运行、可演示、可回溯”；后一版只在前一版的出口条件满足后启动。相比一次性完成所有需求，这种划分可以尽早暴露算法/时间模型的错误，避免到最后才发现 GUI 与核心不匹配。")
    add_picture(doc, IMAGES / "fig1-roadmap.png", 15.5, "图 2  V1—V2—V3 增量交付路线与质量门")
    heading(doc, "2.1  三个版本的定位", 2)
    add_table(doc, ["版本", "目标/一句话", "核心范围", "出口判据（Definition of Done）"], [
        ["V1\n基础闭环版", "能跑通请求分页的核心计算", "单进程；手工默认序列；四算法独立线程；地址拆分、TLB、缺页计时；帧数/时间基础配置；基础中文界面；手算对照", "默认序列可复现：FIFO/LRU/LFU/OPT 的缺页数正确；TLB 开/关公式一致；五算法线程步号同步；程序无异常退出"],
        ["V2\n全量达标版", "十项基本要求逐条闭环", "手工/文件/随机三类输入；数量与范围可调；全部时间参数与速度；暂停/继续；GUI 完整；逐次物理地址/时间；历史档案保存/查询/重放；多组实验与自动结论", "需求追踪矩阵 10/10 有证据；异常输入不崩溃；历史记录重启后可读；两次复现一致；在另一台机器通过验收演练"],
        ["V3\n创新冲优版", "唯一亮点 A：多道程序 PFF", "两个模拟进程；独立页表/TLB/序列；共享物理帧池；轮转调度；固定配额/全局 LRU/PFF 三种配置；公平性/抖动统计与可视化", "V1/V2 回归全绿；PFF 实现与参数有记录；给出固定配额失效而 PFF 改善的可复现实例；报告含代价与边界条件"],
    ], widths=[2.2, 3.6, 5.7, 4.5], font_size=8.4, first_col_fill="EAF1F8",
        table_caption="表 2-1  三个版本的定位、范围与出口判据")
    heading(doc, "2.2  质量门与回退策略", 2)
    bullets(doc, [
        "质量门 G1（V1→V2）：核心自检通过；手工序列与程序输出一致；四算法线程确实独立且同步；基础界面无卡死。",
        "质量门 G2（V2→V3）：R01–R10 需求追踪矩阵全部为“完整”；历史实验在重启后可查询/重放；至少 3 组不同参数实验可以复现；在验收机器上验证。",
        "质量门 G3（V3 发布）：V1/V2 回归零失败；A 模式具备对照实验与自动统计；报告写清“改进的负载条件、代价和局限”。",
        "回退策略：V2 在预定截止时间未完成，则冻结 V1 作为保底提交，不启动 V3；V3 的 PFF 若不稳定，先保留“全局/局部置换对照”作为最小演示，再修 PFF，不修改基础模式。",
    ])
    heading(doc, "2.3  版本评估与范围控制", 2)
    body(doc, "每完成一个版本打 Git 标签或至少保存一份压缩备份（V1、V2、V3），并保留该版本的验收数据。V3 不再引入 KSM、内存压缩、脏页代价感知或 userfaultfd 等第二亮点；如果老师提出更高要求，应作为“未来工作”写入总结，而不是在提交前临时扩大范围。")

    # 3 ---------------------------------------------------------------------
    heading(doc, "3  需求分析与追踪矩阵", 1)
    heading(doc, "3.1  十项基本功能需求", 2)
    body(doc, "下表把指导书第 12–13 页的十项基本要求逐条编号。V1 负责建立可运行的基础闭环，V2 必须达到“完整”；两项内容相近的要求（驻留页数）合并追踪，但仍分别编号以证明无遗漏。")
    add_table(doc, ["编号", "指导书要求摘要", "V1 基础闭环", "V2 完整达标（验收证据）"], [
        ["R01", "建立多个线程，各执行一种置换算法，同时显示结果与每页存取时间", "四算法独立线程；每步同步；显示本次时间", "五算法（含 CLOCK）；完整时间账本；线程自检与界面同步截图"],
        ["R02", "手工输入序列、数据文件、随机序列；自动转换页号与物理帧，至少两种算法", "手工输入 + 内置默认序列；四算法", "三类输入均可；十六进制规范化；显示页号、帧号、物理地址；≥5 算法"],
        ["R03", "设定驻留页数、内存存取时间、缺页时间、TLB 时间及默认值；可暂停/继续", "默认值正确；帧数、三项时间可改；暂停/继续", "所有参数边界校验；速度可调；暂停在步边界生效；继续后结果与不暂停一致"],
        ["R04", "可设定随机序列的地址个数与地址范围", "空", "随机生成对话框：数量、最大地址、种子、负载类型；固定种子可复现"],
        ["R05", "可选择有 TLB / 无 TLB 模式", "开关 TLB；两种模式可运行", "两种模式均有汇总对照；时间公式与记录自洽"],
        ["R06", "可设置驻留内存页面个数", "帧数可调（与 R03 合并）", "1–10（核心支持至 64）边界；不同帧数实验曲线"],
        ["R07", "良好中文 GUI，展示算法当前运行情况与结果", "基础中文窗口：输入、开始、表格", "完整自适应界面：实时卡片、逐次明细、汇总柱状图、历史实验页"],
        ["R08", "给出各算法每次每页存取时间、每个逻辑地址的物理页号与内存地址", "显示本次耗时、帧、物理地址", "TLB/页表/缺页/重执行/数据五项拆分；CSV 导出；所有算法逐步记录"],
        ["R09", "保存实验输入和结果，可下次执行、随时查询", "单次 CSV 导出（初版）", "实验档案库：保存、列表查询、载入查看、一键重放；重启后可用"],
        ["R10", "完成多次不同设置实验，总结数据并得出结论", "单次运行自动结论（初版）", "实验矩阵批量运行；均值/标准差；图表与自动结论；可复现导出"],
    ], widths=[1.1, 4.7, 4.1, 6.1], font_size=8.1, first_col_fill="EAF1F8",
        center_cols=(0,), table_caption="表 3-1  十项基本要求的版本追踪矩阵（V1 基础 / V2 完整）")
    heading(doc, "3.2  非功能需求", 2)
    add_table(doc, ["类别", "要求", "检验方式"], [
        ["正确性", "同一输入下结果确定；页面位置、页表映射、TLB、时间记录保持一致；固定种子可复现", "断言测试、独立复算、默认与边界用例"],
        ["易用性", "中文界面；输入错误有明确提示；关键配置有默认值；无需命令行即可完成验收演示", "界面走查、非开发同学试用"],
        ["可移植性", "仅依赖 JDK 17+ 标准库，可在 Windows/Linux 运行；jar 启动；验收机可运行", "换机器启动、检查依赖"],
        ["性能", "常见 240 次访问瞬时运行；UI 不冻结；线程不泄漏、可正常退出", "计时、长时间运行观察、任务管理器"],
        ["可维护性", "核心/UI/存储分层；类职责单一；注释说明不变量与时间口径", "代码评审、结构检查"],
        ["可复现性", "实验档案带 schema 版本、参数、资源环境与算法并列规则", "重启后重放、导出报告"],
    ], widths=[2.2, 8.7, 4.9], font_size=8.8, first_col_fill="EAF1F8",
        table_caption="表 3-2  非功能需求")
    heading(doc, "3.3  用户角色与主要流程", 2)
    body(doc, "目标用户是课程设计验收教师和操作实验的学生。主流程为：打开程序→选择实验模式（单进程算法对比 / 多道程序 PFF）→加载示例或输入序列→设置帧数、TLB 与时间参数→开始并观察→暂停/继续或调整速度→实验结束查看摘要与结论→保存并以后查询。异常流程包括：空序列、非法十六进制、超出地址位宽、负时间、随机种子格式错误、打开损坏档案；系统必须给出可理解的提示，不能崩溃。")

    # 4 ---------------------------------------------------------------------
    heading(doc, "4  总体设计", 1)
    heading(doc, "4.1  分层架构", 2)
    body(doc, "系统采用“界面层—应用协调层—基础模拟层—分析/档案层”的分层结构。上层依赖下层，下层不反向依赖 Swing；所有跨层传递的核心数据使用不可变快照，避免后台线程修改对象时界面读到半更新状态。图 3 给出各模块职责与 V3 扩展接入点。")
    add_picture(doc, IMAGES / "fig2-architecture.png", 15.5, "图 3  系统总体架构：单进程基础主线与 V3 多道程序扩展解耦")

    heading(doc, "4.2  模块职责与接口边界", 2)
    add_table(doc, ["模块/类", "职责", "关键输入/输出", "所属版本"], [
        ["SimulationConfig", "保存一次实验的完整不可变输入并做合法性检查", "序列、地址位宽、帧数、TLB、三项时间、速度", "V1"],
        ["AddressUtils", "解析十六进制、校验范围、拆页号/偏移、拼物理地址", "文本→List<Integer>；地址→页号/偏移", "V1"],
        ["Policy", "五种置换策略的名称、类型、说明", "枚举值", "V1"],
        ["ReplacementModel", "一个算法实例的帧表、页→帧映射、命中更新、受害者选择与理由", "page/step/完整序列→帧、是否缺页、淘汰页、原因", "V1/V2"],
        ["PageSimulator", "组合置换、TLB、缺页重执行与时间账本", "每步访问 → StepRecord", "V1"],
        ["SimulationRunner", "为每个算法创建工作线程；步进屏障；暂停/继续；回调事件", "SimulationConfig → onTick/onFinished", "V1"],
        ["SimulationSummary", "从逐次 StepRecord 派生缺页率、TLB命中率、平均时间", "records → 汇总", "V1/V2"],
        ["WorkloadGenerator", "固定种子的均匀/工作集/顺序负载", "count/maxAddress/mode/seed → 地址序列", "V2"],
        ["AnalysisUtils", "把汇总转成可读结论，解释时间口径与相对 OPT 差值", "summaries/config → 文本", "V1初版/V2完善"],
        ["ExperimentStore", "CSV 导出；V2 扩展为实验档案的保存/查询/重放", "config、bundles → 文件；文件→档案", "V1初版/V2完整"],
        ["PageLabFrame / UiKit", "Swing 界面：配置、事件、卡片、表格、图表、样式", "用户操作↔Listener 回调", "V1基础/V2完整"],
        ["ProcessContext / SharedFramePool / PFFController", "V3 多道程序扩展：进程上下文、全局帧池、PFF 配额", "(pid,page)、窗口缺页率→配额/挂起", "V3"],
    ], widths=[4.1, 5.3, 4.5, 2.1], font_size=8.2, first_col_fill="EAF1F8",
        table_caption="表 4-1  模块职责、接口与版本归属")

    heading(doc, "4.3  运行流程与线程模型", 2)
    body(doc, "程序入口 Main 在 EDT（事件调度线程）中创建窗口。用户点击“开始”后，界面读取控件、构造 SimulationConfig，再创建 SimulationRunner；Runner 为每个算法建立一个置换工作线程，协调线程控制每一步的放行与汇总。每个算法拥有自己的 PageSimulator 与 ReplacementModel，算法之间不共享可变状态。")
    code_block(doc, """协调线程                         五个置换工作线程
   │
   ├─ 等待暂停/延时
   ├─ startGate（屏障） ─────→ 每个线程执行第 k 步
   │                          各自修改自己的帧与 TLB
   ├─ endGate（屏障） ←─────── 全部线程完成第 k 步
   │      收集五个快照 → Listener.onTick → EDT 刷新
   ├─ 进入第 k+1 步……
   └─ 全部完成 → Listener.onFinished(bundles)""")
    body(doc, "暂停/继续由 pauseLock 与 wait/notifyAll 实现：协调线程在每步前后检查暂停状态。由于所有工作线程在下一步的 startGate 等待，暂停不会破坏已完成的步骤。选择“每步一个屏障”而不是全程加锁，是为了让五个算法在同一逻辑步号展示结果，同时避免算法之间争用共享帧；V1/V2 仅在结果收集时共享只读快照。")

    heading(doc, "4.4  关键数据与不变量", 2)
    add_table(doc, ["数据对象", "关键字段", "必须保持的不变量/说明"], [
        ["SimulationConfig", "sequence、addressBits、frames、tlbEnabled、memoryNs、tlbNs、faultNs、stepDelayMs", "不可变；序列非空且不超位宽；帧数 1–64；时间合法"],
        ["ReplacementModel", "frames[]、pageToFrame、fifoQueue、lastUsed、frequency、clockReference/Hand", "每帧最多一页；pageToFrame 与 frames 内容一致；淘汰页的元数据被清理"],
        ["PageSimulator", "config、replacement、tlb、records、tlbHits/Misses、cumulativeNs", "TLB 足够大；淘汰页 TLB 项失效；缺页后重执行；每条记录的时间分项之和=本次总时间"],
        ["StepRecord", "policy、step、virtual、page、offset、frame、physical、tlbHit、fault、evicted、五项时间、累计、原因", "不可变；物理地址=frame×1024+offset；缺页/重执行时间按口径出现"],
        ["SimulationSummary", "steps、frames、faults、hits、tlbHits/Misses、totalNs", "从 records 派生；不能与明细矛盾；缺页率=缺页数/总访问数"],
        ["ExperimentArchive（V2）", "schemaVersion、id、createdAt、note、config、summaries、records、environment", "可查询、可重放；schema 变更要迁移；文件损坏可提示"],
    ], widths=[3.0, 6.4, 6.6], font_size=8.5, first_col_fill="EAF1F8",
        table_caption="表 4-2  关键数据对象与不变量")

    heading(doc, "4.5  时间模型与统计口径", 2)
    body(doc, "题目规定 TLB 访问 10ns、内存访问 100ns、缺页处理 2000ns；缺页处理已含更新 TLB 和页表的时间；处理完返回产生缺页的指令重新执行。按“TLB 命中后仍需访问一次数据内存”口径，每次访问拆分为 TLB 访问、页表访问、缺页处理、重新执行、数据访问五项。")
    add_table(doc, ["情形", "拆分与公式", "默认结果"], [
        ["TLB 命中", "TLB 访问 + 数据访问 = 10 + 100", "110ns"],
        ["TLB 未命中、页在内存", "TLB 访问 + 页表访问 + 数据访问 = 10 + 100 + 100", "210ns"],
        ["缺页、TLB 开启", "TLB访问 + 页表访问 + 缺页处理 + 重新执行TLB + 数据访问 = 10+100+2000+10+100", "2220ns"],
        ["关闭 TLB、页在内存", "页表访问 + 数据访问 = 100+100", "200ns"],
        ["关闭 TLB、缺页", "页表访问 + 缺页处理 + 重执行页表访问 + 数据访问 = 100+2000+100+100", "2300ns"],
    ], widths=[3.6, 9.3, 2.6], font_size=8.8, first_col_fill="EAF1F8",
        table_caption="表 4-3  访问时间拆分口径")
    body(doc, "在 TLB 初始为空且容量足够的理想模型下，每次装入页或查页表命中都会更新 TLB，淘汰页会立即删除 TLB 项；因此实际运行通常只出现 110ns（TLB 命中）或 2220ns（缺页后重执行），210ns 是公式上的一般情况，需 TLB 被清空或容量受限才会出现。这个说明必须在报告和答辩中主动解释，避免老师质疑“210 为什么从未出现”。")

    # 5 ---------------------------------------------------------------------
    heading(doc, "5  关键模块详细设计", 1)
    heading(doc, "5.1  地址解析与合法性检查", 2)
    body(doc, "输入文本支持空格、逗号、中文逗号、顿号、分号或换行作为分隔符，每个 token 可为 0E8AH、0x0E8A 或 0E8A（统一按十六进制解析）。解析后立即用 addressBits 检查范围；默认 16 位模式拒绝示例 2 的 5 位地址并提示切换 20 位兼容模式，避免悄悄截断导致错误结论。")
    code_block(doc, """page = address >>> 10             // 10 位页内偏移，右移得到页号
offset = address & 0x3FF         // 保留低 10 位
physical = frameIndex * 1024 + offset
// 例：0E8AH → page=3，offset=0x28A；若装入 frame 0 → physical=0x028A""")
    heading(doc, "5.2  ReplacementModel：一个算法的全部“记忆”", 2)
    body(doc, "ReplacementModel 同时维护 frames[]（按帧号展示）和 pageToFrame（快速查找），并维护各策略所需的元数据：FIFO 队列、LRU 上次访问步号、LFU 访问次数、OPT 所需未来序列、CLOCK 访问位与指针。每次访问只有两种分支：命中时只更新元数据；缺页时有空闲帧就装入，否则先选受害者并清理其元数据。")
    code_block(doc, """access(page, step, sequence):
    references++
    if page in pageToFrame:
        onHit(page, frame, step); return hit
    faults++
    if there is a free frame: slot = first free frame
    else:
        victim = chooseVictim(...)
        reason = explainVictim(...)      // 必须在删除元数据前生成
        slot = remove victim; clear its metadata
    frames[slot] = page; pageToFrame.put(page, slot)
    init metadata; return {slot, victim, fault, reason}""")
    add_table(doc, ["策略", "命中时做什么", "缺页且满时选谁", "本项目并列规则"], [
        ["FIFO", "不改变队列", "fifoQueue 队首页（最早进入）", "唯一；无并列"],
        ["LRU", "lastUsed=当前步", "lastUsed 最小者", "并列取页号较小者"],
        ["LFU", "frequency+1", "驻留期间 frequency 最小者", "并列取 lastUsed 更小者，再取页号小者；重新装入计数清 1"],
        ["OPT", "仅更新记录", "从下一访问起，最晚使用或永不再用", "同时永不再用取页号小者；需未来信息，只作参照"],
        ["CLOCK", "对应访问位=true", "从 clockHand 起清 1 后遇到 0 的页", "确定性循环扫描；扩展算法"],
    ], widths=[1.6, 3.0, 6.5, 4.9], font_size=8.4, first_col_fill="EAF1F8",
        table_caption="表 5-1  五种策略的命中行为与受害者选择规则")
    heading(doc, "5.3  TLB、缺页重执行与逐次记录", 2)
    body(doc, "PageSimulator 每次访问先记住 TLB 是否命中，再调用 ReplacementModel；若淘汰了页，必须从 TLB 删除，否则旧翻译会指向错误帧。随后按表 4-3 合成时间，生成不可变 StepRecord。记录同时包含每次每个算法的本次耗时、累计耗时、物理地址和判定理由，直接覆盖要求 R08；逐次明细表与 CSV 只是它的两种展示方式。")
    heading(doc, "5.4  界面结构与 EDT 安全", 2)
    body(doc, "PageLabFrame 只负责界面组合和事件处理：左侧为配置区，右侧为“实时沙盘—逐次明细—对比与结论”；V2 再增加“历史实验”。Listener 回调在工作线程上发生，UI 用 SwingUtilities.invokeLater 把 applyTick/applyFinished 投递到 EDT。算法线程不直接触碰 Swing 组件。布局使用 BorderLayout、GridLayout、BoxLayout 与可滚动面板，窗口尺寸按照屏幕工作区自适应，避免在教师机小屏上裁切。")
    heading(doc, "5.5  V2 实验档案：保存、查询与重放", 2)
    body(doc, "要求 R09 不能只停留在“导出一个 CSV”。V2 需要设计自描述的实验档案：每条记录包含 schemaVersion、唯一 id、创建时间、备注、完整 config（含随机种子/地址模式/时间）、每个算法的汇总、逐次 records、FIFO/LRU 等并列规则版本、程序版本与运行环境。默认保存在程序的 experiments 目录；界面提供历史列表（可按备注/模式/时间筛选）、详情查看、一键重放和导出。")
    add_table(doc, ["阶段", "动作", "数据流向"], [
        ["保存", "实验完成或手动保存；生成 id 与时间戳，写入一个自包含档案（JSON 为主；明细可另存 CSV）", "config + bundles → ExperimentArchive → experiments/"],
        ["查询", "启动时扫描目录建立索引；显示备注、模式、日期、平均缺页、TLB 命中率", "目录 → 历史列表；损坏文件隔离并提示"],
        ["查看", "读取档案直接还原汇总/逐次表/结论，不依赖重新运行", "archive → 展示模型"],
        ["重放", "以原 config（同种子、同参数）重新运行；比较重放结果与存档的关键字段", "archive.config → 新 Runner → 结果比较"],
    ], widths=[1.6, 10.4, 4.0], font_size=8.8, first_col_fill="EAF1F8",
        table_caption="表 5-2  V2 实验档案的保存、查询、重放闭环")
    body(doc, "实现上可以不引入第三方 JSON 库：用纯 JDK 写一个小型 JSON 读写器，或先用“配置文件 + CSV 明细”满足闭环，再升级为 JSON。关键是输入/输出和结果必须一起持久化、重启后可读、同配置可重放且关键结果一致。档案格式要带 schemaVersion，未来 V3 的多进程模式可扩展而不破坏旧档案。")
    heading(doc, "5.6  实验矩阵与自动结论", 2)
    body(doc, "V2 要求 R10 的“多次不同设置”可通过批量实验器完成：固定若干变量组合（例如帧数 1/2/3/4/5、TLB 开/关、均匀/工作集/顺序负载、若干固定种子），并行或串行运行同步核心，汇总每组每算法的平均缺页、缺页率、总时间、标准差。界面提供表格和折线/柱状图，自动指出观察到的趋势，但不能用单一随机种子下结论。")

    # 6 ---------------------------------------------------------------------
    heading(doc, "6  V1 / V2 实施与验收", 1)
    heading(doc, "6.1  V1：基础闭环版", 2)
    body(doc, "V1 的唯一目标是证明核心计算正确且多线程展示成立。允许界面朴素，但不能跳过时间与 TLB 正确性；V1 不承诺全部十项功能，未完成项必须在追踪矩阵中标明并进入 V2 待办。")
    add_table(doc, ["工作包", "任务", "产出/验收"], [
        ["W1-1", "地址解析/校验与十六进制格式化；页号/偏移/物理地址运算", "0E8A→P3/0x28A 等手算一致；越界报提示"],
        ["W1-2", "ReplacementModel 的 FIFO；再补 LRU、LFU、OPT；明确并列规则", "默认序列缺页 FIFO=6、LRU=5、LFU=5、OPT=5"],
        ["W1-3", "PageSimulator：TLB、淘汰失效、缺页重执行、五项时间与累计", "TLB 开：FIFO=13540ns、LRU=11430ns；关：LRU=12100ns；分项求和一致"],
        ["W1-4", "每算法一个工作线程；CyclicBarrier 同步；基础暂停/继续", "每步 tick=4/5 条、步号一致；暂停有效；无共享帧"],
        ["W1-5", "最小 Swing 界面：输入、帧数、开始/暂停、表格/摘要", "默认实验可完整点击演示；UI 不冻结"],
        ["W1-6", "核心自检 + 手工对照 + 线程自检", "无界面回归通过；V1 备份/标签"],
    ], widths=[1.3, 9.2, 5.5], font_size=8.6, first_col_fill="EAF1F8",
        table_caption="表 6-1  V1 基础闭环工作包")
    heading(doc, "6.2  V2：十项要求完整版", 2)
    body(doc, "V2 是对照表 3-1 的补全与质量加固，不是重写。V1 核心不动，主要增量在输入、参数、完整界面、档案和实验分析。")
    add_table(doc, ["工作包", "对应要求", "任务与验收"], [
        ["W2-1 输入补全", "R02/R04", "文件载入（txt/csv）、随机生成对话框（数量/最大地址/种子/负载模式）；非法输入不崩溃；固定种子两次生成完全一致"],
        ["W2-2 参数与交互", "R03/R05/R06", "全部时间参数、帧数、TLB 开关、播放速度；暂停在步边界生效；边界值测试"],
        ["W2-3 完整 GUI", "R07/R08", "实时卡片、逐次明细、汇总柱状图、自动结论；中文显示无截断；窗口自适应；每步物理地址与分项耗时齐全"],
        ["W2-4 实验档案", "R09", "保存/列表/查看/重放/导出闭环；重启后记录仍在；损坏档案提示；同一 config 重放一致"],
        ["W2-5 实验矩阵", "R10", "批量设置实验；多随机种子统计；输出组表/图表；自动结论列出均值/标准差与适用条件"],
        ["W2-6 质量加固", "全部", "全量回归、长时间运行、换机验证、使用说明/README；需求矩阵 10/10 逐项留证据"],
    ], widths=[2.4, 1.9, 11.7], font_size=8.6, first_col_fill="EAF1F8",
        table_caption="表 6-2  V2 增量工作包与要求对应")
    heading(doc, "6.3  V1/V2 关键验收用例", 2)
    add_table(doc, ["编号", "输入/操作", "预期结果（用于核对实现）"], [
        ["T01", "默认序列，3 帧，TLB 开，默认时间", "页号 3,2,1,3,4,1,3,5；FIFO 6 缺页/13540ns；LRU 5/11430ns；LFU 5/11430ns；OPT 5/11430ns；CLOCK 6/13540ns"],
        ["T02", "默认序列，3 帧，TLB 关", "LRU 5 缺页、0 TLB 命中、总 12100ns；FIFO 6 缺页、2 次页命中、总 14200ns（6×2300+2×200）"],
        ["T03", "序列 1,2,3,4,1,2,5,1,2,3,4,5，3/4 帧，TLB 关，FIFO", "3 帧 9 缺页；4 帧 10 缺页：检查 Belady 异常"],
        ["T04", "示例 2 的 53245H 等 9 个地址，16 位", "拒绝并提示切换 20 位模式；切至 20 位后可解析；均为 9 个不同页、3 帧下均 9 次缺页"],
        ["T05", "载入文本文件含非法 token；空序列；时间输入非法", "界面提示明确、程序不崩溃、已有结果不被破坏"],
        ["T06", "运行中暂停 1 秒再继续", "暂停后 tick 不再增加；继续后到达总步数；结果与从头不暂停一致"],
        ["T07", "保存实验→关闭程序→重开→查询→重放", "历史列表能找到；详情可看；重放关键字段与存档一致"],
        ["T08", "多组帧数/种子批量实验", "输出每组汇总、均值和标准差；结论与数据一致，不写死"],
    ], widths=[1.1, 5.3, 9.6], font_size=8.3, center_cols=(0,), first_col_fill="EAF1F8",
        table_caption="表 6-3  V1/V2 关键验收用例")
    # 7 ---------------------------------------------------------------------
    heading(doc, "7  V3 创新 A：多道程序共享内存与 PFF 自适应驻留集", 1)
    heading(doc, "7.1  选择理由与范围", 2)
    body(doc, "只做一个亮点时，选择 PFF-WS。原因有三：第一，它直击指导书“突出表现多道程序运行的特点”；第二，它把页面置换和帧分配这两个容易混淆的层次分开，具有足够的操作系统理论深度；第三，它可以用纯模拟实现，不依赖真实内核或硬件，适合在课程周期内完成并稳定演示。")
    body(doc, "V3 的唯一亮点是：多个模拟进程各有独立页表、TLB 与访问序列，共享一个有限的全局物理帧池；系统比较固定配额局部置换、全局置换和 PFF 自适应配额。PFF 根据近期缺页率动态增减每个进程的驻留帧；若所有进程的需求超过总帧数，则挂起缺页最严重的进程以降低多道程序度。V3 不再加入 KSM、脏页回写、压缩、大页等第二创新。")
    heading(doc, "7.2  为什么多线程不等于多道程序", 2)
    add_table(doc, ["层面", "是什么", "本项目中的例子", "说明"], [
        ["实现层：线程", "程序自身的并发执行流，用于实现并行模拟/界面", "FIFO 线程、LRU 线程…五个置换工作线程", "V1 就有；解决“怎么运行程序”"],
        ["被模拟的 OS 层：多道程序", "多个进程同时驻留内存、各自有地址空间并共享物理资源", "P1、P2 两个模拟进程，各有页表/TLB/访问序列，共享全局帧池", "V3 新增；解决“模型里有什么对象和冲突”"],
    ], widths=[3.0, 4.6, 4.5, 3.9], font_size=8.6, first_col_fill="EAF1F8",
        table_caption="表 7-1  实现层多线程与被模拟多道程序的区别")
    body(doc, "V1/V2 中五个线程“各跑各的算法”，互不影响；V3 中即使只选择一个置换策略，多个进程也会因为共享帧而互相影响：P2 缺页可能淘汰 P1 的热页，使 P1 下次缺页。这种相互干扰及 OS 的配额/挂起决策，才是多道程序内存管理的核心。")
    heading(doc, "7.3  新增对象与数据关系", 2)
    add_picture(doc, IMAGES / "fig3-pff.png", 15.5, "图 4  多道程序共享帧池与 PFF 控制器数据流（创新 A）")
    add_table(doc, ["对象", "主要字段/方法", "职责"], [
        ["ProcessContext", "pid、名称、访问序列、游标、页表映射、TLB、配额 q_i、窗口统计（accesses、faults）", "表示一个被模拟进程，拥有独立地址空间；统计自己的缺页"],
        ["PageKey", "pid + pageNo", "区分不同进程的相同页号；P1 的 P3 与 P2 的 P3 不同"],
        ["Frame", "frameId、ownerPid、pageNo、loadStep、lastUsedStep（可选计数）", "表示全局物理帧；在任何时刻只能属于一个进程的一页"],
        ["SharedFramePool", "frames[0..F-1]、freeFrames、按 pid 的驻留页集合", "分配/回收帧；保证总驻留帧 ≤ F；提供全局候选页"],
        ["GlobalReplacement", "全局 LRU/CLOCK 的元数据", "在全部驻留页中选受害者；实现“跨进程干扰”基线"],
        ["LocalReplacement", "每进程自己的帧集合/配额", "只在所属进程内选择受害者；实现固定配额/局部置换基线"],
        ["PFFController", "windowSize W、高阈值 H、低阈值 L、min/max 配额、窗口计数", "按窗口缺页率加帧/收帧/挂起/恢复；记录决策轨迹"],
    ], widths=[3.4, 7.1, 5.5], font_size=8.4, first_col_fill="EAF1F8",
        table_caption="表 7-2  V3 新增数据对象及职责")
    heading(doc, "7.4  调度器与三种对照策略", 2)
    body(doc, "先采用最简单的轮转调度器：每个调度片依次让 P1、P2 各执行一次访问，形成 (pid, 逻辑地址) 的总访问序列。V3 最小版固定使用 LRU（或 CLOCK）作为页内替换算法，以便把“帧分配策略”的收益从“置换算法差异”中隔离出来；V1/V2 的五算法对照仍保留在单进程模式。")
    add_table(doc, ["配置", "内存分配", "受害者范围", "想观察的效应"], [
        ["C1 固定配额局部 LRU", "事先等分，例如 3+3；每进程配额不变", "只在本进程帧中选 LRU 受害者", "无共享、可预测；当工作集与配额不匹配时浪费或抖动"],
        ["C2 全局 LRU", "不固定配额，全部帧共享", "在全部进程驻留页中选 LRU", "可借用帧，但扫描/高缺页进程可能冲掉他人热页，公平性差"],
        ["C3 PFF 自适应配额", "总帧固定；配额 q_i 随窗口缺页率动态调整（每进程至少 1 帧，合计≤F）", "局部置换：在各进程自己的配额内选受害页；挂起则释放该进程全部帧", "对需求差异自适应，降低总缺页和抖动，改善公平性"],
    ], widths=[3.2, 4.2, 4.0, 4.6], font_size=8.5, first_col_fill="EAF1F8",
        table_caption="表 7-3  V3 的三种帧分配/置换配置")
    heading(doc, "7.5  PFF 控制器设计", 2)
    body(doc, "PFF 不使用未来信息；它只根据最近一个统计窗口的缺页行为判断进程对帧的需求。每个窗口包含固定次数 W 的全局访问（也可按每进程访问数定义，须全报告统一）；窗口结束时，对每个活跃进程计算窗口缺页率 f_i = 窗内缺页数 / 窗内访问数。")
    code_block(doc, """每个统计窗口结束时（参数 W、H、L 可配置，先验初值仅作演示调参）：
  对每个活跃进程 Pi：
      f_i = faults_i / accesses_i
  需求增加者：f_i > H     → 需要 +1 帧
  可回收者：  f_i < L 且 q_i > 1 → 可 -1 帧

  1) 先满足“需求增加者”：从空闲帧池分配；没有空闲时，从可回收者
     （优先缺页率最低、回收后仍 ≥1）转 1 帧；若仍不足，暂不扩。
  2) 对可回收者：若无人需要，回收到空闲池，保持下限 1 帧。
  3) 压力仍无法缓解（连续窗口高缺页且无可回收帧）：
     选择缺页率最高/近窗缺页最多的进程挂起，释放其帧回全局池；
     下一窗口开始前尝试恢复（每进程最低配额 1 帧），恢复后重新计窗。
  4) 记录每次决策：窗口号、各进程 f_i、配额变化、挂起/恢复原因。

注意：H/L/W 是实验参数，不是题面给定值；必须做敏感性实验并在报告中声明。""")
    bullets(doc, [
        "配额下限为 1、上限为 F-(活跃进程数-1)，总配额始终不超过 F；不得通过“增加总物理帧”作弊。",
        "固定配额基线应与 PFF 使用相同总帧数、相同访问序列和相同页内 LRU 规则。",
        "窗口缺页率只统计该窗口内实际执行的访问；进程被挂起期间不计入缺页率，恢复后重新开始新窗口。",
        "避免饥饿：不能无限期只暂停同一个进程；报告中把“挂起时间、恢复次数”作为公平性指标的一部分。",
        "V3 最小版可先只实现步骤 1–2（加帧/回收）；挂起/恢复是在“总需求 > 总帧”场景下才启用的增强。",
    ])
    heading(doc, "7.6  实验设计与指标", 2)
    add_table(doc, ["实验", "场景设置", "对比", "主要指标/预期结论"], [
        ["E1 最小收益", "P1 工作集 2 页（热 A、B），P2 工作集 4 页（C–F）；总帧 6", "C1 固定 3+3、C2 全局 LRU、C3 PFF", "固定配额下 P2 只有 3 帧持续缺页；PFF 把 P1 闲置的 1 帧调给 P2，预期 P2 缺页下降、总缺页/EAT 下降"],
        ["E2 过载与公平", "P1 工作集 4 页、P2 工作集 4 页；总帧 6（总需求 > 总帧）", "C2 全局 LRU vs C3 PFF（含挂起）", "全局 LRU 可能两边都抖；PFF 挂起一个进程降低抖动，但被挂起进程完成更晚——报告必须讨论代价和公平"],
        ["E3 工作集不平衡", "P1 小热集、P2 大顺序扫描；总帧固定 6", "C1、C2、C3", "全局 LRU 下 P2 扫描可能淘汰 P1 热页；PFF 需判断谁更值得帧，检查总吞吐与最差进程"],
        ["E4 参数敏感性", "同一负载，改变 H/L/W；重复多个随机种子", "PFF（不同参数）", "报告平均值/标准差；防止只在某一组阈值碰巧好；同时记录挂起次数/恢复代价"],
    ], widths=[1.6, 5.3, 3.7, 5.4], font_size=8.3, first_col_fill="EAF1F8",
        table_caption="表 7-4  V3 PFF 实验矩阵")
    add_table(doc, ["指标", "定义/用途"], [
        ["总缺页数、总 EAT", "整体开销；EAT 仍用项目统一时间公式（或说明扩展时间模型）"],
        ["每进程缺页数/缺页率", "判断 PFF 是否真的帮助了高需求进程，是否伤害了低需求进程"],
        ["公平性", "每进程缺页数的极差（max-min）或方差；越小越公平"],
        ["抖动次数", "连续窗口缺页率超过高阈值的次数/持续长度；PFF 应减少"],
        ["多道程序度/活跃进程数", "挂起时降低；用于展示中级调度；不能只追求缺页而忽略完成时间"],
        ["挂起/恢复次数与总挂起时长", "PFF 的额外代价；与吞吐/公平一起报告"],
        ["可复现性", "每实验记录种子、W/H/L、输入、总帧数；跑多个种子并报告均值与标准差"],
    ], widths=[4.0, 12.0], font_size=8.7, first_col_fill="EAF1F8",
        table_caption="表 7-5  V3 指标与口径")
    heading(doc, "7.7  验收判据与完成边界", 2)
    bullets(doc, [
        "基础不退化：V1/V2 的模式、数据结构与测试保持不变，五算法单进程结果仍通过全部回归。",
        "P1/P2 独立地址空间：同页号在不同进程中映射到不同 Frame，页面不出错、不串页；全局总帧≤F。",
        "全局 LRU 至少能展示一次“一个进程缺页淘汰另一个进程的页”的事件，并在日志里可查。",
        "固定配额基线确实被 PFF 改进：在 E1 的明确设定下，多随机种子平均总缺页或总 EAT 降低；若没降低，如实分析并调整参数，不修改数据。",
        "PFF 决策可解释：界面/日志显示每次加帧、收帧、挂起、恢复的窗口与原因。",
        "完成报告中 A 的边界与不足：如参数敏感性、PFF 只基于缺页率而非完美工作集预测、挂起影响公平等。",
    ])

    # 8 ---------------------------------------------------------------------
    heading(doc, "8  测试与质量保障", 1)
    heading(doc, "8.1  测试分层", 2)
    add_table(doc, ["层次", "对象", "方法/工具", "退出条件"], [
        ["单元测试", "AddressUtils、ReplacementModel、PageSimulator、Summary、WorkloadGenerator", "无 JUnit 也可用自检 main + 断言；手算对照", "所有断言通过；默认/示例/边界一致"],
        ["组件线程测试", "SimulationRunner", "5 线程、每步 tick、暂停/继续、异常传播", "总 tick=长度；每 tick 算法不重不漏；暂停不增加"],
        ["界面冒烟", "PageLabFrame", "程序内自动运行默认实验并抓取各页签截图；人工检查", "启动无异常；结果表/图与核心一致；小屏可滚动"],
        ["档案测试", "ExperimentStore + 历史查询", "保存→重启→查询→重放→字段比对", "R09 全流程可演示"],
        ["验收/回归", "完整需求", "按表 3-1 与表 6-3 逐项演示；换机复测", "R01–R10 全通过；V3 后重新跑一遍"],
    ], widths=[2.3, 5.0, 5.4, 3.3], font_size=8.5, first_col_fill="EAF1F8",
        table_caption="表 8-1  测试层次与退出条件")
    heading(doc, "8.2  确定性用例与回归基线", 2)
    body(doc, "默认序列 0E8AH、0AF4H、0577H、0DBAH、12C5H、07EAH、0C58H、1496H，3 帧、TLB 开、默认时间下，页号为 3,2,1,3,4,1,3,5。下表为 V0.5 原型已通过的核心结果，可作为 V1 验收基线。")
    add_table(doc, ["算法", "缺页次数", "TLB 命中", "总耗时(ns)", "平均(ns/次)"], [
        ["FIFO", "6", "2", "13540", "1692.50"],
        ["LRU", "5", "3", "11430", "1428.75"],
        ["LFU", "5", "3", "11430", "1428.75"],
        ["OPT", "5", "3", "11430", "1428.75"],
        ["CLOCK", "6", "2", "13540", "1692.50"],
    ], widths=[2.0, 2.5, 2.2, 3.0, 3.0], font_size=8.8, center_cols=(0, 1, 2, 3, 4),
        first_col_fill="EAF1F8", table_caption="表 8-2  默认序列基线（V0.5 已验证）")
    body(doc, "注意：这一个小序列中 LRU/LFU/OPT 恰好同分，并不能说明三者等价；必须再使用示例 1、工作集负载、不同帧数和多种子做对照。示例 1 默认 3 帧时 OPT 缺 6 次、其余算法 7 次；FIFO 的 Belady 异常序列 1,2,3,4,1,2,5,1,2,3,4,5 在 3 帧/4 帧时分别缺 9/10 次。")
    heading(doc, "8.3  缺陷与风险台账", 2)
    add_table(doc, ["风险/缺陷", "触发场景", "影响", "预防/应对"], [
        ["Tie-break 不稳定", "LRU/LFU/OPT 多候选并列；HashMap 遍历顺序变化", "跨平台/跨版本结果不同", "显式规定并列规则并测试；不依赖哈希遍历"],
        ["淘汰页未清 TLB", "替换后再次访问刚淘汰页", "TLB 假命中，物理地址错误", "每次淘汰都 tlb.remove；覆盖该路径测试"],
        ["线程直接更新 UI", "工作线程调用 Swing setText/模型", "界面闪烁/异常/数据错乱", "只发不可变 Tick；UI 用 invokeLater"],
        ["暂停竞争", "暂停与下一 tick 同时发生", "暂停后多走一步/丢失信号", "在步前后等待 pauseLock；测试暂停计数"],
        ["悬空边界", "帧数 0/超过容量、大地址、空输入、负数时间", "崩溃或错误结果", "配置构造统一校验；边界用例"],
        ["档案不可读/版本变化", "schema 升级、部分写入、手工删文件", "历史丢失/程序崩", "schemaVersion、写入完整性校验、损坏文件隔离提示"],
        ["V3 范围膨胀", "同时加 KSM/脏页/ARC", "多头开工，基础与创新均完不成", "质检门；V3 只做 A；新想法写“未来工作”"],
        ["实验结果挑选", "只展示有利种子/截图", "结论不可信，被老师追问", "预注册指标；多种子均值±标准差；保留原始 CSV"],
    ], widths=[3.0, 4.3, 3.7, 5.0], font_size=8.3, first_col_fill="EAF1F8",
        table_caption="表 8-3  主要风险与预防措施")

    # 9 ---------------------------------------------------------------------
    heading(doc, "9  团队分工与开发计划", 1)
    heading(doc, "9.1  角色分工（3–4 人组）", 2)
    body(doc, "下表按 4 人组设计；若实际为 3 人，可将 D 的界面与文档拆分给 A、B、C，但每项交付都必须有负责人。姓名、学号、班级需由小组填写；表中括号内容为角色说明。")
    add_table(doc, ["角色", "姓名/学号", "主责", "必须产出"], [
        ["组长 / 核心算法", "待填写", "地址变换、置换模型、TLB/时间口径、汇总正确性", "核心模块源码与自检、时间模型说明"],
        ["并发与界面", "待填写", "工作线程与屏障、暂停/恢复、Swing 界面与 EDT 刷新", "线程自检、可用界面、交互演示"],
        ["档案与实验", "待填写", "随机/文件输入、历史档案、查询重放、批量实验与统计", "CSV/档案、实验矩阵、图表与结论"],
        ["测试与文档", "待填写", "测试用例、换机验证、说明书/PPT、演示脚本；协助 V3 观察记录", "需求追踪矩阵、验收证据、最终材料"],
    ], widths=[3.0, 2.0, 6.3, 4.7], font_size=8.6, first_col_fill="EAF1F8",
        table_caption="表 9-1  角色分工与交付责任")
    heading(doc, "9.2  12 天开发日计划", 2)
    body(doc, "按 2026-12-26 晚至 2027-01-06 安排，严格遵守指导书 1 月 5 日预验收、1 月 6 日验收的节点。若某日任务未完成，顺延时先保 G1/G2，不牺牲 V2 合格线去追 V3。")
    add_table(doc, ["日期", "主要任务", "当日产出/检查"], [
        ["12/26 晚", "定稿本方案；冻结题目与范围；清点 V0.5 原型与测试；建立 V1/V2/V3 备份约定", "方案版本 v1.0；需求矩阵；任务看板"],
        ["12/27", "V1：地址/配置；FIFO/LRU/LFU/OPT 核心；默认序列手算对照", "核心自检通过；默认缺页 6/5/5/5"],
        ["12/28", "V1：TLB 开关、缺页重执行、时间账本；线程同步与基础界面；V1 质量门", "V1 可运行演示；G1 通过并备份"],
        ["12/29", "V2：文件/随机输入、数量/范围/种子；参数与暂停/继续", "R02/R04/R03 演示；边界测试"],
        ["12/30", "V2：完整实时界面、逐次明细、图表与自动结论", "R07/R08 验收；小屏适配"],
        ["12/31", "V2：实验档案保存/查询/载入/重放；故障档案提示", "R09 闭环；重启测试"],
        ["1/1–1/2", "V2：批量实验矩阵、统计与图表；全量回归；V2 质量门", "需求矩阵 10/10；G2 通过；备份 V2"],
        ["1/3", "V3：ProcessContext/PageKey/SharedFramePool；轮转调度；全局 vs 固定局部 LRU", "双进程共享帧可跑；跨进程淘汰日志"],
        ["1/4", "V3：PFF 控制器（窗口、阈值、加收帧、挂起/恢复）；E1–E3 实验；V3 质量门", "PFF 与基线对照；图/指标；锁定功能"],
        ["1/5", "最终回归；性能/稳定性；说明书、PPT、演示脚本；预验收申请/补漏", "提交材料齐套；换机预演；G3"],
        ["1/6", "现场验收/答辩；按反馈记录问题与修改；最终成果打包提交", "软件、源码、说明书、PPT、原始数据一致"],
    ], widths=[1.7, 8.1, 6.2], font_size=8.3, center_cols=(0,), first_col_fill="EAF1F8",
        table_caption="表 9-2  12 天开发日计划")
    heading(doc, "9.3  交付物与配置管理", 2)
    bullets(doc, [
        "源码：按包组织的 Java 工程、构建脚本、README、运行截图；不得只交一堆无说明的类文件。",
        "可运行版本：dist/PageLab.jar（或课程允许的带运行时的独立包）；V1、V2、V3 各留一个压缩备份；最终提交以 V3 为准。",
        "文档：本设计方案、实际说明书、测试报告、原始实验 CSV/图、需求追踪矩阵、答辩 PPT。",
        "版本控制：至少保存 v1.0/v2.0/v3.0 三个标签；每次发布记录已知问题；个人分工与自评分按指导书要求填写。",
    ])

    # 10 --------------------------------------------------------------------
    heading(doc, "10  预期成果与总结", 1)
    body(doc, "本项目预期形成三个递进且都可运行的成果。V1 证明我们真正理解了请求分页的地址变换、TLB、缺页与置换逻辑；V2 证明我们可以把一个交互式操作系统模拟器做到十项要求完整、数据可查询、实验可复现；V3 把研究对象从“一个地址流”扩展到“多道程序共享物理内存”，以 PFF 自适应驻留集作为唯一创新点，展示操作系统的资源分配、工作集、公平性与抖动控制。")
    body(doc, "创新点可以准确表述为：在保留多线程多算法单进程对照的基础上，新增多道程序共享帧模式；每个模拟进程拥有独立页表/TLB/访问序列，共享有限帧池；通过轮转调度交织访问，比较固定配额局部置换、全局置换和 PFF 自适应配额，并以总缺页、EAT、每进程缺页公平性、抖动次数和挂起代价评价策略。其价值不在于“又写了一个新算法名字”，而在于把帧分配策略与页面置换算法分开，能够解释多道程序之间为什么互相干扰、OS 如何动态权衡吞吐与公平。")
    note_box(doc, "答辩时的一句话：", "“虚拟内存让每个进程以为自己有很大的地址空间，物理内存却很小；页表和 TLB 负责翻译，页面置换决定换谁，PFF 决定多个进程之间帧怎么分。我的项目把这条链条做成了可交互、可计时、可复现的实验。”", fill="ECFDF5", title_color=GREEN)
    body(doc, "最终评分不由功能数量决定，而由“基础是否扎实、实验是否可信、创新是否讲得清”决定。若时间不足，宁可保住 V1/V2 的完整质量，也不要把三版做成三个半成品。")

    # References -------------------------------------------------------------
    heading(doc, "参考文献", 1)
    refs = [
        "[1] 燕山大学. 2024级操作系统课程设计指导书（学生）[Z]. 2026: 4–5, 12–13, 16.",
        "[2] SILBERSCHATZ A, GALVIN P B, GAGNE G. Operating System Concepts[M]. 10th ed. Hoboken: Wiley, 2018.",
        "[3] ARPACI-DUSSEAU R H, ARPACI-DUSSEAU A C. Operating Systems: Three Easy Pieces[M/OL]. Madison, WI: Arpaci-Dusseau Books, 2018. https://pages.cs.wisc.edu/~remzi/OSTEP/.",
        "[4] DENNING P J. Working Sets Past and Present[J]. IEEE Transactions on Software Engineering, 1980, SE-6(1): 64–84.",
        "[5] Oracle. Concurrency in Swing[EB/OL]. Java Tutorials. https://docs.oracle.com/javase/tutorial/uiswing/concurrency/.",
    ]
    for ref in refs:
        p = doc.add_paragraph(style="正文-方案")
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(0.74)
        p.paragraph_format.first_line_indent = Cm(-0.74)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(ref)
        set_run_font(run, size=9.3, color=INK)

    # Appendix A -------------------------------------------------------------
    heading(doc, "附录 A  术语表", 1)
    add_table(doc, ["术语", "简要解释"], [
        ["逻辑地址 / 物理地址", "进程看到的地址 / 内存硬件使用的实际地址；由页表建立映射"],
        ["页 / 页框（帧）", "逻辑地址空间的固定大小块 / 物理内存的固定大小格子"],
        ["页表 / PTE", "记录逻辑页到物理帧映射的表 / 表中的一项"],
        ["TLB", "Translation Lookaside Buffer，页表映射的快速缓存，容量小、访问快"],
        ["TLB 命中 / 缺失", "在快表中找到翻译 / 没找到，需要查页表"],
        ["缺页", "该页不在物理内存，需要从外存换入或分配新帧"],
        ["置换算法", "内存满且缺页时选择淘汰哪个旧页的策略（FIFO/LRU/LFU/OPT/CLOCK）"],
        ["驻留集 / 工作集", "当前在内存中的页集合 / 程序近期真正会访问的页集合"],
        ["局部性", "刚访问的页或附近地址近期更可能再被访问（时间/空间局部性）"],
        ["抖动（thrashing）", "帧不足以容纳工作集，频繁缺页，CPU 大量时间用于换页"],
        ["PFF", "Page Fault Frequency，按窗口缺页率估计进程对帧的需求并调整配额"],
        ["多道程序", "多个进程同时驻留内存，交替使用 CPU 并共享物理资源"],
        ["多道程序度", "当前同时在内存中运行的进程数；内存不足时可挂起进程降低它"],
        ["全局置换 / 局部置换", "在全部进程中选受害者 / 只在某进程自己的帧中选受害者"],
        ["EDT", "Event Dispatch Thread，Swing 的事件与绘图线程；界面更新应在 EDT"],
        ["CyclicBarrier", "Java 同步器：固定数量线程都到达集合点后才一起继续"],
    ], widths=[3.7, 12.3], font_size=8.7, first_col_fill="EAF1F8",
        table_caption="表 A-1  关键术语")

    heading(doc, "附录 B  提交前填写清单", 1)
    add_table(doc, ["项目", "状态/待办"], [
        ["封面：开发小组名称、小组负责人", "待填写"],
        ["课题组成员：姓名、学号、班级、分工、自我评分、签字", "待填写（主报告封面）"],
        ["项目组近期照片", "粘贴真实小组照片；本方案中的照片框为占位"],
        ["指导教师、日期", "已按模板填写：六位指导教师、2026.12.25-2027.1.6"],
        ["报告中的 V1/V2/V3 验收数据", "实做后再填入最终实际数据；不要把计划数字写成已完成"],
        ["计划书中的分工/日计划", "按实际成员和实际日期微调"],
        ["最终文件命名", "建议：组名_操作系统课程设计说明书_V3.docx / .pdf / 成果压缩包"],
        ["双面打印、字体字号、图下表上", "已按指导书要求设置；打印前在 Word 中复核分页"],
    ], widths=[8.2, 7.8], font_size=8.9, first_col_fill="EAF1F8",
        table_caption="表 B-1  提交前检查")

    out = OUT / "操作系统课程设计方案_分页管理三阶段实施版.docx"
    doc.save(out)
    print("saved:", out)
    return out


# ---------------------------------------------------------------------------
# 计划书：按模板内容提纲六项组织
# ---------------------------------------------------------------------------

def build_plan():
    doc = new_document_with_cover("plan")
    # 内容提纲页（对应模板）
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(24)
    run = p.add_run("内容提纲")
    set_run_font(run, size=18, bold=True, east="黑体", color=BLACK)
    for item in [
        "（1）题目、目的与意义；",
        "（2）主要完成的任务；",
        "（3）使用的开发工具；",
        "（4）解决的主要问题；",
        "（5）人员分工；",
        "（6）开发日计划。",
    ]:
        q = doc.add_paragraph()
        q.paragraph_format.left_indent = Cm(2.2)
        q.paragraph_format.first_line_indent = Cm(0)
        q.paragraph_format.space_before = Pt(18)
        q.paragraph_format.line_spacing = Pt(22)
        run = q.add_run(item)
        set_run_font(run, size=12, color=INK)
    page_break(doc)

    heading(doc, "1  题目、目的与意义", 1)
    body(doc, "题目：分页管理系统页面置换算法设计与实现。")
    body(doc, "本题目要求模拟请求分页管理系统：逻辑地址和物理地址均为 16 位，高 6 位为页号、低 10 位为页内偏移；TLB 初始为空且容量足够大，驻留集初始为 3 页；一次内存访问 100 ns、一次 TLB 访问 10 ns、一次缺页处理平均 2000 ns。系统要用多线程让不同页面置换算法同步推进，显示每一步的地址变换与访问时间，并支持输入、参数设置、暂停继续、实验保存和结果分析。")
    body(doc, "目的与意义：通过亲手实现地址变换、TLB、缺页处理和 FIFO/LRU/LFU/OPT/CLOCK 等页面置换策略，把课堂上的虚拟内存、工作集、缺页率与访问时间从公式变成可观察、可计量的程序；进一步通过多道程序共享物理帧与 PFF 自适应驻留集（创新 A），理解帧分配、全局/局部置换、抖动、公平性和吞吐之间的权衡。项目不依赖专用硬件，以 Java 标准库完成，具有课程综合性和可演示性。")
    note_box(doc, "项目主线：", "逻辑地址 → TLB/页表 → 物理帧 → 缺页/置换 → 多道程序下的帧分配与 PFF。基础版比较算法，创新版比较多进程之间如何分内存。")

    heading(doc, "2  主要完成的任务", 1)
    body(doc, "项目采用三阶段增量实施，每个版本都保持可运行、可演示、可回溯，前一版质量门通过后才进入下一版。")
    add_table(doc, ["版本", "定位", "主要任务", "完成标志"], [
        ["V1\n基础闭环版", "能跑通核心原理", "单进程、手工序列；FIFO/LRU/LFU/OPT 四个独立工作线程；地址拆分、TLB、缺页与访问时间；基础参数与暂停/继续；基础中文界面与自检", "默认序列手算与程序一致；线程步号同步；V1 可运行并冻结"],
        ["V2\n全量达标版", "十项基本要求全部完成", "补全文件/随机序列、数量/范围/种子；全部时间参数与速度；完整中文界面、逐次明细与图表；实验档案保存/查询/重放；批量实验与统计结论；换机验证", "需求追踪矩阵 10/10 均有证据；重启后档案可用；全量回归通过"],
        ["V3\n创新冲优版", "唯一亮点 A：多道程序 PFF", "两个模拟进程各有独立页表/TLB/访问序列，共享有限全局帧池；轮转调度；固定配额局部 LRU、全局 LRU、PFF 自适应配额对照；公平性/抖动/挂起统计与展示", "V1/V2 不退化；能演示跨进程淘汰；在给定对照场景下 PFF 优于固定配额；报告写明边界与代价"],
    ], widths=[2.2, 3.1, 7.6, 3.1], font_size=8.8, first_col_fill="EAF1F8",
        table_caption="表 1  三阶段主要任务")
    body(doc, "基本功能对应的十项要求包括：多线程同时显示算法结果与每次访问时间；支持手工/文件/随机输入并转换页号、帧号；可设置帧数、内存/TLB/缺页时间、暂停继续；可设置随机序列数量与范围；TLB 开/关；可设置驻留页数；提供中文图形界面；逐次显示时间、物理帧与内存地址；保存实验并能查询重放；完成多组实验并总结结论。创新 A 不替代这些基本要求，而是在 V2 全部达标后新增一个模式。")

    heading(doc, "3  使用的开发工具", 1)
    add_table(doc, ["类别", "选择", "用途/说明"], [
        ["编程语言", "Java（源代码目标版本 Java 17，可用 JDK 17+ 编译运行）", "面向对象、强类型、成熟多线程；本机开发环境为 JDK 25（使用 --release 17 兼容）"],
        ["GUI", "Swing + AWT（JDK 标准库）", "JFrame/JPanel/JTable/JSpinner/JProgressBar 等；无第三方 UI 依赖"],
        ["并发", "java.util.concurrent：Thread/ExecutorService、CyclicBarrier、wait/notifyAll", "每算法一个置换工作线程；逐步同步；暂停/继续"],
        ["开发工具", "命令行 javac/jar；PowerShell 构建脚本；可选 IntelliJ IDEA / VS Code", "build.ps1 / build.sh 一键构建；dist/PageLab.jar 直接运行"],
        ["数据与持久化", "UTF-8 CSV（V2 增加自描述实验档案 JSON；纯 JDK 实现）", "输入、配置、汇总、逐次明细可保存、查询、重放"],
        ["测试", "Java 自检 main + 断言；程序内 UI 截图冒烟", "CoreSelfTest、ThreadingSelfTest、UiSnapshotTool；无 JUnit 第三方依赖"],
        ["运行环境", "Windows / Linux，屏幕分辨率 1366×768 以上；JDK/JRE 17+", "不依赖数据库、网络、专用开发板或第三方库"],
    ], widths=[2.4, 6.8, 6.8], font_size=8.6, first_col_fill="EAF1F8",
        table_caption="表 2  开发工具与运行环境")

    heading(doc, "4  解决的主要问题", 1)
    bullets(doc, [
        "地址变换与时间口径：严格实现高 6 位页号、低 10 位偏移；按题目假设区分 TLB 命中(110ns)、未命中但页在内存(210ns)、缺页后重新执行(2220ns)、无 TLB 的 200/2300ns。凡假设与学生自定参数都在报告中显式说明。",
        "页面置换正确性：FIFO 队列、LRU 最近使用、LFU 计数与老化、OPT 未来最远使用、CLOCK 访问位扫描；明确并列规则，保证结果确定性；补齐 TLB 随淘汰失效。",
        "多线程同步与暂停：每个算法独立线程，不能直接把多个结果乱序显示；用 CyclicBarrier 在每步汇合，用锁/条件变量暂停/继续，并用不可变快照传回界面。",
        "界面实时性与核心解耦：算法不依赖 GUI；Listener 在工作线程发事件，Swing 用 invokeLater 在 EDT 刷新，避免界面冻结/数据竞争。",
        "实验可复现与可查询：固定随机种子；保存完整配置、汇总和逐次明细；重启后可查询/重放；多种子统计而不是单次截图。",
        "创新 A 的帧分配与公平性：多进程共享物理帧时局部置换可能“各自不借帧”、全局置换可能互相冲刷；实现 PFF，根据窗口缺页率动态调整配额并在过载时挂起进程，比较总缺页、EAT、公平性和抖动代价。",
        "题面地址矛盾处理：默认严格 16 位；示例 2 的 5 位地址提供显式 20 位扩展兼容模式，并在报告/界面提示，不悄悄截断。",
    ])
    note_box(doc, "范围控制：", "只做一个亮点 A；不把 KSM、内存压缩、脏页代价、ARC、userfaultfd 等堆进同一版。V2 未全部通过前不启动 V3；保底优先于冒进。")

    heading(doc, "5  人员分工", 1)
    body(doc, "按 4 人组设计；实际为 3 人时，可把第四人的文档/测试/演示分给其他成员，但每项交付必须有明确负责人。姓名、学号、班级由小组填写。")
    add_table(doc, ["姓名", "学号", "班级", "角色与分工", "主要交付"], [
        ["待填写", "待填写", "24 级  班", "组长 / 核心算法：地址、置换、TLB/时间、汇总", "核心源码、单元自检、时间口径"],
        ["待填写", "待填写", "24 级  班", "并发与界面：Runner、屏障/暂停、Swing", "线程自检、界面交互、演示"],
        ["待填写", "待填写", "24 级  班", "档案与实验：输入、历史库、批量实验/统计", "档案与重放、实验图、自动结论"],
        ["待填写", "待填写", "24 级  班", "测试与文档：回归、换机、说明书/PPT、V3 实验", "验收证据、文档、PPT、原始数据"],
    ], widths=[1.7, 2.2, 1.8, 6.2, 4.2], font_size=8.6,
        table_caption="表 3  人员分工（待填姓名/学号/班级）")
    body(doc, "组长负责协调进度、汇总贡献与最终提交；每位成员需能回答自己负责模块的关键问题，并参与至少一次他人模块的代码评审/测试。具体贡献、工作量与自评分在最终说明书中按指导书要求填写。")

    heading(doc, "6  开发日计划", 1)
    add_table(doc, ["日期", "工作内容", "当日交付/检查"], [
        ["12/26", "定稿方案与范围；冻结 V0.5；建立 V1/V2/V3 备份；需求矩阵", "方案 v1.0、任务看板"],
        ["12/27", "V1：地址/配置；FIFO/LRU/LFU/OPT 核心；默认序列手算对照", "核心自检；缺页 6/5/5/5"],
        ["12/28", "V1：TLB/缺页重执行/时间账本；线程同步；基础中文界面；G1", "V1 可演示；备份 V1"],
        ["12/29", "V2：文件/随机输入、数量/范围/种子；全部参数与暂停继续", "R02/R03/R04 演示"],
        ["12/30", "V2：完整界面、逐次明细、物理地址与时间拆分、图表", "R07/R08 证据"],
        ["12/31", "V2：实验档案保存/查询/重放；损坏档案测试", "R09 闭环"],
        ["1/1–1/2", "V2：批量实验/结论；全量回归；换机检查；G2", "需求 10/10；备份 V2"],
        ["1/3", "V3：双进程、独立页表/TLB、共享帧池、轮转；全局/固定局部 LRU", "跨进程淘汰可见"],
        ["1/4", "V3：PFF 控制器；E1–E3 实验；G3 质量门；功能冻结", "PFF 对照数据与图"],
        ["1/5", "最终回归/稳定性；说明书、PPT、演示脚本；预验收与补漏", "提交材料齐套"],
        ["1/6", "现场验收/答辩；按反馈修改并打包提交", "软件/源码/说明书/数据一致"],
    ], widths=[1.6, 8.6, 5.8], font_size=8.5, center_cols=(0,), first_col_fill="EAF1F8",
        table_caption="表 4  开发日计划")
    body(doc, "质量门：G1 核心正确且基础界面可运行；G2 十项基本要求全部完整并可复现；G3 V1/V2 回归通过且 PFF 对照实验有效。若 V2 在 1/2 未通过，不启动 V3，优先保障可运行、可验收的 V2 作为保底。")

    heading(doc, "7  预期成果", 1)
    bullets(doc, [
        "三版可运行程序或最终 V3 程序（JAR/课程允许的独立可执行包）、完整源码与构建脚本、README。",
        "V1/V2 需求追踪矩阵、测试用例、原始实验数据（CSV/档案）；V3 多道程序/PFF 对照实验与图。",
        "按学校模板撰写的最终说明书、答辩 PPT、演示脚本；每位成员分工/贡献/自评材料。",
        "预期核心创新：PFF 驱动的多道程序自适应驻留集管理；用固定总帧数下的缺页、EAT、公平性和抖动指标证明其作用与代价。",
    ])

    out = OUT / "课程设计计划书_分页管理三阶段实施版.docx"
    doc.save(out)
    print("saved:", out)
    return out


def main():
    build_report()
    build_plan()


if __name__ == "__main__":
    main()
