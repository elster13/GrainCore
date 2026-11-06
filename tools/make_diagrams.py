# -*- coding: utf-8 -*-
"""Generate GrainCore architecture diagrams as high-res PNGs (PIL, no external deps)."""
import os
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
FONT = "C:/Windows/Fonts/msyh.ttc"
FONTB = "C:/Windows/Fonts/msyhbd.ttc"

GREEN = (31, 107, 74)
GREEN_D = (18, 64, 44)
GREEN_L = (236, 244, 239)
GREEN_M = (198, 220, 207)
GOLD = (198, 146, 28)
GOLD_L = (253, 247, 232)
GOLD_M = (238, 214, 160)
INK = (28, 36, 33)
GREY = (110, 123, 117)
GREY_L = (243, 245, 244)
WHITE = (255, 255, 255)
RED = (200, 64, 47)

_cache = {}


def f(size, bold=False):
    key = (size, bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONTB if bold else FONT, int(round(size * S)))
    return _cache[key]


class Canvas:
    def __init__(self, w, h, bg=WHITE):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (int(w * S), int(h * S)), bg)
        self.d = ImageDraw.Draw(self.img)

    def rbox(self, x, y, w, h, fill=WHITE, outline=None, r=10, width=1.6):
        self.d.rounded_rectangle(
            [x * S, y * S, (x + w) * S, (y + h) * S],
            radius=r * S, fill=fill, outline=outline,
            width=max(1, int(round(width * S))),
        )

    def line(self, pts, color=GREY, width=1.6):
        self.d.line([(p[0] * S, p[1] * S) for p in pts], fill=color,
                    width=max(1, int(round(width * S))), joint="curve")

    def text(self, x, y, s, size=13, bold=False, color=INK, anchor="la", spacing=3):
        self.d.multiline_text((x * S, y * S), s, font=f(size, bold), fill=color,
                              anchor=anchor, spacing=spacing * S)

    def ctext(self, cx, cy, s, size=13, bold=False, color=INK, spacing=3):
        self.d.multiline_text((cx * S, cy * S), s, font=f(size, bold), fill=color,
                              anchor="mm", spacing=spacing * S, align="center")

    def arrow(self, x1, y1, x2, y2, color=GREY, width=2.2, head=9):
        import math
        self.line([(x1, y1), (x2, y2)], color, width)
        ang = math.atan2(y2 - y1, x2 - x1)
        for sgn in (+1, -1):
            a = ang + sgn * math.radians(26)
            self.line([(x2, y2), (x2 - head * math.cos(a) * 1.4, y2 - head * math.sin(a) * 1.4)],
                      color, width)

    def save(self, path):
        self.img.save(path, "PNG", optimize=True)
        return path


def title(c, main, sub=None):
    c.text(46, 26, main, 19, True, GREEN)
    if sub:
        c.text(46, 54, sub, 11.5, False, GREY)


