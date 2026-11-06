"""初始化数据：12 个罐、最近 24 小时的读数、几条历史工单。

真实项目里这些数据来自网关和 ERP，这里一次性写进去，
让服务起来就有东西可看。
"""
import math
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Alarm, Reading, Tank, WorkOrder
from .rules import hit_rules

TANKS = [
    ("T-001", "1 号发酵罐", "B-20261102-01", 1200, "啤酒", [12.8, 12.1, 10.4], 13.9, 74.0),
    ("T-002", "2 号发酵罐", "B-20261102-02", 1200, "啤酒", [11.9, 11.6, 10.1], 13.7, 71.0),
    ("T-003", "3 号发酵罐", "B-20261102-03", 1200, "啤酒", [14.2, 12.8, 9.6], 13.9, 78.0),
    ("T-004", "4 号发酵罐", "B-20261102-04", 1200, "啤酒", [13.4, 13.0, 11.2], 14.1, 66.0),
    ("T-005", "5 号发酵罐", "B-20261102-05", 1200, "啤酒", [12.1, 11.9, 10.8], 13.6, 82.0),
    ("T-006", "6 号发酵罐", "B-20261102-06", 1200, "啤酒", [10.8, 10.6, 9.9], 13.5, 58.0),
    ("T-007", "7 号储料罐", "B-20261031-11", 2000, "大豆", [15.6, 14.9, 12.2], 14.8, 88.0),
    ("T-008", "8 号储料罐", "B-20261031-12", 2000, "大豆", [12.3, 12.0, 11.4], 13.4, 63.0),
    ("T-009", "9 号储料罐", "B-20261031-13", 2000, "大豆", [11.7, 11.5, 10.9], 13.2, 55.0),
    ("T-010", "10 号成品罐", "B-20261101-07", 800, "食醋", [13.9, 13.5, 12.8], 13.8, 47.0),
    ("T-011", "11 号成品罐", "B-20261101-08", 800, "食醋", [12.6, 12.4, 12.0], 13.6, 91.0),
    ("T-012", "12 号成品罐", "B-20261101-09", 800, "食醋", [14.8, 14.1, 13.2], 14.3, 69.0),
]


def seed(db: Session) -> None:
    if db.execute(select(func.count(Tank.id))).scalar_one() > 0:
        return

    now = datetime.now()
    for tid, name, batch, cap, mat, temps, hum, level in TANKS:
        db.add(Tank(id=tid, name=name, batch=batch, capacity=cap, material=mat))
        # 每个罐造 24 小时、每 30 分钟一个点，用一个缓慢上升的正弦叠加
        for i in range(48, -1, -1):
            ts = now - timedelta(minutes=30 * i)
            phase = (48 - i) / 48.0
            drift = (temps[0] - 12.5) * phase * 0.6
            wobble = 0.12 * math.sin(i / 3.0)
            top = round(temps[0] - (temps[0] - 12.5) * 0.4 + drift + wobble, 2)
            db.add(
                Reading(
                    tank_id=tid,
                    ts=ts,
                    temp_top=top,
                    temp_mid=round(temps[1] + wobble * 0.5, 2),
                    temp_bot=round(temps[2] + wobble * 0.3, 2),
                    humidity=round(hum + wobble * 0.2, 2),
                    co2=0.4,
                    level=level,
                )
            )

    # 历史工单，用来给 search_history 查
    history = [
        ("T-003", "上层温度偏高，通风 40 分钟", "处理完成", "规则"),
        ("T-007", "水分偏高，检查密封", "处理完成", "规则"),
        ("T-004", "温度连续 3 小时高于 13℃", "处理完成", "规则"),
        ("T-012", "水分 14.3%，加强巡检", "处理完成", "模型"),
    ]
    for i, (tid, title, status, src) in enumerate(history):
        db.add(
            WorkOrder(
                tank_id=tid,
                title=title,
                detail="历史记录，用于相似工况检索",
                status=status,
                source=src,
                created_at=now - timedelta(days=i + 1),
            )
        )

    db.commit()

    # 根据当前读数生成告警
    rows = db.execute(select(Reading).order_by(Reading.ts.desc())).scalars().all()
    seen = set()
    for r in rows:
        if r.tank_id in seen:
            continue
        seen.add(r.tank_id)
        hits = hit_rules([r.temp_top, r.temp_mid, r.temp_bot], r.humidity)
        if not hits:
            continue
        over = r.temp_top - 13.4
        level = "高" if over > 1.5 else "中"
        db.add(Alarm(tank_id=r.tank_id, level=level, title=hits[0], handled=False))
    db.commit()
