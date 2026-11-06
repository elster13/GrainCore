# -*- coding: utf-8 -*-
"""Draw 5 high-fidelity UI prototypes for GrainCore (pure PIL, no browser)."""
import os
from PIL import Image, ImageDraw, ImageFont

S = 3
W, H = 390, 844
F = "C:/Windows/Fonts/msyh.ttc"
FB = "C:/Windows/Fonts/msyhbd.ttc"

GREEN = (31, 107, 74)
GREEN_D = (18, 64, 44)
GREEN_L = (236, 244, 239)
GOLD = (232, 179, 58)
GOLD_D = (176, 126, 26)
GOLD_L = (253, 246, 228)
RED = (200, 64, 47)
RED_L = (251, 236, 233)
INK = (28, 36, 33)
GREY = (110, 123, 117)
GREY_L = (240, 243, 241)
LINE = (228, 233, 230)
CARD = (255, 255, 255)
BG = (246, 248, 246)

_fc = {}


def f(sz, bold=False):
    k = (sz, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else F, int(round(sz * S)))
    return _fc[k]


class Scr:
    def __init__(self, bg=BG):
        self.img = Image.new("RGB", (W * S, H * S), bg)
        self.d = ImageDraw.Draw(self.img)

    # ---------- primitives
    def rect(self, x, y, w, h, fill, outline=None, r=0, width=1):
        if r:
            self.d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S,
                                     fill=fill, outline=outline, width=max(1, int(width * S)))
        else:
            self.d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], fill=fill,
                             outline=outline, width=max(1, int(width * S)))

    def text(self, x, y, s, size=12, color=INK, bold=False, anchor="la"):
        self.d.text((x * S, y * S), s, font=f(size, bold), fill=color, anchor=anchor)

    def ctext(self, cx, cy, s, size=12, color=INK, bold=False):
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

    def block(self, x, y, w, s, size=12, color=INK, bold=False, lh=1.55):
        lines = self.wrap(s, size, w, bold)
        for i, ln in enumerate(lines):
            self.text(x, y + i * size * lh, ln, size, color, bold)
        return len(lines) * size * lh

    def pill(self, x, y, w, h, label, fill, color, size=10, bold=True):
        self.rect(x, y, w, h, fill, r=h / 2)
        self.ctext(x + w / 2, y + h / 2 + 0.5, label, size, color, bold)

    def line(self, pts, color=LINE, width=1):
        self.d.line([(p[0] * S, p[1] * S) for p in pts], fill=color,
                    width=max(1, int(width * S)), joint="curve")

    def dash(self, x1, y1, x2, y2, color=RED, width=1, seg=6, gap=5):
        import math
        L = math.hypot(x2 - x1, y2 - y1)
        n = int(L // (seg + gap)) + 1
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        for i in range(n):
            a = i * (seg + gap)
            b = min(a + seg, L)
            self.d.line([((x1 + ux * a) * S, (y1 + uy * a) * S),
                         ((x1 + ux * b) * S, (y1 + uy * b) * S)],
                        fill=color, width=max(1, int(width * S)))

    def chevron(self, cx, cy, color=GREY, w=5, h=5, lw=1.6):
        self.d.line([((cx - w) * S, (cy - h) * S), (cx * S, (cy + h) * S), ((cx + w) * S, (cy - h) * S)],
                    fill=color, width=max(1, int(lw * S)), joint="curve")

    def magnifier(self, cx, cy, color=GREY):
        self.circle(cx, cy, 5.5, None, color, 1.6)
        self.d.line([((cx + 4) * S, (cy + 4) * S), ((cx + 9) * S, (cy + 9) * S)],
                    fill=color, width=int(1.8 * S))

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                       fill=fill, outline=outline, width=max(1, int(width * S)))

    # ---------- chrome
    def status_bar(self, dark=False):
        c = (255, 255, 255) if dark else GREY
        self.text(20, 12, "09:41", 11, c, True)
        # signal
        for i, hh in enumerate((3, 5, 7, 9)):
            self.rect(300 + i * 5, 21 - hh, 3, hh, c, r=1)
        # wifi
        for i, rr in enumerate((4, 7, 10)):
            self.d.arc([(330 - rr + 5) * S, (23 - rr * 0.75) * S, (330 + rr + 5) * S, (23 + rr * 1.25) * S],
                       start=200, end=340, fill=c, width=int(1.2 * S))
        # battery
        self.rect(352, 14, 18, 9, None, c, r=2.5, width=1)
        self.rect(354.5, 16.5, 12, 4, c, r=1)
        self.rect(371, 16.5, 1.8, 4, c, r=0.8)

    def nav(self, title, sub=None, back=True):
        self.text(20, 56, "‹" if back else "", 22, INK, False)
        self.text(38 if back else 20, 52, title, 16, INK, True)
        if sub:
            self.text(38 if back else 20, 74, sub, 9.5, GREY)

    def tabbar(self, active=0):
        y = H - 62
        self.rect(0, y, W, 62, CARD)
        self.line([(0, y), (W, y)], LINE)
        items = ["驾驶舱", "罐区", "对话", "巡检", "我的"]
        for i, name in enumerate(items):
            cx = 39 + i * 78
            on = (i == active)
            col = GREEN if on else (150, 160, 155)
            if i == 0:
                self.rect(cx - 7, y + 10, 14, 14, col, r=4)
            elif i == 1:
                for r_ in range(2):
                    for c_ in range(2):
                        self.rect(cx - 8 + c_ * 9, y + 10 + r_ * 9, 6.5, 6.5, col, r=2)
            elif i == 2:
                self.rect(cx - 8, y + 11, 16, 11, col, r=5)
                self.rect(cx - 3, y + 21, 4, 4, col, r=1)
            elif i == 3:
                self.circle(cx, y + 16, 7, None, col, 2)
            else:
                self.circle(cx, y + 13, 4.5, col)
                self.d.pieslice([(cx - 8) * S, (y + 19) * S, (cx + 8) * S, (y + 34) * S],
                                start=180, end=360, fill=col)
            self.ctext(cx, y + 40, name, 8.6, GREEN if on else GREY, on)

    def card(self, x, y, w, h, r=14, fill=CARD, stroke=None):
        self.rect(x, y, w, h, fill, stroke, r=r)

    def save(self, path):
        self.img.save(path, "PNG", optimize=True)
        return path