# ---------------------------------------------------------------- diagram 1
def diagram_cloud_device(path):
    W, H = 1480, 858
    c = Canvas(W, H)
    title(c, "图 1  粮芯智酿端云协同架构",
          "端侧实时自治、云侧全局推理、断网可降级 —— 三方各司其职")

    L, R = 46, 1434
    BW = R - L

    # ---- band 1: cloud
    y = 84
    c.rbox(L, y, BW, 172, GREEN_L, GREEN_M, r=12)
    c.text(L + 16, y + 10, "① 云端智能层（中心侧、训练与全局推理）", 12.5, True, GREEN_D)
    items = [("大模型服务", "工艺推理 / 多模态识别\n长上下文罐史理解"),
             ("Agent 编排中心", "工具注册 / 任务路由\n多 Agent 协同 / 超时兜底"),
             ("工艺知识库", "工艺参数图谱\n国标与企业 SOP"),
             ("设备影射", "罐区数字孪生\n状态一致性与回放"),
             ("业务中台", "ERP / MES / 称重\n批次与损耗台账")]
    n = len(items)
    gap = 14
    bw = (BW - 32 - gap * (n - 1)) / n
    for i, (name, desc) in enumerate(items):
        x = L + 16 + i * (bw + gap)
        c.rbox(x, y + 40, bw, 116, WHITE, GREEN_M, r=9, width=1.4)
        c.ctext(x + bw / 2, y + 66, name, 13, True, GREEN_D)
        c.ctext(x + bw / 2, y + 122, desc, 10.2, False, GREY)

    # ---- band 2: channel
    y2 = 292
    c.rbox(L, y2, BW, 54, GOLD_L, GOLD_M, r=10)
    c.ctext((L + R) / 2, y2 + 27,
            "② 端云安全通道   ｜   分布式软总线、TLS 1.3 双向认证、MQTT/WebSocket 长连接、断点续传、模型与策略差量下发",
            11.5, True, (140, 100, 20))

    # ---- band 3: device
    y3 = 384
    c.rbox(L, y3, BW, 190, GOLD_L, GOLD_M, r=12)
    c.text(L + 16, y3 + 10, "③ 端侧 OpenHarmony 设备（原生应用运行域、端侧小模型实时自治）", 12.5, True, (140, 100, 20))
    devs = [("巡检手持终端", "平板 / 手机\n相机 + 红外 + NFC 打卡"),
            ("车间看板大屏", "罐区总览 / 告警墙\n分布式流转接收工单"),
            ("边缘智能网关", "RK3568 / 4G 回传\n本地推理与协议转换"),
            ("值班员手机", "跨设备接续\n语音问数 / 一键处置")]
    gap = 16
    bw = (BW - 32 - gap * (len(devs) - 1)) / len(devs)
    for i, (name, desc) in enumerate(devs):
        x = L + 16 + i * (bw + gap)
        c.rbox(x, y3 + 44, bw, 130, WHITE, GOLD_M, r=9, width=1.4)
        c.ctext(x + bw / 2, y3 + 70, name, 13.5, True, (120, 84, 14))
        c.ctext(x + bw / 2, y3 + 132, desc, 10.4, False, GREY)
        c.rbox(x + bw - 92, y3 + 92, 78, 22, GOLD, GOLD, r=11, width=0)
        c.ctext(x + bw - 53, y3 + 103, "端侧小模型", 8.8, True, WHITE)

    # ---- band 4: field
    y4 = 624
    c.rbox(L, y4, BW, 176, GREY_L, (208, 214, 211), r=12)
    c.text(L + 16, y4 + 10, "④ 现场感知与执行（Modbus / CAN / IO-Link 经网关接入）", 12.5, True, (70, 80, 76))
    sens = ["温湿度探头\n罐内三层", "气体传感\nCO₂/乙醇/溶剂", "液位、压力、流量\n料位计量",
            "红外热像\n罐壁温差", "高清相机\n霉斑/渗漏", "执行机构\n风机、冷机、阀门"]
    gap = 12
    bw = (BW - 32 - gap * (len(sens) - 1)) / len(sens)
    for i, name in enumerate(sens):
        x = L + 16 + i * (bw + gap)
        c.rbox(x, y4 + 42, bw, 116, WHITE, (208, 214, 211), r=8, width=1.3)
        c.ctext(x + bw / 2, y4 + 100, name, 10.4, False, (60, 70, 66))

    # ---- arrows
    def gap_arrows(y_top, y_bot):
        mid_l, mid_r = L + 150, R - 150
        c.arrow(mid_l, y_bot - 4, mid_l, y_top + 4, GREEN, 2.2)
        c.arrow(mid_r, y_top + 4, mid_r, y_bot - 4, GOLD, 2.2)

    gap_arrows(256, 292)
    gap_arrows(346, 384)
    gap_arrows(574, 624)
    c.text(L + 158, 274, "遥测 / 图像 / 告警 上行", 9.6, False, GREEN)
    c.text(R - 158, 274, "策略 / 指令 / 模型 下行", 9.6, False, (150, 106, 20), anchor="ra")
    c.text(L + 158, 600, "原生采集 SDK（@ohos.sensor、camera、网关代理）", 9.6, False, GREY)

    # legend
    c.text(L, 818, "注：断网自治：网关侧保留 72 小时数据与规则引擎，云端不可达时按最近策略继续闭环，恢复后差量补传。", 10, False, GREY)
    return c.save(path)


