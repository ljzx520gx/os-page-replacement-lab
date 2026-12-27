"""生成设计方案中的三张架构/路线示意图（Pillow，不依赖额外字体安装）。

运行：用项目指定的 Python 执行本文件。输出到 设计报告/images。
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "images"
OUT.mkdir(parents=True, exist_ok=True)

FONT_R = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"
INK = "#172337"
MUTED = "#5E6D82"
BORDER = "#DDE5F0"
BG = "#F7F9FC"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


def center_text(draw, xy, text, fnt, fill=INK, spacing=8, anchor="mm"):
    draw.multiline_text(xy, text, font=fnt, fill=fill, spacing=spacing, anchor=anchor,
                        align="center")


def wrapped(draw, text, fnt, max_width):
    """按像素宽度对中文文本折行（逐字累加，英文词也允许切分）。"""
    lines = []
    for raw in text.split("\n"):
        line = ""
        for ch in raw:
            test = line + ch
            if draw.textlength(test, font=fnt) <= max_width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = ch
        lines.append(line)
    return "\n".join(lines)


def card(draw, box, fill, border, radius=26, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=border, width=width)


def arrow(draw, start, end, color="#64748B", width=6, head=18):
    draw.line([start, end], fill=color, width=width)
    x1, y1 = start
    x2, y2 = end
    if abs(x2 - x1) >= abs(y2 - y1):
        sign = 1 if x2 > x1 else -1
        pts = [(x2, y2), (x2 - sign * head, y2 - head // 2), (x2 - sign * head, y2 + head // 2)]
    else:
        sign = 1 if y2 > y1 else -1
        pts = [(x2, y2), (x2 - head // 2, y2 - sign * head), (x2 + head // 2, y2 - sign * head)]
    draw.polygon(pts, fill=color)


def roadmap():
    W, H = 1800, 1080
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((60, 42), "图 1  三阶段增量交付与质量门", font=font(42, True), fill=INK)
    d.text((60, 104), "三个版本都保持可运行；每一版有明确的范围、出口判据和回退策略。",
           font=font(25), fill=MUTED)

    cards = [
        ("V1", "基础闭环版", "能跑通核心原理",
         ["适合场景：单进程、手工序列",
          "算法：FIFO / LRU / LFU / OPT",
          "地址拆分 · TLB · 缺页计时",
          "多线程步进同步 + 基础中文界面",
          "先证明核心计算正确"], "#2563EB", "#EFF6FF"),
        ("V2", "全量达标版", "十项基本要求全部闭环",
         ["文件 / 随机 / 参数全面可配",
          "暂停继续 · 中文完整 UI",
          "逐次物理地址与完整时间账本",
          "历史实验保存 / 查询 / 重放",
          "多组实验 + 自动结论"], "#0F766E", "#ECFDF5"),
        ("V3", "创新冲优版", "唯一亮点 A：多道程序 PFF",
         ["两进程共享全局物理帧",
          "固定配额 / 全局 LRU / PFF",
          "轮转调度 + 缺页率窗口",
          "公平性、抖动、吞吐度量",
          "基础题回归测试必须保持全绿"], "#C2410C", "#FFF7ED"),
    ]
    top = 190
    gap = 44
    left = 54
    cw = (W - 2 * left - 2 * gap) // 3
    ch = 700
    for i, (ver, title, sub, bullets, color, light) in enumerate(cards):
        x0 = left + i * (cw + gap)
        box = (x0, top, x0 + cw, top + ch)
        card(d, box, light, color, radius=30, width=4)
        d.rounded_rectangle((x0 + 26, top + 26, x0 + 130, top + 96), radius=16, fill=color)
        center_text(d, (x0 + 78, top + 58), ver, font(34, True), fill="white")
        d.text((x0 + 150, top + 31), title, font=font(36, True), fill=color)
        d.text((x0 + 28, top + 122), sub, font=font(26, True), fill=INK)
        y = top + 180
        for b in bullets:
            d.ellipse((x0 + 30, y + 9, x0 + 42, y + 21), fill=color)
            d.text((x0 + 56, y), wrapped(d, b, font(24), cw - 86), font=font(24), fill=INK,
                   spacing=8)
            y += 62 if len(wrapped(d, b, font(24), cw - 86)) < 90 else 100
        # 小标签
        d.rounded_rectangle((x0 + 26, top + ch - 76, x0 + cw - 26, top + ch - 24),
                            radius=14, fill=color)
        center_text(d, (x0 + cw // 2, top + ch - 50),
                    ["出口：核心自检 + 算法可复现", "出口：需求追踪矩阵 10/10",
                     "出口：基线不退化 + PFF 对照有效"][i],
                    font(24, True), fill="white")
        if i < 2:
            ax = x0 + cw + 2
            arrow(d, (ax, top + ch // 2 - 20), (ax + gap - 4, top + ch // 2 - 20),
                  color="#64748B", width=6, head=18)
    d.text((60, 948), "质量原则：不通过 V2 的全部基本要求，不启动 V3；任何版本出现回归，先回退修复再继续。",
           font=font(25), fill=MUTED)
    # 文档中按“图下方写图号和图名”的格式要求加图题，因此裁掉图片内部标题区。
    img.crop((0, 125, W, H - 10)).save(OUT / "fig1-roadmap.png")


def architecture():
    W, H = 1900, 1130
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)
    d.text((50, 35), "图 2  系统总体架构（核心与界面解耦）", font=font(42, True), fill=INK)
    d.text((50, 96), "V1/V2 构建单进程实验主线；V3 以新增模块接入多道程序创新，不改动已验证的基础计算。",
           font=font(24), fill=MUTED)

    def box(x0, y0, x1, y1, title, sub="", color="#2563EB", light="#EFF6FF", title_size=30,
            sub_size=23):
        card(d, (x0, y0, x1, y1), light, color, radius=22, width=3)
        if sub:
            center_text(d, ((x0 + x1) // 2, y0 + (y1 - y0) * 0.36), title,
                        font(title_size, True), fill=color)
            wrapped_sub = wrapped(d, sub, font(sub_size), x1 - x0 - 36)
            center_text(d, ((x0 + x1) // 2, y0 + (y1 - y0) * 0.68), wrapped_sub,
                        font(sub_size), fill=INK, spacing=5)
        else:
            center_text(d, ((x0 + x1) // 2, (y0 + y1) // 2), title,
                        font(title_size, True), fill=color)

    # 界面层
    box(50, 165, 1850, 320, "界面层 · PageLabFrame / UiKit（Swing + AWT）",
        "配置面板  ·  实时沙盘  ·  逐次明细  ·  对比与结论  ·  历史实验  ·  多道程序页签（V3）",
        "#1D4ED8", "#EFF6FF", 30, 24)
    # 协调层
    box(50, 380, 1850, 530, "应用协调层 · SimulationRunner / Listener",
        "创建置换工作线程  ·  每一步 CyclicBarrier 同步  ·  暂停/继续  ·  通过 Listener 把不可变结果快照交给 UI",
        "#0369A1", "#F0F9FF", 30, 24)
    arrow(d, (950, 322), (950, 376), "#1D4ED8")
    arrow(d, (950, 532), (950, 584), "#0369A1")

    # 基础核心
    box(50, 590, 470, 900, "基础模拟核心",
        "PageSimulator\nReplacementModel\nTLB / 时间账本\nStepRecord", "#047857", "#ECFDF5", 31, 25)
    box(510, 590, 950, 900, "输入与算法支撑",
        "AddressUtils\nSimulationConfig\nPolicy 枚举\nFIFO / LRU / LFU / OPT / CLOCK", "#7C3AED",
        "#F5F3FF", 31, 25)
    box(995, 590, 1415, 900, "分析、档案与展示模型",
        "SimulationSummary\nAnalysisUtils\nWorkloadGenerator\nExperimentStore / CSV", "#B45309",
        "#FFFBEB", 31, 25)
    box(1455, 590, 1850, 900, "V3 多道程序拓展",
        "ProcessContext\nSharedFramePool\nMultiProcessManager\nPFFController", "#C2410C", "#FFF7ED",
        31, 25)
    for x in (260, 730, 1205, 1652):
        arrow(d, (x, 532), (x, 586), "#64748B", width=4, head=15)

    # 底部
    box(50, 950, 1850, 1085, "底层公共支撑 · 不可变领域模型 + 确定性验证 + 可复现实验",
        "StepRecord / SimulationSummary / ExperimentArchive  ·  CoreSelfTest / ThreadingSelfTest / UiSnapshotTool  ·  Java 17+ 纯 JDK，无第三方运行时依赖",
        "#334155", "#F1F5F9", 28, 23)
    for x in (260, 730, 1205, 1652):
        arrow(d, (x, 902), (x, 946), "#94A3B8", width=3, head=13)
    img.crop((0, 125, W, H - 10)).save(OUT / "fig2-architecture.png")


def pff():
    W, H = 1820, 1120
    img = Image.new("RGB", (W, H), "#F8FAFC")
    d = ImageDraw.Draw(img)
    d.text((55, 38), "图 3  多道程序与 PFF 自适应驻留集（创新 A）", font=font(42, True), fill=INK)
    d.text((55, 100), "把“页面置换”与“帧分配”分开：页面换谁由算法决定；每个进程分多少帧由 PFF 控制器决定。",
           font=font(24), fill=MUTED)

    def box(x0, y0, x1, y1, title, sub, color, light, title_size=30, sub_size=23):
        card(d, (x0, y0, x1, y1), light, color, radius=22, width=3)
        center_text(d, ((x0 + x1) // 2, y0 + 48), title, font(title_size, True), fill=color)
        wrapped_sub = wrapped(d, sub, font(sub_size), x1 - x0 - 34)
        center_text(d, ((x0 + x1) // 2, y0 + (y1 - y0) * 0.63), wrapped_sub, font(sub_size),
                    fill=INK, spacing=6)

    box(590, 160, 1230, 320, "轮转调度器 Scheduler",
        "每片让一个进程访问一次/一小段；把 (pid, 逻辑地址) 送入模拟", "#0369A1", "#F0F9FF")
    box(60, 380, 580, 610, "被模拟的进程 P1…Pn",
        "独立页表、TLB、访问序列\n记录：已访问游标、窗口缺页数\n驻留集配额 q_i", "#2563EB", "#EFF6FF")
    box(640, 380, 1200, 610, "共享物理帧池 SharedFramePool",
        "F 个全局帧\nframe = {ownerPid, pageNo, lastUsed}\n任何一页被淘汰都会影响其所属进程", "#047857",
        "#ECFDF5", sub_size=22)
    box(1240, 380, 1760, 610, "置换算法（已达标的基础）",
        "定帧数时选择受害者：\nFIFO / LRU / LFU / OPT / CLOCK\n全局置换 or 局部置换", "#7C3AED",
        "#F5F3FF", sub_size=22)
    box(520, 700, 1300, 960, "PFF 控制器（创新核心）",
        "每个统计窗口 W：对每个进程计算\n缺页率 f_i = faults_i / accesses_i\nf_i > H：请求加帧；f_i < L：可回收帧；无空闲可回收 → 挂起高缺页进程，降低多道程序度",
        "#C2410C", "#FFF7ED", sub_size=24)

    # 连线与标签
    arrow(d, (700, 322), (370, 376), "#0369A1")
    arrow(d, (575, 470), (636, 470), "#334155")
    arrow(d, (1202, 470), (1236, 470), "#334155")
    arrow(d, (960, 614), (960, 696), "#C2410C", width=5)
    arrow(d, (520, 830), (170, 830), "#C2410C", width=5)
    arrow(d, (170, 830), (170, 614), "#C2410C", width=5)
    d.text((280, 792), "调帧 / 回收 / 挂起", font=font(24, True), fill="#C2410C")
    d.text((1180, 645), "先分类：全局 / 局部帧池", font=font(23), fill=MUTED)

    card(d, (60, 1005, 1760, 1082), "#334155", "#334155", radius=18, width=2)
    center_text(d, (910, 1043),
                "实验对照：固定配额 3+3（局部 LRU）  ·  全局 LRU  ·  PFF 自适应配额  →  总缺页 / EAT / 各进程缺页极差 / 抖动次数",
                font(24, True), fill="white")
    img.crop((0, 125, W, H - 10)).save(OUT / "fig3-pff.png")


if __name__ == "__main__":
    roadmap()
    architecture()
    pff()
    print("generated:", *[p.name for p in sorted(OUT.glob("*.png"))])
