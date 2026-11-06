"""Agent 能调用的工具。

每个工具都是普通 Python 函数，直接查库或者算数，不经过模型。
模型只能"决定调哪个"，参数和结果都在这里。
"""
from datetime import datetime, timedelta

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from . import rules
from .models import Reading, Tank, WorkOrder


def _latest(db: Session, tank_id: str):
    row = db.execute(
        select(Reading).where(Reading.tank_id == tank_id).order_by(desc(Reading.ts)).limit(1)
    ).scalar_one_or_none()
    return row


def get_tank_data(db: Session, tank_id: str) -> dict:
    tank = db.get(Tank, tank_id)
    if tank is None:
        return {"error": f"没有 {tank_id} 这个罐"}
    r = _latest(db, tank_id)
    if r is None:
        return {"error": f"{tank_id} 还没有读数"}
    temps = [r.temp_top, r.temp_mid, r.temp_bot]
    return {
        "tankId": tank.id,
        "name": tank.name,
        "batch": tank.batch,
        "temps": temps,
        "humidity": r.humidity,
        "co2": r.co2,
        "level": r.level,
        "time": r.ts.strftime("%m-%d %H:%M"),
        "risk": rules.risk_of(temps, r.humidity),
        "hits": rules.hit_rules(temps, r.humidity),
    }


def get_trend(db: Session, tank_id: str, hours: int = 6) -> dict:
    since = datetime.now() - timedelta(hours=max(1, min(hours, 48)))
    rows = db.execute(
        select(Reading).where(Reading.tank_id == tank_id, Reading.ts >= since).order_by(Reading.ts)
    ).scalars().all()
    if len(rows) < 2:
        return {"error": "数据点太少，算不出趋势", "points": len(rows)}
    first, last = rows[0], rows[-1]
    span_h = max((last.ts - first.ts).total_seconds() / 3600.0, 0.01)
    slope = (last.temp_top - first.temp_top) / span_h
    return {
        "tankId": tank_id,
        "points": len(rows),
        "hours": round(span_h, 1),
        "from": round(first.temp_top, 2),
        "to": round(last.temp_top, 2),
        "slopePerHour": round(slope, 3),
        "rising": slope > 0.1,
    }


def search_history(db: Session, tank_id: str = "", keyword: str = "") -> dict:
    stmt = select(WorkOrder).order_by(desc(WorkOrder.created_at)).limit(20)
    if tank_id:
        stmt = select(WorkOrder).where(WorkOrder.tank_id == tank_id).order_by(
            desc(WorkOrder.created_at)
        ).limit(20)
    rows = db.execute(stmt).scalars().all()
    items = []
    for w in rows:
        if keyword and keyword not in (w.title + w.detail):
            continue
        items.append(
            {
                "id": w.id,
                "tankId": w.tank_id,
                "title": w.title,
                "status": w.status,
                "source": w.source,
                "time": w.created_at.strftime("%m-%d %H:%M"),
            }
        )
    return {"count": len(items), "items": items[:5]}


def calc_risk(db: Session, tank_id: str) -> dict:
    data = get_tank_data(db, tank_id)
    if "error" in data:
        return data
    return {"tankId": tank_id, "risk": data["risk"], "level": rules.level_of(data["risk"]),
            "hits": data["hits"]}


def create_work_order(db: Session, tank_id: str, title: str, detail: str = "", source: str = "模型") -> dict:
    w = WorkOrder(tank_id=tank_id, title=title, detail=detail, source=source)
    db.add(w)
    db.commit()
    db.refresh(w)
    return {"workOrderId": w.id, "tankId": w.tank_id, "title": w.title, "status": w.status}


# 给模型看的工具说明书（OpenAI function calling 格式）
TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "get_tank_data",
            "description": "读取某个罐的当前读数：三层温度、水分、液位、风险分",
            "parameters": {
                "type": "object",
                "properties": {"tank_id": {"type": "string", "description": "罐号，如 T-003"}},
                "required": ["tank_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_trend",
            "description": "计算某个罐最近若干小时上层温度的升温速率",
            "parameters": {
                "type": "object",
                "properties": {
                    "tank_id": {"type": "string"},
                    "hours": {"type": "integer", "description": "回溯小时数，1~48，默认 6"},
                },
                "required": ["tank_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_history",
            "description": "查询历史工单，用于找相似工况的处理办法",
            "parameters": {
                "type": "object",
                "properties": {
                    "tank_id": {"type": "string"},
                    "keyword": {"type": "string"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc_risk",
            "description": "按规则引擎计算风险分与命中的规则",
            "parameters": {
                "type": "object",
                "properties": {"tank_id": {"type": "string"}},
                "required": ["tank_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_work_order",
            "description": "生成处置工单。只有用户明确确认后才允许调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "tank_id": {"type": "string"},
                    "title": {"type": "string"},
                    "detail": {"type": "string"},
                },
                "required": ["tank_id", "title"],
            },
        },
    },
]

REGISTRY = {
    "get_tank_data": get_tank_data,
    "get_trend": get_trend,
    "search_history": search_history,
    "calc_risk": calc_risk,
    "create_work_order": create_work_order,
}
