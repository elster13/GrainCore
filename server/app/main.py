"""FastAPI 入口。

三件事：给 App 提供数据接口、接收网关写入、代理大模型的调用。
Key 只存在于服务器环境变量里，App 永远拿不到。
"""
import os
from datetime import datetime, timedelta
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from . import config, rules
from .agent import run_agent
from .db import Base, engine, get_db
from .models import Alarm, Outcome, Reading, Tank, WorkOrder
from .seed import seed

load_dotenv()

app = FastAPI(title="GrainCore API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        seed(db)


# ---------------------------------------------------------------- 数据
def _latest(db: Session, tank_id: str):
    return db.execute(
        select(Reading).where(Reading.tank_id == tank_id).order_by(desc(Reading.ts)).limit(1)
    ).scalar_one_or_none()


@app.get("/api/health")
def health():
    return {"ok": True, "time": datetime.now().isoformat(timespec="seconds"),
            "model": "已配置" if config.has_api_key() else "未配置"}


@app.get("/api/tanks")
def list_tanks(db: Session = Depends(get_db)):
    out = []
    for tank in db.execute(select(Tank).order_by(Tank.id)).scalars().all():
        r = _latest(db, tank.id)
        if r is None:
            continue
        temps = [r.temp_top, r.temp_mid, r.temp_bot]
        risk = rules.risk_of(temps, r.humidity)
        out.append({
            "id": tank.id, "name": tank.name, "batch": tank.batch,
            "capacity": tank.capacity, "material": tank.material,
            "temps": [round(t, 1) for t in temps],
            "humidity": round(r.humidity, 1), "co2": r.co2, "levelPct": round(r.level, 0),
            "risk": risk, "riskLevel": rules.level_of(risk),
            "updatedAt": r.ts.strftime("%H:%M"),
        })
    return {"count": len(out), "items": out}


@app.get("/api/tanks/{tank_id}")
def tank_detail(tank_id: str, db: Session = Depends(get_db)):
    tank = db.get(Tank, tank_id)
    if tank is None:
        return {"error": "not found"}
    r = _latest(db, tank_id)
    since = datetime.now() - timedelta(hours=24)
    rows = db.execute(
        select(Reading).where(Reading.tank_id == tank_id, Reading.ts >= since).order_by(Reading.ts)
    ).scalars().all()
    temps = [r.temp_top, r.temp_mid, r.temp_bot] if r else [0, 0, 0]
    risk = rules.risk_of(temps, r.humidity) if r else 0
    step = max(1, len(rows) // 24)
    points = [
        {"t": x.ts.strftime("%H:%M"), "v": round(x.temp_top, 2)}
        for x in rows[::step]
    ]
    return {
        "id": tank.id, "name": tank.name, "batch": tank.batch,
        "capacity": tank.capacity, "material": tank.material,
        "temps": [round(t, 1) for t in temps],
        "humidity": round(r.humidity, 1) if r else 0,
        "co2": r.co2 if r else 0, "levelPct": round(r.level, 0) if r else 0,
        "risk": risk, "riskLevel": rules.level_of(risk),
        "hits": rules.hit_rules(temps, r.humidity) if r else [],
        "trend": points,
        "suggestion": rules.suggest(tank.id, temps, r.humidity) if r else None,
    }


class ReadingIn(BaseModel):
    tank_id: str
    temp_top: float
    temp_mid: float
    temp_bot: float
    humidity: float
    co2: float = 0.4
    level: float = 60.0


@app.post("/api/readings")
def push_reading(body: ReadingIn, db: Session = Depends(get_db)):
    db.add(Reading(**body.model_dump()))
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- 告警 / 工单
@app.get("/api/alarms")
def list_alarms(db: Session = Depends(get_db)):
    rows = db.execute(select(Alarm).order_by(Alarm.created_at.desc()).limit(30)).scalars().all()
    return {"items": [
        {"id": a.id, "tankId": a.tank_id, "level": a.level, "title": a.title,
         "handled": a.handled, "time": a.created_at.strftime("%m-%d %H:%M")}
        for a in rows
    ]}


@app.post("/api/alarms/{alarm_id}/handle")
def handle_alarm(alarm_id: int, db: Session = Depends(get_db)):
    """确认告警，并把该罐上尚未完成的工单一并置为处理完成。

    告警与工单在数据上分开存，但在业务上是同一件事的两面：
    告警表示"发现问题"，工单表示"去处理"。确认告警即意味着处置结束，
    因此这里同步关闭对应工单，避免两处状态互相矛盾。
    """
    a = db.get(Alarm, alarm_id)
    if a is None:
        return {"error": "not found"}
    a.handled = True

    orders = db.execute(
        select(WorkOrder).where(
            WorkOrder.tank_id == a.tank_id,
            WorkOrder.status != "处理完成",
        )
    ).scalars().all()
    for w in orders:
        w.status = "处理完成"
    db.commit()
    return {"ok": True, "closed_orders": len(orders)}


class WorkOrderIn(BaseModel):
    tank_id: str
    title: str
    detail: str = ""
    source: str = "App"


@app.get("/api/work_orders")
def list_work_orders(db: Session = Depends(get_db)):
    rows = db.execute(select(WorkOrder).order_by(WorkOrder.created_at.desc()).limit(50)).scalars().all()
    return {"items": [
        {"id": w.id, "tankId": w.tank_id, "title": w.title, "detail": w.detail,
         "status": w.status, "source": w.source, "time": w.created_at.strftime("%m-%d %H:%M")}
        for w in rows
    ]}


@app.post("/api/work_orders")
def create_work_order(body: WorkOrderIn, db: Session = Depends(get_db)):
    w = WorkOrder(tank_id=body.tank_id, title=body.title, detail=body.detail, source=body.source)
    db.add(w)
    db.commit()
    db.refresh(w)
    return {"ok": True, "id": w.id}


class StatusIn(BaseModel):
    status: str


@app.post("/api/work_orders/{order_id}/status")
def update_work_order(order_id: int, body: StatusIn, db: Session = Depends(get_db)):
    """单独修改工单状态，供工单页的"标记完成"使用。"""
    w = db.get(WorkOrder, order_id)
    if w is None:
        return {"error": "not found"}
    w.status = body.status
    db.commit()
    return {"ok": True, "id": w.id, "status": w.status}


class OutcomeIn(BaseModel):
    work_order_id: int
    temp_after: float
    effective: bool
    note: str = ""


@app.post("/api/outcomes")
def record_outcome(body: OutcomeIn, db: Session = Depends(get_db)):
    db.add(Outcome(**body.model_dump()))
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- Agent
class ChatIn(BaseModel):
    text: str
    tankId: str = ""


@app.post("/agent/chat")
def agent_chat(body: ChatIn, db: Session = Depends(get_db)):
    result = run_agent(db, body.text, body.tankId)
    return result
