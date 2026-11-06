"""规则引擎。

风险分是三条规则的加权，跟 App 端的算法保持一致。
之所以后端再算一遍，是因为网关写进来的数据要有个统一口径，
不能只靠手机算——手机没开的时候，告警也得有人生成。
"""

TEMP_TOP = 13.4
HUM_TOP = 14.5
STRAT_LIMIT = 3.5
HUM_BASE = 13.5


def risk_of(temps, humidity):
    over = max(0.0, temps[0] - TEMP_TOP)
    wet = max(0.0, humidity - HUM_BASE)
    strat = max(0.0, temps[0] - temps[2] - STRAT_LIMIT)
    return round(min(1.0, over * 0.35 + wet * 0.2 + strat * 0.1), 2)


def level_of(risk):
    if risk >= 0.6:
        return "高"
    if risk >= 0.25:
        return "中"
    return "低"


def hit_rules(temps, humidity):
    hits = []
    if temps[0] > TEMP_TOP:
        hits.append(f"上层 {temps[0]:.1f}℃ 高于上限 {TEMP_TOP}℃")
    if humidity > HUM_TOP:
        hits.append(f"水分 {humidity:.1f}% 高于安全线")
    if temps[0] - temps[2] > STRAT_LIMIT:
        hits.append(f"上下温差 {temps[0] - temps[2]:.1f}℃，对流不足")
    return hits


def suggest(tank_id, temps, humidity):
    risk = risk_of(temps, humidity)
    hits = hit_rules(temps, humidity)
    if not hits:
        return {
            "tankId": tank_id,
            "riskLevel": "低",
            "conclusion": "各项指标正常",
            "actions": "保持当前通风节奏，按原计划 2 小时后再看一次",
            "expected": "温度继续维持在工艺窗口内",
            "evidence": ["温度未越界", "水分低于安全线"],
            "source": "规则",
        }
    over = temps[0] - TEMP_TOP
    minutes = 0 if over <= 0 else min(60, max(30, round((30 + over * 50) / 5) * 5))
    actions = (
        f"启动 2 号风机通风 {minutes} 分钟，同时把冷机设定值下调 1℃"
        if minutes
        else "先检查罐体密封与通风口，24 小时内复测水分"
    )
    return {
        "tankId": tank_id,
        "riskLevel": level_of(risk),
        "conclusion": "温度偏高，建议尽快处理" if level_of(risk) == "高" else "指标轻微异常，需要关注",
        "actions": actions,
        "expected": f"预计 2 小时内上层降到 13℃ 以下，风险降到 {risk * 0.3:.2f}" if minutes else "预计复测后确认是否继续升高",
        "evidence": hits,
        "source": "规则",
    }