# ------------------------------------------------------------------ 1 dashboard
def dashboard(path):
    c = Scr()
    c.status_bar()
    c.text(20, 92, "三号浸出车间", 11, GREY)
    c.chevron(103, 98, GREY)
    c.circle(358, 97, 13, GREEN_L)
    c.ctext(358, 97, "王", 10, GREEN, True)
    c.text(20, 118, "早上好，王工", 21, INK, True)
    c.text(20, 148, "11 月 2 日 周一 · 晴 12℃ · 待办 2 项", 9.5, GREY)

    # KPI 2x2
    kpis = [("在库罐数", "186", "个", "+2", GREEN),
            ("今日告警", "3", "条", "1 未处置", RED),
            ("风险罐", "2", "个", "较昨日 -1", GOLD_D),
            ("本月减损", "1.8", "万元", "测算口径", GREEN)]
    for i, (lab, val, unit, sub, col) in enumerate(kpis):
        x = 20 + (i % 2) * 179
        y = 172 + (i // 2) * 88
        c.card(x, y, 167, 78)
        c.text(x + 14, y + 12, lab, 9.5, GREY)
        c.text(x + 14, y + 30, val, 24, col, True)
        c.text(x + 14 + c.tw(val, 24, True) + 4, y + 42, unit, 9.5, GREY)
        c.text(x + 14, y + 60, sub, 8.4, GREY)

    c.text(20, 366, "今日重点关注", 13, INK, True)
    c.text(330, 368, "全部 ›", 9.5, GREEN)

    c.card(20, 390, 350, 96, stroke=(246, 222, 216))
    c.rect(20, 390, 4, 96, RED, r=2)
    c.text(34, 402, "T-003 发酵罐", 13, INK, True)
    c.pill(292, 400, 62, 18, "高风险 0.68", RED_L, RED, 8.6)
    c.text(34, 424, "上层 14.2℃ 超窗口 0.8℃ · 持续 2 h", 9.5, GREY)
    c.text(34, 444, "建议：14:00 前通风 40 min，冷机 4℃→3℃", 9.2, GREEN_D)
    c.text(34, 462, "预计风险降至 0.21 · 能耗 +6.4 kWh", 8.6, GREY)

    # agent banner
    c.card(20, 500, 350, 104, fill=GREEN)
    c.text(34, 512, "粮芯 Agent · 自主判断", 10.5, (196, 220, 208), True)
    c.text(34, 534, "3 号罐上层积热，非对流不足", 11.5, (255, 255, 255), True)
    c.text(34, 556, "已检索 3 条相似工况，处置有效 2 条。", 9.2, (206, 226, 216))
    c.pill(34, 574, 84, 22, "去处理", (255, 255, 255), GREEN_D, 9.5)

    c.text(20, 622, "待办", 13, INK, True)
    c.text(330, 624, "全部 ›", 9.5, GREEN)
    todos = [("复拍 A-12 罐口密封圈", "14:00 前 · 巡检", GOLD_D),
             ("确认 T-003 通风建议", "值班长待签 · 工艺", RED)]
    for i, (t, s_, col) in enumerate(todos):
        y = 646 + i * 56
        c.card(20, y, 350, 48)
        c.rect(20, y, 3, 48, col, r=1.5)
        c.text(34, y + 9, t, 10, INK, True)
        c.text(34, y + 28, s_, 8.6, GREY)
        c.text(330, y + 17, "›", 13, GREY)

    c.tabbar(0)
    return c.save(path)


# ------------------------------------------------------------------ 2 overview
def overview(path):
    c = Scr()
    c.status_bar()
    c.nav("罐区总览", "三号浸出车间 · 186 个罐位", back=False)
    c.magnifier(348, 62, GREY)

    chips = [("全部", True), ("浸出", False), ("发酵", False), ("成品", False)]
    x = 20
    for name, on in chips:
        w = c.tw(name, 10) + 26
        c.pill(x, 92, w, 26, name, GREEN if on else CARD, (255, 255, 255) if on else GREY, 10)
        if not on:
            c.rect(x, 92, w, 26, None, LINE, r=13)
        x += w + 8

    names = ["T-001", "T-002", "T-003", "T-004", "T-005", "T-006",
             "T-007", "T-008", "T-009", "T-010", "T-011", "T-012"]
    temps = [12.8, 11.9, 14.2, 13.4, 12.1, 10.8, 15.6, 12.3, 11.7, 13.9, 12.6, 14.8]
    risks = [0.12, 0.08, 0.68, 0.21, 0.05, 0.03, 0.81, 0.14, 0.06, 0.24, 0.11, 0.42]
    for i in range(12):
        x = 20 + (i % 3) * 119
        y = 134 + (i // 3) * 92
        r = risks[i]
        fill = RED_L if r > 0.6 else (GOLD_L if r > 0.2 else CARD)
        stroke = (236, 200, 194) if r > 0.6 else ((232, 214, 170) if r > 0.2 else LINE)
        c.card(x, y, 111, 84, fill=fill, stroke=stroke)
        dot = RED if r > 0.6 else (GOLD if r > 0.2 else GREEN)
        c.circle(x + 99, y + 14, 3.2, dot)
        c.text(x + 10, y + 10, names[i], 10, INK, True)
        c.text(x + 10, y + 30, f"{temps[i]}℃", 15, RED if r > 0.6 else INK, True)
        c.text(x + 10, y + 54, "上层 · 水分 13.9%", 7.6, GREY)
        c.text(x + 10, y + 68, f"风险 {r:.2f}", 7.6, dot, True)

    c.rect(20, 512, 350, 34, CARD, LINE, r=10)
    c.text(34, 521, "正常 176", 9, GREEN, True)
    c.circle(96, 528, 3, GREEN)
    c.text(106, 521, "预警 8", 9, GOLD_D, True)
    c.text(156, 521, "告警 2", 9, RED, True)
    c.text(206, 521, "离线 0", 9, GREY, True)
    c.text(296, 521, "按风险排序", 8.6, GREEN)
    c.chevron(352, 528, GREEN, 3.6, 3.6, 1.3)

    c.text(20, 564, "最近风险变化", 12, INK, True)
    c.card(20, 588, 350, 130)
    pts = [(0.62, 0), (0.58, 1), (0.52, 2), (0.55, 3), (0.61, 4), (0.68, 5), (0.72, 6)]
    px, py, pw, ph = 40, 606, 310, 86
    c.line([(px, py + ph), (px + pw, py + ph)], LINE)
    coords = [(px + i * pw / 6, py + ph - v * ph * 1.05) for v, i in pts]
    c.line(coords, GREEN, 2)
    for x_, y_ in coords:
        c.circle(x_, y_, 2.6, GREEN)
    c.text(px, py + ph + 8, "10-27", 7.5, GREY)
    c.text(px + pw - 22, py + ph + 8, "11-02", 7.5, GREY)
    c.text(px + 6, py + 6, "0.72", 8, GOLD_D, True)

    c.tabbar(1)
    return c.save(path)


# ------------------------------------------------------------------ 3 detail
def detail(path):
    c = Scr()
    c.status_bar()
    c.nav("T-003 发酵罐", "啤酒主发酵 · 批次 B-20261102-03 · 容积 1200 m³")
    c.pill(300, 52, 70, 22, "预警", GOLD_L, GOLD_D, 9.5)

    # tank cutaway
    c.card(20, 100, 350, 250)
    tx, ty, tw_, th = 118, 120, 118, 190
    c.rect(tx, ty, tw_, th, (247, 250, 248), (206, 218, 210), r=10, width=1.4)
    c.rect(tx + 3, ty + 6, tw_ - 6, 34, (244, 232, 228), r=6)     # gas/top
    c.rect(tx + 3, ty + 42, tw_ - 6, 66, (250, 228, 222), r=0)    # upper hot
    c.rect(tx + 3, ty + 108, tw_ - 6, 50, (252, 242, 218), r=0)   # mid
    c.rect(tx + 3, ty + 158, tw_ - 6, 28, (228, 241, 233), r=0)   # bottom
    c.rect(tx + 3, ty + 158, tw_ - 6, 28, None, None, r=0)
    # level line
    c.line([(tx + 3, ty + 40), (tx + tw_ - 3, ty + 40)], (150, 170, 160), 1)
    for (yy, lab, val, col) in [(ty + 24, "气相", "0.12 MPa", GREY),
                                (ty + 74, "上层", "14.2℃", RED),
                                (ty + 132, "中层", "12.8℃", GOLD_D),
                                (ty + 172, "下层", "9.6℃", GREEN)]:
        c.text(20, yy - 6, lab, 9, GREY)
        c.text(59, yy - 7, val, 11, col, True)
        c.line([(96, yy), (tx + 2, yy)], (214, 222, 217), 1)
        c.circle(tx + tw_ - 3, yy, 2.4, col)
    c.text(tx - 6, ty + th + 6, "液位 78% · 罐压 0.12 MPa", 8.2, GREY)

    # metric row
    metrics = [("CO2", "0.4%", GREEN), ("水分", "13.9%", GREEN), ("能耗", "18.2 kWh", GREY)]
    for i, (lab, val, col) in enumerate(metrics):
        x = 20 + i * 119
        c.card(x, 362, 111, 62)
        c.text(x + 12, 372, lab, 8.6, GREY)
        c.text(x + 12, 388, val, 13, col, True)

    # trend
    c.text(20, 440, "近 48 小时上层温度", 11, INK, True)
    c.text(300, 441, "阈值 13.4℃", 8.4, RED)
    c.card(20, 462, 350, 118)
    px, py, pw, ph = 40, 480, 310, 78
    c.line([(px, py + ph), (px + pw, py + ph)], LINE)
    c.dash(px, py + ph * 0.28, px + pw, py + ph * 0.28, (224, 150, 140), 1.2)
    vals = [0.62, 0.58, 0.55, 0.6, 0.66, 0.63, 0.7, 0.78, 0.74, 0.8, 0.86, 0.9]
    coords = [(px + i * pw / (len(vals) - 1), py + ph - v * ph) for i, v in enumerate(vals)]
    c.line(coords, RED, 2)
    c.circle(coords[-1][0], coords[-1][1], 3.2, RED)
    c.text(px, py + ph + 6, "10-31", 7.4, GREY)
    c.text(px + pw / 2 - 12, py + ph + 6, "11-01", 7.4, GREY)
    c.text(px + pw - 20, py + ph + 6, "11-02", 7.4, GREY)

    # agent suggestion
    c.card(20, 592, 350, 190, stroke=(206, 226, 214))
    c.pill(32, 602, 96, 20, "一罐一策 · 建议", GREEN_L, GREEN_D, 8.6)
    c.text(32, 632, "上层积热，非对流不足所致", 11.5, INK, True)
    c.block(32, 654, 326, "14:00 启动 2 号风机通风 40 min；冷机设定值 4℃→3℃。", 9.4, GREY)
    c.text(32, 700, "预期 2 h 内上层回落至 12.9℃ · 风险 0.68 → 0.21", 8.8, GREEN_D, True)
    c.text(32, 718, "依据：GB/T 4927 · 工艺规程 §4.3.2 · 相似工况 3 条", 8.2, GREY)
    c.pill(32, 742, 152, 30, "确认执行", GREEN, (255, 255, 255), 10.5)
    c.pill(192, 742, 96, 30, "查看依据", GREY_L, GREY, 10)
    return c.save(path)


# ------------------------------------------------------------------ 4 chat
def chat(path):
    c = Scr()
    c.status_bar()
    c.nav("粮芯 Agent", "在线 · 端云双模 · 端侧小模型已就绪")
    c.circle(352, 62, 4, GREEN)

    # user bubble
    c.rect(196, 96, 174, 44, GREEN, r=14)
    c.text(208, 106, "三号罐这两天是不是有点热？", 10.5, (255, 255, 255))
    c.ctext(150, 118, "", 8, GREY)

    # agent bubble
    c.card(20, 152, 300, 60, fill=CARD, stroke=LINE)
    c.block(32, 162, 276, "是的。近 48 小时上层升温 1.6℃，比同期均值高 0.9℃，已越过工艺窗口。", 10, INK)
    c.text(20, 220, "10:42", 8, GREY)

    # tool cards
    tools = [("查询遥测 · T-003", "6 项指标已返回", "0.8 s", GREEN),
             ("检索罐史 · 相似工况", "命中 3 条，有效处置 2 条", "1.2 s", GREEN)]
    y = 238
    for name, res, dur, col in tools:
        c.card(20, y, 300, 48, fill=GREY_L, stroke=None, r=12)
        c.circle(36, y + 18, 4, col)
        c.text(48, y + 8, name, 9.6, INK, True)
        c.text(48, y + 26, res, 8.4, GREY)
        c.text(272, y + 18, dur, 8, GREY)
        y += 56

    # conclusion card
    c.card(20, y + 4, 320, 132, stroke=(206, 226, 214))
    c.text(32, y + 14, "判断", 9, GREEN_D, True)
    c.block(32, y + 30, 296, "局部积热（非对流不足），霉变/风味偏离风险 0.68。", 9.6, INK)
    c.text(32, y + 66, "建议", 9, GREEN_D, True)
    c.block(32, y + 82, 296, "通风 40 min + 冷机降 1℃，需值班长确认。", 9.6, INK)
    c.pill(32, y + 108, 92, 22, "一键下发", GREEN, (255, 255, 255), 9)
    c.pill(132, y + 108, 76, 22, "追问", GREY_L, GREY, 9)

    # quick prompts
    qs = ["这批料什么时候出罐？", "三号罐历史处置记录", "生成今日班报"]
    qy = H - 172
    qx = 20
    for q in qs:
        wq = c.tw(q, 9) + 24
        if qx + wq > 372:
            break
        c.pill(qx, qy, wq, 26, q, CARD, GREY, 9, False)
        c.rect(qx, qy, wq, 26, None, LINE, r=13)
        qx += wq + 8

    # input bar
    c.rect(0, H - 92, W, 92, CARD)
    c.line([(0, H - 92), (W, H - 92)], LINE)
    c.rect(20, H - 76, 288, 44, GREY_L, r=22)
    c.text(34, H - 62, "问问罐区的情况…", 10, (150, 160, 155))
    c.circle(344, H - 54, 18, GREEN)
    c.text(338, H - 62, "→", 14, (255, 255, 255), True)
    return c.save(path)


# ------------------------------------------------------------------ 5 inspect
def inspect(path):
    c = Scr()
    c.status_bar()
    c.nav("巡检任务", "路线 A · 第 12 / 40 个点位")
    c.pill(300, 52, 70, 22, "进行中", GREEN_L, GREEN_D, 9)

    # camera viewfinder
    vx, vy, vw, vh = 20, 100, 350, 300
    c.rect(vx, vy, vw, vh, (38, 46, 42), r=16)
    # tank silhouette
    c.rect(vx + 96, vy + 46, 160, 210, (62, 74, 68), r=10)
    c.rect(vx + 96, vy + 150, 160, 12, (78, 92, 84), r=0)
    c.rect(vx + 96, vy + 200, 160, 12, (78, 92, 84), r=0)
    c.circle(vx + 176, vy + 36, 10, (62, 74, 68))
    # detection box
    c.rect(vx + 168, vy + 62, 62, 46, None, (255, 120, 100), r=4, width=2)
    c.pill(vx + 168, vy + 40, 74, 18, "霉斑 0.92", RED, (255, 255, 255), 8.4)

    # hints
    c.text(34, vy + vh - 26, "距离 0.8 m · 光照良好 · 已对准", 9, (222, 230, 225))

    # result card
    c.card(20, 416, 350, 128)
    c.text(32, 428, "A-12 罐口密封圈", 12, INK, True)
    c.pill(286, 426, 70, 20, "高置信", RED_L, RED, 8.6)
    c.block(32, 454, 320, "检测到霉斑，面积约 12 cm²，沿密封圈分布；疑似密封老化导致渗气。", 9.4, GREY)
    c.text(32, 500, "建议：清洁消毒 + 更换密封圈，48 h 内复拍", 9.2, GREEN_D)

    # actions
    c.pill(20, 562, 160, 46, "生成工单", GREEN, (255, 255, 255), 11)
    c.pill(190, 562, 100, 46, "重拍", GREY_L, GREY, 10.5)
    c.rect(190, 562, 100, 46, None, LINE, r=23)

    c.text(20, 628, "今日记录", 11, INK, True)
    for i, (t, s, col) in enumerate([("A-11 罐壁 · 正常", "漏检风险低", GREEN),
                                    ("A-10 法兰 · 疑似渗漏", "已派单 WO-2031", GOLD_D)]):
        y = 650 + i * 46
        c.card(20, y, 350, 40, fill=CARD, stroke=LINE)
        c.circle(36, y + 20, 4, col)
        c.text(48, y + 11, t, 9.6, INK)
        c.text(250, y + 11, s, 8.4, GREY)

    c.tabbar(3)
    return c.save(path)


if __name__ == "__main__":
    out = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore\assets\prototypes"
    os.makedirs(out, exist_ok=True)
    for fn, name in [(dashboard, "p1-dashboard.png"), (overview, "p2-overview.png"),
                     (detail, "p3-tankdetail.png"), (chat, "p4-agentchat.png"),
                     (inspect, "p5-inspect.png")]:
        print(fn(os.path.join(out, name)))
