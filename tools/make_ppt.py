# -*- coding: utf-8 -*-
"""Render the 13-slide GrainCore pitch deck as 1920x1080 PNGs, then pack into a .pptx."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H, S = 1920, 1080, 2
F = "C:/Windows/Fonts/msyh.ttc"
FB = "C:/Windows/Fonts/msyhbd.ttc"

GREEN = (31, 107, 74)
GREEN_D = (18, 64, 44)
DARK = (15, 26, 23)
MINT = (127, 211, 174)
GREEN_L = (236, 244, 239)
GOLD = (232, 179, 58)
GOLD_L = (253, 246, 228)
RED = (200, 64, 47)
RED_L = (251, 236, 233)
INK = (24, 32, 28)
GREY = (108, 121, 115)
GREY_L = (244, 246, 244)
LINE = (222, 228, 224)
WHITE = (255, 255, 255)

ROOT = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore"
OUT = os.path.join(ROOT, "ppt", "slides")

_fc = {}


def f(sz, bold=False):
    k = (sz, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else F, int(round(sz * S)))
    return _fc[k]


class Sld:
    def __init__(self, bg=WHITE):
        self.img = Image.new("RGB", (W * S, H * S), bg)
        self.d = ImageDraw.Draw(self.img)

    # ---------------- primitives
    def rect(self, x, y, w, h, fill, outline=None, r=0, width=1):
        if r:
            self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S,
                                     fill=fill, outline=outline, width=max(1, int(width * S)))
        else:
            self.d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=fill,
                             outline=outline, width=max(1, int(width * S)))

    def text(self, x, y, s, size=24, color=INK, bold=False, anchor="la"):
        self.d.text((x * S, y * S), s, font=f(size, bold), fill=color, anchor=anchor)

    def ctext(self, cx, cy, s, size=24, color=INK, bold=False):
        self.d.text((cx * S, cy * S), s, font=f(size, bold), fill=color, anchor="mm")

    def tw(self, s, size, bold=False):
        return self.d.textlength(s, font=f(size, bold)) / S

    def wrap(self, s, size, maxw, bold=False):
        lines, cur = [], ""
        for ch in s:
            if self.tw(cur + ch, size, bold) > maxw and cur:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            lines.append(cur)
        return lines

    def block(self, x, y, w, s, size=20, color=GREY, bold=False, lh=1.55):
        for i, ln in enumerate(self.wrap(s, size, w, bold)):
            self.text(x, y + i * size * lh, ln, size, color, bold)
        return len(self.wrap(s, size, w, bold)) * size * lh

    def line(self, pts, color=LINE, width=1):
        self.d.line([(p[0] * S, p[1] * S) for p in pts], fill=color,
                    width=max(1, int(width * S)), joint="curve")

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                       fill=fill, outline=outline, width=max(1, int(width * S)))

    def arrow(self, x1, y1, x2, y2, color=GREEN, width=3, head=16):
        import math
        self.line([(x1, y1), (x2, y2)], color, width)
        ang = math.atan2(y2 - y1, x2 - x1)
        for sgn in (+1, -1):
            a = ang + sgn * math.radians(24)
            self.line([(x2, y2), (x2 - head * math.cos(a), y2 - head * math.sin(a))], color, width)

    def pill(self, x, y, w, h, label, fill, color, size=18, bold=True):
        self.rect(x, y, w, h, fill, r=h / 2)
        self.ctext(x + w / 2, y + h / 2 + 1, label, size, color, bold)

    def picture(self, path, x, y, w, crop_top=0, crop_bottom=0):
        im = Image.open(path).convert("RGB")
        iw, ih = im.size
        if crop_top or crop_bottom:
            im = im.crop((0, crop_top, iw, ih - crop_bottom))
            iw, ih = im.size
        h = w * ih / iw
        im = im.resize((int(w * S), int(h * S)), Image.LANCZOS)
        self.img.paste(im, (int(x * S), int(y * S)))
        return h

    # ---------------- chrome
    def head(self, eyebrow, title, sub=None):
        self.rect(0, 0, 10, H, GREEN)
        self.text(96, 78, eyebrow, 20, GOLD if False else GREY, True)
        self.text(96, 110, title, 54, GREEN_D, True)
        if sub:
            self.text(96, 186, sub, 22, GREY)
        self.line([(96, 246 if sub else 216), (W - 96, 246 if sub else 216)], LINE, 2)

    def foot(self, idx):
        self.line([(96, H - 74), (W - 96, H - 74)], (238, 241, 238), 1.5)
        self.text(96, H - 58, "粮芯智酿 GrainCore ｜ 以粮芯，守良心", 16, (160, 170, 165))
        self.text(W - 96, H - 58, f"{idx:02d} / 13", 16, (160, 170, 165), anchor="ra")

    def save(self, path):
        self.img.resize((W, H), Image.LANCZOS).save(path, "PNG", optimize=True)
        return path


# ---------------------------------------------------------------- 01 cover
def s01(path):
    c = Sld(DARK)
    c.rect(0, 0, W, H, DARK)
    c.rect(120, 300, 120, 5, GOLD)
    c.text(120, 340, "粮芯智酿", 118, (238, 248, 242), True)
    c.text(124, 480, "GrainCore", 44, (140, 168, 155))
    c.text(120, 580, "基于 OpenHarmony 的粮油酿造行业 AI 智能体原生应用", 30, (206, 222, 214))
    c.text(120, 640, "以粮芯，守良心", 26, MINT, True)

    c.line([(120, 760), (700, 760)], (58, 78, 68), 2)
    c.text(120, 790, "参赛赛题", 16, (120, 140, 130))
    c.text(230, 790, "基于 OpenHarmony 的行业 AI 智能体原生应用创新挑战赛", 18, (190, 208, 198))
    c.text(120, 826, "参赛阶段", 16, (120, 140, 130))
    c.text(230, 826, "初赛 · 技术方案 / 路演 PPT / 演示视频", 18, (190, 208, 198))
    c.text(120, 862, "参赛单位", 16, (120, 140, 130))
    c.text(230, 862, "陕西师范大学　·　团队名称待定　·　成员：待填　　指导教师：待填", 18, (190, 208, 198))
    c.text(120, 898, "版本日期", 16, (120, 140, 130))
    c.text(230, 898, "V1.0　2026 年 11 月", 18, (190, 208, 198))
    return c.save(path)


# ---------------------------------------------------------------- 02 pain
def s02(path):
    c = Sld()
    c.head("01 / 行业痛点", "三个数字，是这套系统存在的理由",
           "粮油酿造是流程工业：物料连续进出，失控时以整罐原料为代价")

    items = [("2%", "储粮综合损耗率", "一个年周转 10 万吨的厂区，\n一年约损失 2000 吨原料、600 万元。", RED),
             ("2400", "人·时 / 年巡检工时", "200 个罐位、每班 2 人、单罐 5 分钟，\n仍未换来更低的漏检率。", GOLD),
             ("5 套", "互不联通的系统", "DCS / PLC / 粮情 / LIMS / ERP，\n想拼一条完整曲线要靠人工导表。", GREEN)]
    for i, (num, lab, desc, col) in enumerate(items):
        x = 96 + i * 592
        c.text(x, 290, num, 120, col, True)
        c.text(x, 430, lab, 26, INK, True)
        c.text(x, 470, desc.split("\n")[0], 19, GREY)
        c.text(x, 500, desc.split("\n")[1], 19, GREY)
        c.line([(x, 560), (x + 520, 560)], LINE, 2)

    c.rect(96, 600, 1728, 96, GREEN_L, r=12)
    c.text(126, 622, "根因不是「没有数据」，而是「数据没有变成动作」", 26, GREEN_D, True)
    c.text(126, 662, "传感器把曲线送上了大屏，判断仍靠老师傅；从信息到决策的那一跳，才是减损真正发生的地方。", 19, GREY)

    tags = [("P1  温湿度凭经验调控", "减损窗口 48 h"), ("P2  罐区人工巡检", "霉变 / 渗漏漏检"), ("P3  车间数据孤岛", "无法跨系统推理")]
    for i, (t, s_) in enumerate(tags):
        x = 96 + i * 592
        c.rect(x, 736, 520, 128, WHITE, LINE, r=12)
        c.text(x + 24, 758, t, 22, INK, True)
        c.text(x + 24, 796, s_, 18, GREY)
        c.rect(x, 736, 6, 128, GREEN, r=3)
    c.foot(2)
    return c.save(path)


# ---------------------------------------------------------------- 03 scenario
def s03(path):
    c = Sld()
    c.head("02 / 场景", "一个罐区，三类不易察觉的风险",
           "粮食浸出车间 / 酿造发酵罐区：资产形态规整、工艺变量收敛、失控过程可逆")

    # tank cutaway
    tx, ty, tw_, th = 150, 300, 300, 500
    c.rect(tx - 30, ty - 40, 360, 580, GREY_L, r=16)
    c.rect(tx, ty, tw_, th, WHITE, (206, 218, 210), r=14, width=2)
    bands = [(ty + 10, 90, (250, 232, 226), "气相 / 上层", "14.2℃ 超窗口"),
             (ty + 110, 150, (252, 242, 218), "中层", "12.8℃ 正常"),
             (ty + 270, 120, (228, 241, 233), "下层", "9.6℃ 偏低"),
             (ty + 400, 90, (240, 236, 228), "罐底 / 沉积", "水分 13.9%")]
    for by, bh, col, lab, val in bands:
        c.rect(tx + 6, by, tw_ - 12, bh, col, r=6)
        c.text(tx + 24, by + 16, lab, 18, (80, 92, 86), True)
        c.text(tx + 24, by + 44, val, 16, GREY)
    for i, yy in enumerate((ty + 60, ty + 180, ty + 330, ty + 440)):
        c.circle(tx + tw_ - 24, yy, 5, [RED, GOLD, GREEN, GREY][i])
    c.text(tx - 30, ty + 560, "罐内三层测温 + 气相 + 液位，构成最小可判读集合", 16, GREY)

    rows = [("霉变 / 结露返潮", "粮堆水分 > 14.5% 且局部温度 > 25℃ 时，霉菌 48–72 h 成热点；单点测温平均掉局部发热。", RED),
            ("罐壁渗漏 / 密封老化", "早期是油渍、结霜或细微菌丝，夜间与雨雾天几乎不可见；纸质记录进不了工单系统。", GOLD),
            ("温湿度调控滞后", "从发现到处置常需数小时，而霉变以小时计；老师傅的经验不落在系统里，人一调岗就断档。", GREEN)]
    for i, (t, d, col) in enumerate(rows):
        y = 300 + i * 172
        c.rect(600, y, 1224, 148, WHITE, LINE, r=14)
        c.rect(600, y, 7, 148, col, r=3.5)
        c.text(632, y + 22, t, 26, INK, True)
        c.block(632, y + 66, 1120, d, 19, GREY)

    c.rect(600, 812, 1224, 108, GREEN_L, r=14)
    c.text(630, 836, "可逆窗口的存在，正是智能体价值的来源", 24, GREEN_D, True)
    c.text(630, 874, "它比人更快发现偏差，比人更早给出处置——但前提是数据得先能连上、能读懂。", 19, GREY)
    c.foot(3)
    return c.save(path)


# ---------------------------------------------------------------- 04 architecture
def s04(path):
    c = Sld()
    c.head("03 / 架构", "端侧自治，云侧增强",
           "断网时端侧仍能完成「采集—判读—建议—告警」，云端只做长上下文推理与跨罐优化")
    img = os.path.join(ROOT, "assets", "diagrams", "fig1-端云协同架构.png")
    h = c.picture(img, 280, 246, 1360, crop_top=150, crop_bottom=100)
    c.text(96, 246 + h + 20, "① 云端智能层　② 端云安全通道　③ 端侧 OpenHarmony 设备　④ 现场感知与执行", 17, GREY)
    c.pill(1270, 246 + h + 10, 172, 40, "断网 72 h 自治", GREEN_L, GREEN_D, 15)
    c.pill(1454, 246 + h + 10, 132, 40, "双模路由", GREEN_L, GREEN_D, 15)
    c.pill(1598, 246 + h + 10, 142, 40, "差量下发", GREEN_L, GREEN_D, 15)
    c.foot(4)
    return c.save(path)


# ---------------------------------------------------------------- 05 product
def s05(path):
    c = Sld()
    c.head("04 / 产品形态", "五个页面，覆盖一次处置的完整路径",
           "手机 / 平板 / 大屏一多适配；驾驶舱看全局，罐详情做处置，巡检页取像派单")
    names = ["驾驶舱", "罐区总览", "罐详情 · 一罐一策", "Agent 对话", "巡检 · 多模态"]
    files = ["p1-dashboard.png", "p2-overview.png", "p3-tankdetail.png", "p4-agentchat.png", "p5-inspect.png"]
    pw = 272
    gap = (1728 - pw * 5) / 4
    for i, (nm, fn) in enumerate(zip(names, files)):
        x = 96 + i * (pw + gap)
        p = os.path.join(ROOT, "assets", "prototypes", fn)
        ph = c.picture(p, x, 280, pw)
        c.rect(x, 280, pw, ph, None, (226, 232, 228), r=18, width=2)
        c.ctext(x + pw / 2, 280 + ph + 34, nm, 19, INK, True)
    c.foot(5)
    return c.save(path)


# ---------------------------------------------------------------- 06 agents
def s06(path):
    c = Sld()
    c.head("05 / AI Agent", "四个 Agent，各管一段",
           "不做「一个大而全的助手」：按职责拆分，各有工具白名单与失败兜底")

    agents = [("调度 Agent", "Orchestrator", ["意图理解", "任务分派", "多轮澄清"], GREY),
              ("工艺 Agent", "Process", ["一罐一策", "参数寻优", "能耗权衡"], GREEN),
              ("巡检 Agent", "Inspect", ["计划编排", "图像质检", "工单派发"], GOLD),
              ("报表 Agent", "Report", ["班报日报", "损耗归因", "口径对齐"], GREEN)]
    for i, (nm, en, items, col) in enumerate(agents):
        x = 96 + i * 436
        c.rect(x, 280, 400, 250, WHITE, LINE, r=16)
        c.rect(x, 280, 400, 8, col, r=4)
        c.text(x + 28, 312, nm, 28, INK, True)
        c.text(x + 28, 352, en, 17, GREY)
        for j, it in enumerate(items):
            c.circle(x + 34, 400 + j * 38, 3.5, col)
            c.text(x + 48, 388 + j * 38, it, 19, (70, 82, 76))

    c.text(96, 572, "工具白名单 · 风险分级", 22, INK, True)
    tools = [("读遥测 / 罐史", "L0 只读"), ("检索工艺知识", "L0 只读"), ("生成建议单", "L1 建议"),
             ("派发巡检工单", "L1 建议"), ("执行调控指令", "L2 写操作"), ("紧急处置", "L3 先执行后补录")]
    for i, (t, lv) in enumerate(tools):
        x = 96 + i * 292
        col = GREEN if lv.startswith("L0") else (GOLD if lv.startswith("L1") else RED)
        c.rect(x, 618, 268, 92, GREY_L, r=12)
        c.text(x + 20, 632, t, 18, INK, True)
        c.text(x + 20, 664, lv, 15, col, True)

    c.rect(96, 748, 1728, 104, GREEN_L, r=14)
    c.text(126, 770, "模型说不了算", 24, GREEN_D, True)
    c.text(126, 806, "高风险工具由 PermissionGate 拦截：模型只能「申请」，执行需要角色权限 + 一次性 confirmToken + 二次确认。", 19, GREY)
    c.foot(6)
    return c.save(path)


# ---------------------------------------------------------------- 07 demo
def s07(path):
    c = Sld()
    c.head("06 / 自主决策", "一次真实的处置：从超温到回落",
           "感知 → 理解 → 决策 → 执行 → 复盘，单次闭环目标 ≤ 90 秒（不含人工确认）")

    steps = [("10:42:06", "感知", "上层测温 14.2℃，\n10 分钟升温 0.9℃ 触发事件", GREY),
             ("10:42:09", "理解", "命中「局部积热」工况，\n检索罐史相似工况 3 条", GREY),
             ("10:42:11", "决策", "规则校验通过，\n输出通风 40 min + 冷机 -1℃", GREEN),
             ("10:44:30", "执行", "值班长二次确认，\n指令下发 PLC，回执成功", GREEN),
             ("12:40:00", "复盘", "上层回落 12.9℃，风险 0.68→0.21，\n写入工况记忆", GOLD)]
    y = 290
    for i, (tm, nm, desc, col) in enumerate(steps):
        x = 96 + i * 348
        c.rect(x, y, 316, 250, WHITE, LINE, r=16)
        c.rect(x, y, 316, 6, col, r=3)
        c.text(x + 24, y + 28, tm, 17, GREY, True)
        c.text(x + 24, y + 60, nm, 26, INK, True)
        c.text(x + 24, y + 112, desc.split("\n")[0], 17, (80, 92, 86))
        c.text(x + 24, y + 142, desc.split("\n")[1], 17, (80, 92, 86))
        if i < 4:
            c.arrow(x + 320, y + 125, x + 344, y + 125, (170, 184, 176), 3, 10)

    c.rect(96, 600, 828, 200, WHITE, (206, 226, 214), r=16)
    c.text(126, 622, "Agent 输出（结构化，先过 Schema 再渲染）", 19, GREEN_D, True)
    c.text(126, 660, "riskLevel: high　actions: [ventilate, cool]", 18, (60, 74, 66))
    c.text(126, 692, "params: {durationMin: 40, targetTemp: 12.9}", 18, (60, 74, 66))
    c.text(126, 724, "expected: {riskAfter: 0.21, energyKwh: 6.4}", 18, (60, 74, 66))
    c.text(126, 756, "confidence: 0.81　needConfirm: true", 18, (60, 74, 66))

    c.rect(956, 600, 868, 200, GOLD_L, (238, 214, 160), r=16)
    c.text(986, 622, "为什么不是「让模型直接开阀」", 19, (150, 106, 20), True)
    c.text(986, 660, "① 数值不做自由生成：目标温由 ProcessBrain 用公式算出", 18, (80, 70, 40))
    c.text(986, 692, "② 硬约束前置：温度区间、气体浓度、设备互锁先过规则", 18, (80, 70, 40))
    c.text(986, 724, "③ 幻觉面收敛：模型只在可行域内选方案，不负责算数", 18, (80, 70, 40))
    c.text(986, 756, "④ 可回退：任一环节失败即回落到规则建议 + 人工处置", 18, (80, 70, 40))

    c.rect(96, 838, 1728, 76, GREEN_L, r=12)
    c.text(126, 858, "这条链路的每一步都留了审计与回滚：谁触发、模型给了什么、谁确认、执行结果如何，180 天可查。", 19, GREEN_D, True)
    c.foot(7)
    return c.save(path)


# ---------------------------------------------------------------- 08 llm
def s08(path):
    c = Sld()
    c.head("07 / 大模型集成", "双模：端侧做实时判读，云端做全局归因",
           "80% 以上的请求是短上下文判读，本地就能出结果；长上下文归因与跨罐优化交给云端")

    c.rect(96, 280, 700, 330, GREEN_L, (198, 220, 207), r=18)
    c.text(126, 304, "端侧小模型", 28, GREEN_D, True)
    c.text(126, 344, "Qwen2.5-1.5B-int4 · MindSpore Lite + NNRt", 17, GREY)
    for i, t in enumerate(["首 token ≤ 1.2 s（RK3568 级）", "单次成本 ≈ 0（仅电费）", "断网可用，数据不出厂", "能力边界：分类 / 抽取 / 结构化输出"]):
        c.circle(136, 400 + i * 44, 3.5, GREEN)
        c.text(152, 388 + i * 44, t, 18, (60, 74, 66))

    c.rect(1132, 280, 692, 330, GOLD_L, (238, 214, 160), r=18)
    c.text(1162, 304, "云端大模型", 28, (150, 106, 20), True)
    c.text(1162, 344, "DeepSeek-V3 类 / 私有化 Qwen2.5-72B + vLLM", 17, (120, 100, 60))
    for i, t in enumerate(["长上下文工艺推理与跨罐归因", "多模态：罐壁图像 / 红外热像", "报告生成与复杂工具编排", "不可用时熔断 60 s，全量走端侧"]):
        c.circle(1172, 400 + i * 44, 3.5, GOLD)
        c.text(1188, 388 + i * 44, t, 18, (90, 76, 44))

    # router
    c.rect(846, 380, 190, 130, WHITE, GREEN, r=16, width=2.5)
    c.ctext(941, 420, "ModelGateway", 19, GREEN_D, True)
    c.ctext(941, 452, "双模路由", 17, GREY)
    c.ctext(941, 484, "流式回退", 17, GREY)
    c.arrow(820, 445, 796, 445, GREEN, 3, 10)
    c.arrow(1062, 445, 1086, 445, GOLD, 3, 10)

    c.text(96, 646, "工程约束（都不难，但缺一个就会在生产环境翻车）", 22, INK, True)
    facts = [("超时", "连接 10 s / 读 60 s"), ("重试", "2 次指数退避，4xx 不重试"),
             ("限流", "单设备 20 次/分钟"), ("幂等", "requestId 去重"),
             ("熔断", "连败 5 次停 60 s"), ("审计", "全量记录 180 天")]
    for i, (k, v) in enumerate(facts):
        x = 96 + i * 292
        c.rect(x, 686, 268, 86, WHITE, LINE, r=12)
        c.text(x + 20, 700, k, 18, GREEN_D, True)
        c.text(x + 20, 730, v, 16, GREY)
    c.foot(8)
    return c.save(path)


# ---------------------------------------------------------------- 09 native
def s09(path):
    c = Sld()
    c.head("08 / 原生能力", "OpenHarmony 原生能力，用在了四个地方",
           "这些能力是「套壳 H5」拿不到的：离线自治、硬件直连、跨设备协同、系统级安全")

    quads = [("分布式", ["分布式数据对象同步罐区状态", "跨设备接续：巡检到一半换设备", "超级终端：临时设备组做协同"], GREEN),
             ("硬件调用", ["Camera 取像 + 红外 / sensor 防抖", "NFC 打卡，替代 GPS 定位", "通知 / 振动分级触达"], GOLD),
             ("数据管理", ["RDB 存 200 罐 × 2880 点/日", "首选项 / 分布式文件 / 归档", "服务卡片：抬头可见的风险罐"], GREEN),
             ("安全机制", ["应用沙箱 + 权限最小化", "HUKS 托管密钥与数据库加密", "签名校验 + 代码混淆"], RED)]
    for i, (t, items, col) in enumerate(quads):
        x = 96 + (i % 2) * 876
        y = 280 + (i // 2) * 274
        c.rect(x, y, 852, 250, WHITE, LINE, r=16)
        c.rect(x, y, 8, 250, col, r=4)
        c.text(x + 34, y + 26, t, 28, INK, True)
        for j, it in enumerate(items):
            c.circle(x + 42, y + 96 + j * 44, 3.5, col)
            c.text(x + 58, y + 84 + j * 44, it, 18, (70, 82, 76))
    c.foot(9)
    return c.save(path)


# ---------------------------------------------------------------- 10 hard parts
def s10(path):
    c = Sld()
    c.head("09 / 技术难点", "三个真难点，和我们的解法",
           "难的不是把模型接进来，而是让它在一个不允许出错的现场里说话算数")

    rows = [("难点一：模型会编数", "让 LLM 直接给「调到 12.5℃」，它就给个好看的数",
             "数值不交给模型：模型只输出意图与目标，具体设定值由 ProcessBrain 用工艺公式反解，再过规则校验", GREEN),
            ("难点二：断网就瘫痪", "车间网络抖动是常态，罐区偏偏在最需要判断的时候掉线",
             "端云双模 + 72 小时本地规则引擎 + 离线队列：断网只降级为“只建议不执行”，恢复后差量补传", GOLD),
            ("难点三：不敢让它动手", "一线不会把阀门交给一个概率模型，出事没人担得起",
             "四级风险分级 + 工具级权限绑定 + 二次确认展示依据 + 循环熔断（同罐 30 min 内 3 次建议强制转人工）", RED)]
    for i, (t, prob, sol, col) in enumerate(rows):
        y = 280 + i * 206
        c.rect(96, y, 1728, 182, WHITE, LINE, r=16)
        c.rect(96, y, 8, 182, col, r=4)
        c.text(132, y + 24, t, 26, INK, True)
        c.text(132, y + 70, prob, 18, GREY)
        c.rect(132, y + 110, 1656, 2, LINE)
        c.text(132, y + 124, "解法", 16, col, True)
        c.text(196, y + 124, sol, 18, (60, 74, 66))
    c.foot(10)
    return c.save(path)


# ---------------------------------------------------------------- 11 benefit
def s11(path):
    c = Sld()
    c.head("10 / 效益测算", "试点测算：一年省下的不只是钱",
           "测算对象：年周转 10 万吨、200 个罐位的中型粮油厂区；口径为试点测算，以客户实测为准")

    cols = [(96, 300), (396, 420), (816, 400), (1216, 608)]
    heads = ["指标", "现状", "应用后（测算）", "依据"]
    for (x, w), hd in zip(cols, heads):
        c.rect(x, 280, w, 62, GREEN_D)
        c.text(x + 20, 296, hd, 20, WHITE, True)

    rows = [("储粮 / 原料综合损耗率", "约 2.0%", "1.4% – 1.5%", "提前 24–48 h 发现发热点", GREEN),
            ("年减损量", "—", "500 – 600 吨", "10 万吨 × 0.5–0.6 个百分点", GREEN),
            ("年减损金额", "—", "150 – 180 万元", "按 3000 元/吨计", GREEN),
            ("例行巡检工时", "约 2400 人·时", "降低 60% – 70%", "路线优化 + 自动判读", GOLD),
            ("告警有效率", "低于 20%", "提升至 60% 以上", "组合规则 + 多模态确认", GOLD)]
    for i, (a, b, cc, d, col) in enumerate(rows):
        y = 342 + i * 84
        c.rect(96, y, 1728, 84, WHITE if i % 2 == 0 else GREY_L)
        c.text(116, y + 29, a, 19, INK, True)
        c.text(416, y + 29, b, 19, GREY)
        c.text(836, y + 29, cc, 19, GREEN_D, True)
        c.text(1236, y + 29, d, 18, GREY)

    c.rect(96, 790, 1728, 116, GREEN_L, r=14)
    c.text(126, 812, "投资回收期约 1.5 – 2 年（含终端、网关、软件与实施）", 24, GREEN_D, True)
    c.text(126, 852, "减损收益并不均匀：对“高价值物料 + 长储存周期”最敏感，对周转极快的物料收益有限——这决定了推广时先选谁。", 18, GREY)
    c.foot(11)
    return c.save(path)


# ---------------------------------------------------------------- 12 roadmap
def s12(path):
    c = Sld()
    c.head("11 / 落地路径", "从只读到有限自动，四步走",
           "每一步都以“可回退”为前提：先建立信任，再交出权限")

    steps = [("第一阶段", "1–2 个月", "只读接入", "网关接 DCS/PLC 与粮情系统，端侧只做展示与判读，不写任何指令", GREEN_L, GREEN),
             ("第二阶段", "2–3 个月", "建议闭环", "上线工艺 Agent 与巡检 Agent，建议人工确认执行，收集采纳率", GOLD_L, GOLD),
             ("第三阶段", "3–6 个月", "有限自动", "低风险动作（通风、静置）自动执行，建立熔断与回滚", GREEN_L, GREEN),
             ("第四阶段", "持续", "复制推广", "沉淀行业模板（工艺窗口 / 规则库 / Prompt 库），新客户 2–3 周上线", GOLD_L, GOLD)]
    for i, (ph, dur, title, desc, fill, col) in enumerate(steps):
        x = 96 + i * 440
        c.rect(x, 280, 404, 250, fill, r=16)
        c.text(x + 26, 302, ph, 18, col, True)
        c.text(x + 26, 328, dur, 16, GREY)
        c.text(x + 26, 370, title, 30, INK, True)
        c.block(x + 26, 420, 350, desc, 17, (70, 82, 76))
        if i < 3:
            c.arrow(x + 408, 400, x + 434, 400, (170, 184, 176), 3, 10)

    c.text(96, 580, "可横向复制的行业（同一套抽象：罐体孪生 / 多模态巡检 / 端云双模 Agent）", 22, INK, True)
    inds = ["白酒储酒罐区", "酱油 / 食醋发酵", "饲料筒仓群", "化工中间罐区", "污水加药罐", "冷链仓储"]
    for i, t in enumerate(inds):
        x = 96 + i * 292
        c.rect(x, 626, 268, 74, WHITE, LINE, r=12)
        c.ctext(x + 134, 663, t, 18, (60, 74, 66), True)

    c.rect(96, 730, 1728, 120, GREY_L, r=14)
    c.text(126, 752, "边界要说清楚", 22, INK, True)
    c.text(126, 790, "模型不能替代工艺工程师；数据质量决定上限（传感器失准就无从判断）；不承诺“零损耗”；涉及储粮与配方数据的企业需先完成分类分级与安全评估。", 18, GREY)
    c.foot(12)
    return c.save(path)


# ---------------------------------------------------------------- 13 end
def s13(path):
    c = Sld(DARK)
    c.rect(120, 300, 120, 5, GOLD)
    c.text(120, 350, "以粮芯，守良心", 96, (238, 248, 242), True)
    c.text(120, 480, "让每一个罐，都有人看着", 40, MINT)
    c.text(120, 560, "GrainCore　｜　粮芯智酿　｜　基于 OpenHarmony 的粮油酿造行业 AI 智能体原生应用", 22, (150, 172, 160))
    c.line([(120, 660), (1800, 660)], (58, 78, 68), 2)
    c.text(120, 700, "陕西师范大学　·　团队名称待定　·　2026 年 11 月", 20, (150, 172, 160))
    c.text(120, 742, "技术方案 · 路演 PPT · 演示视频", 20, (110, 130, 120))
    return c.save(path)


SLIDES = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13]


def render_all():
    os.makedirs(OUT, exist_ok=True)
    paths = []
    for i, fn in enumerate(SLIDES, start=1):
        p = os.path.join(OUT, f"slide-{i:02d}.png")
        paths.append(fn(p))
    return paths


def pack_pptx(paths, out_path):
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for p in paths:
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(p, 0, 0, width=prs.slide_width, height=prs.slide_height)
    prs.save(out_path)
    return out_path


if __name__ == "__main__":
    ps = render_all()
    for p in ps:
        print(p)
    print(pack_pptx(ps, os.path.join(ROOT, "ppt", "粮芯智酿-路演PPT-V1.0.pptx")))
