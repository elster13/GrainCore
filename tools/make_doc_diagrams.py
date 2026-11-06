# -*- coding: utf-8 -*-
"""技术文档用的两张架构图（复用 make_diagrams 的画布）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_diagrams import (  # noqa: E402
    Canvas, GREEN, GREEN_D, GREEN_L, GOLD, GOLD_L, GREY, GREY_L, INK, RED, WHITE,
)

OUT = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore\assets\diagrams"


def box(c, x, y, w, h, name, desc="", fill=WHITE, stroke=GREEN_L, name_color=GREEN_D, size=13):
    c.rbox(x, y, w, h, fill, stroke, r=9, width=1.4)
    if desc:
        c.ctext(x + w / 2, y + h / 2 - 10, name, size, True, name_color)
        c.ctext(x + w / 2, y + h / 2 + 12, desc, 9.6, False, GREY)
    else:
        c.ctext(x + w / 2, y + h / 2, name, size, True, name_color)


def fig_cloud(path):
    c = Canvas(1600, 1000)
    c.text(46, 26, "图 1  端云协同架构", 19, True, GREEN)
    c.text(46, 54, "端侧负责交互与离线，服务端负责数据、规则与模型代理", 11.5, False, GREY)

    # ---------------- App
    c.rbox(46, 92, 470, 700, GREEN_L, GREEN_L, r=14)
    c.text(62, 104, "① 端侧：OpenHarmony 应用", 13, True, GREEN_D)
    box(c, 66, 140, 430, 96, "界面层（ArkUI）", "罐区 · 告警 · 关于 · 罐详情 · 对话 · 工单")
    box(c, 66, 252, 430, 96, "状态与编排", "@State 页面状态 · Agent 会话状态 · 加载/错误态")
    box(c, 66, 364, 430, 96, "数据访问 ApiClient", "HTTPS 拉取 · 超时重试 · 失败回落本地")
    box(c, 66, 476, 430, 96, "本地缓存 RDB / 首选项", "最近一次数据 · 离线工单 · 服务器地址", fill=WHITE, stroke=GOLD_L)
    box(c, 66, 588, 430, 84, "离线规则引擎", "无网时仍可判读与给建议", fill=GOLD_L, stroke=GOLD, name_color=(150, 106, 20))
    c.ctext(281, 700, "断网 → 只用本地数据与规则，界面不空白", 9.6, False, GREY)
    c.text(62, 726, "端侧不保存任何密钥", 10.5, True, RED)

    # ---------------- Server
    c.rbox(596, 92, 500, 700, GREY_L, GREY_L, r=14)
    c.text(612, 104, "② 服务端：FastAPI（部署在值班室电脑 / 内网服务器）", 12.5, True, (70, 80, 76))
    box(c, 616, 140, 460, 74, "REST 接口层", "/api/tanks · /api/alarms · /api/work_orders · /agent/chat")
    box(c, 616, 228, 460, 74, "规则引擎", "风险分 · 规则命中 · 处置建议（与端侧同算法）")
    box(c, 616, 316, 460, 74, "Agent 编排", "最多 3 轮工具调用 · 超轮次降级")
    box(c, 616, 404, 460, 74, "工具层（5 个）", "读数 / 趋势 / 历史 / 风险 / 建单")
    box(c, 616, 492, 460, 74, "模型代理", "持有 Key · 限流 · 日志 · 失败回退规则")
    box(c, 616, 580, 460, 74, "数据库（SQLite / MySQL）", "tanks · readings · work_orders · outcomes · alarms")
    c.ctext(846, 690, "外部只能通过接口访问，不给设备直连数据库", 9.6, False, GREY)
    c.text(612, 716, "Key 只存在于这里的环境变量", 10.5, True, RED)

    # ---------------- LLM
    c.rbox(1160, 180, 394, 200, GOLD_L, GOLD_L, r=14)
    c.text(1176, 192, "③ 云端大模型", 13, True, (150, 106, 20))
    box(c, 1180, 222, 354, 60, "Chat Completions", "function calling（工具调用）", fill=WHITE, stroke=GOLD)
    box(c, 1180, 294, 354, 60, "职责边界", "只选工具、只组织语言，不碰数值", fill=WHITE, stroke=GOLD)
    c.ctext(1357, 398, "超时 / 报错 / 无 Key → 服务端回退规则", 9.6, False, (150, 106, 20))

    # ---------------- field
    c.rbox(46, 836, 1508, 128, WHITE, GREY_L, r=14)
    c.text(62, 848, "④ 现场设备与网关（本作品用脚本模拟）", 12.5, True, (70, 80, 76))
    box(c, 66, 880, 300, 66, "传感器", "温度探头 · 水分仪 · 液位计", fill=GREY_L, stroke=GREY_L)
    box(c, 400, 880, 300, 66, "网关 / PLC", "Modbus · 串口 · 4-20mA", fill=GREY_L, stroke=GREY_L)
    box(c, 734, 880, 300, 66, "模拟网关脚本", "每 30 秒 POST 一条读数", fill=GREY_L, stroke=GREY_L, name_color=(70, 80, 76))

    # ---------------- arrows
    c.arrow(596, 440, 520, 440, GREEN, 2.6)
    c.arrow(520, 470, 596, 470, GREY, 2.6)
    c.text(524, 418, "HTTPS/JSON", 9.2, False, GREEN)
    c.arrow(1096, 300, 1160, 300, GOLD, 2.6)
    c.text(1100, 276, "HTTPS", 9.2, False, (150, 106, 20))
    c.arrow(884, 836, 884, 800, (170, 184, 176), 2.4, 12)
    c.text(894, 812, "写读数", 9.2, False, GREY)
    return c.save(path)


def fig_app(path):
    c = Canvas(1600, 900)
    c.text(46, 26, "图 2  原生应用架构（ArkTS / Stage 模型）", 19, True, GREEN)
    c.text(46, 54, "从上到下依赖，越往下越稳定；带 * 的模块为设计中，当前版本未实现", 11.5, False, GREY)

    L, R = 46, 1554
    W = R - L

    def band(y, h, label, fill, stroke, color):
        c.rbox(L, y, W, h, fill, fill, r=12)
        c.text(L + 16, y + 10, label, 12.5, True, color)

    def chips(y, h, names, fill, stroke, color, size=11.2, gap=12, pad=16):
        n = len(names)
        bw = (W - pad * 2 - gap * (n - 1)) / n
        for i, name in enumerate(names):
            x = L + pad + i * (bw + gap)
            c.rbox(x, y, bw, h, fill, stroke, r=8, width=1.3)
            c.ctext(x + bw / 2, y + h / 2, name, size, True, color)

    band(88, 168, "① 表现层 · ArkUI 声明式界面", GREEN_L, GREEN_L, GREEN_D)
    chips(120, 54, ["罐区", "告警", "关于", "罐详情", "Agent 对话", "工单"], WHITE, GREEN_L, GREEN_D)
    chips(184, 44, ["TankGauge 分层色带", "状态色条", "建议卡片", "工具调用步骤"], WHITE, GREEN_L, GREY, 10.4)

    band(280, 116, "② 应用层 · 页面编排与状态", WHITE, GREY_L, GREY)
    chips(314, 56, ["刷新与筛选", "路由参数", "加载 / 空 / 错误态", "会话状态", "确认后建单"], GREY_L, GREY_L, (70, 80, 76), 10.8)

    band(420, 116, "③ 服务层 · 网络与本地数据", GOLD_L, GOLD_L, (150, 106, 20))
    chips(454, 56, ["ApiClient", "本地 Mock / 缓存", "规则引擎", "服务器地址配置", "工单读写"], WHITE, GOLD, (120, 90, 20), 10.6)

    band(560, 116, "④ 平台能力 · OpenHarmony 原生接口", GREY_L, GREY_L, (70, 80, 76))
    chips(594, 56, ["@kit.NetworkKit (http)", "RDB 关系库 *", "首选项", "通知 *", "相机 *"], WHITE, GREY_L, (70, 80, 76), 10.4)

    c.rbox(L, 700, W, 66, GREEN_D, GREEN_D, r=12)
    c.ctext((L + R) / 2, 725, "⑤ 系统底座 · OpenHarmony 6.0（API 20）· Stage 模型 · ArkTS · 应用沙箱", 11.4, True, WHITE)
    c.ctext((L + R) / 2, 749, "* 标记项为设计中的模块，当前版本未实现", 9.4, False, (206, 224, 214))

    c.text(L, 806, "已实现：罐区 / 告警 / 关于 / 罐详情 / Agent 对话 / 工单，分层色带与工具调用步骤，ApiClient 与服务器地址配置，规则引擎与本地兜底数据。", 10.4, False, GREY)
    c.text(L, 832, "设计中：RDB 离线缓存、系统通知、相机取证。", 10.4, False, GREY)
    c.text(L, 858, "这样划分的原因：页面只负责显示，取数与规则在服务层，换数据源只改 ApiClient 一处。", 10.4, False, GREY)
    return c.save(path)


if __name__ == "__main__":
    print(fig_cloud(os.path.join(OUT, "fig-端云协同.png")))
    print(fig_app(os.path.join(OUT, "fig-应用架构.png")))