# ---------------------------------------------------------------- diagram 2
def diagram_app_arch(path):
    W, H = 1480, 872
    c = Canvas(W, H)
    title(c, "图 2  粮芯智酿原生应用架构（ArkTS / Stage 模型）",
          "表现层 → 领域服务层 → 平台能力层 → 系统底座，依赖单向向下，测试可注入")

    L, R = 46, 1434
    BW = R - L

    def band(y, h, label, fill, border, label_color):
        c.rbox(L, y, BW, h, fill, border, r=12)
        c.text(L + 16, y + 10, label, 12.5, True, label_color)

    def chips(y, h, names, fill, border, color, size=11.2, gap=12, pad=16, bold=True):
        n = len(names)
        bw = (BW - pad * 2 - gap * (n - 1)) / n
        for i, name in enumerate(names):
            x = L + pad + i * (bw + gap)
            c.rbox(x, y, bw, h, fill, border, r=8, width=1.3)
            c.ctext(x + bw / 2, y + h / 2, name, size, bold, color)
        return bw

    # layer 1 UI
    band(84, 214, "① 表现层、ArkUI 声明式界面（一多适配：手机 / 平板 / 大屏）", GREEN_L, GREEN_M, GREEN_D)
    chips(122, 54, ["驾驶舱", "罐区总览", "罐详情", "Agent 对话", "巡检任务", "告警中心"], WHITE, GREEN_M, GREEN_D)
    chips(188, 44, ["KpiCard", "TankGauge 罐体剖面", "TrendChart", "ChatBubble 流式", "InspectCard"], WHITE, GREEN_M, GREY)
    c.rbox(L + 16, 246, 300, 34, GREEN, GREEN, r=8, width=0)
    c.ctext(L + 166, 263, "状态管理：AppStorage / @StorageLink", 10.6, True, WHITE)
    c.text(L + 330, 254, "页面级 @State / @Prop / @Link，跨页共享走 AppStorage，持久化走 PersistentStorage", 10.2, False, GREY)

    # layer 2 domain
    band(322, 196, "② 领域服务层、纯 ArkTS 领域逻辑（无 UI 依赖，可单测）", GOLD_L, GOLD_M, (140, 100, 20))
    services = [("AgentRuntime", "意图理解 / 工具调用\n会话记忆 / 中断恢复"),
                ("ProcessBrain", "工艺求解 / 一罐一策\n阈值寻优 / 方案比选"),
                ("ModelGateway", "端侧小模型 / 云端大模型\n双模路由 / 流式回退"),
                ("InspectService", "巡检计划 / 图像质检\n工单派发 / 闭环验收"),
                ("AlarmEngine", "多级阈值 / 组合规则\n去抖升级 / 通知路由"),
                ("DataSync", "端云同步 / 冲突合并\n离线队列 / 差量补传")]
    gap = 12
    bw = (BW - 32 - gap * (len(services) - 1)) / len(services)
    for i, (name, desc) in enumerate(services):
        x = L + 16 + i * (bw + gap)
        c.rbox(x, 362, bw, 140, WHITE, GOLD_M, r=9, width=1.4)
        c.ctext(x + bw / 2, 386, name, 12.4, True, (128, 90, 16))
        c.ctext(x + bw / 2, 438, desc, 9.8, False, GREY)

    # layer 3 platform
    band(548, 158, "③ 平台能力层、OpenHarmony 原生 Kit 调用（统一封装为 Service 接口）", GREY_L, (208, 214, 211), (70, 80, 76))
    kits = ["@ohos.net.http\nWebSocket 流式", "@ohos.distributedDataObject\n跨设备状态同步", "@ohos.relationalStore\n罐史 / 工单 RDB",
            "@ohos.multimedia.camera\n巡检取像", "@ohos.sensor\n网关遥测解析", "@ohos.notification\n告警与工单推送"]
    gap = 12
    bw = (BW - 32 - gap * (len(kits) - 1)) / len(kits)
    for i, name in enumerate(kits):
        x = L + 16 + i * (bw + gap)
        c.rbox(x, 588, bw, 96, WHITE, (208, 214, 211), r=8, width=1.3)
        c.ctext(x + bw / 2, 636, name, 10.2, False, (60, 70, 66))

    # layer 4 system
    c.rbox(L, 736, BW, 74, GREEN_D, GREEN_D, r=12)
    c.ctext((L + R) / 2, 762, "④ 系统底座、OpenHarmony（API 26）、 Stage 模型、应用沙箱、权限最小化、方舟编译器 AOT、分布式软总线",
            11.4, True, WHITE)
    c.ctext((L + R) / 2, 790, "AbilityStage、UIAbility、ExtensionAbility（数据同步 / 卡片）、 元服务分包", 10, False, (206, 224, 214))

    # side note: trust boundary
    c.text(L, 828, "注：信任边界：领域服务层以上不直接持有密钥；密钥由 HUKS 托管，网络层统一注入 mTLS 证书，日志脱敏后落盘。", 10, False, GREY)
    return c.save(path)


# ---------------------------------------------------------------- diagram 3
def diagram_agent_loop(path):
    W, H = 1480, 436
    c = Canvas(W, H)
    title(c, "图 3  Agent 自主决策闭环（感知 → 理解 → 决策 → 执行 → 复盘）",
          "单次闭环目标 ≤ 90 秒；高风险动作强制人在回路（HITL）")

    L, R = 46, 1434
    BW = R - L
    nodes = [("① 感知", "遥测轮询、事件触发\n图像采集、多源融合", "采集频率 30s，变化率触发"),
             ("② 理解", "意图识别、槽位填充\n罐史检索 RAG", "统一物模型对齐到罐/层/批次"),
             ("③ 决策", "工具选择、参数求解\n方案比选、安全校验", "安全规则库硬约束兜底"),
             ("④ 执行", "指令下发、工单派发\n通知升级、人机确认", "写操作默认二次确认"),
             ("⑤ 复盘", "效果回采、偏差归因\n记忆写入、策略微调", "T+1 生成调参效果报告")]

    n = len(nodes)
    gap = 34
    bw = (BW - gap * (n - 1)) / n
    y = 96
    for i, (name, desc, foot) in enumerate(nodes):
        x = L + i * (bw + gap)
        fill = GREEN if i in (2, 3) else WHITE
        c.rbox(x, y, bw, 172, fill, GREEN_M if i not in (2, 3) else GREEN, r=12, width=1.6)
        name_color = WHITE if i in (2, 3) else GREEN_D
        desc_color = (222, 238, 229) if i in (2, 3) else GREY
        c.ctext(x + bw / 2, y + 30, name, 14, True, name_color)
        c.ctext(x + bw / 2, y + 86, desc, 10.2, False, desc_color)
        c.ctext(x + bw / 2, y + 146, foot, 9.4, False, GOLD if i not in (2, 3) else (255, 236, 200))
        if i < n - 1:
            c.arrow(x + bw + 4, y + 86, x + bw + gap - 4, y + 86, GREY, 2.4)

    # feedback loop
    yb = y + 172
    c.line([(L + bw / 2, yb), (L + bw / 2, yb + 46)], GREY, 2)
    c.line([(L + bw / 2, yb + 46), (R - bw / 2, yb + 46)], GREY, 2)
    c.arrow(R - bw / 2, yb + 46, R - bw / 2, yb + 2, GREY, 2.4)
    c.text((L + R) / 2, yb + 60, "闭环反馈：执行结果回流为新的感知输入，记忆库按罐号 / 批次累积经验", 10, False, GREY, anchor="ma")

    c.text(L, 402, "注：降级链路：云端大模型不可用 → ModelGateway 切端侧小模型（规则 + 轻量模型）→ 仅出建议不下发，人工兜底。", 10, False, GREY)
    return c.save(path)


if __name__ == "__main__":
    out = r"C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore\assets\diagrams"
    os.makedirs(out, exist_ok=True)
    print(diagram_cloud_device(os.path.join(out, "fig1-端云协同架构.png")))
    print(diagram_app_arch(os.path.join(out, "fig2-原生应用架构.png")))
    print(diagram_agent_loop(os.path.join(out, "fig3-Agent闭环.png")))
