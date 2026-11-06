"""数据表定义。

设计上尽量贴近真实工况：读数按条存、工单和处置结果分开存，
这样"处置有没有效"可以事后回查，而不是只留一句结论。
"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class Tank(Base):
    __tablename__ = "tanks"

    id: Mapped[str] = mapped_column(String(16), primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    batch: Mapped[str] = mapped_column(String(32), default="")
    capacity: Mapped[int] = mapped_column(Integer, default=0)
    material: Mapped[str] = mapped_column(String(32), default="")
    temp_top_limit: Mapped[float] = mapped_column(Float, default=13.4)
    humidity_limit: Mapped[float] = mapped_column(Float, default=14.5)


class Reading(Base):
    __tablename__ = "readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tank_id: Mapped[str] = mapped_column(String(16), ForeignKey("tanks.id"), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
    temp_top: Mapped[float] = mapped_column(Float)
    temp_mid: Mapped[float] = mapped_column(Float)
    temp_bot: Mapped[float] = mapped_column(Float)
    humidity: Mapped[float] = mapped_column(Float)
    co2: Mapped[float] = mapped_column(Float, default=0.4)
    level: Mapped[float] = mapped_column(Float, default=60.0)


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tank_id: Mapped[str] = mapped_column(String(16), index=True)
    title: Mapped[str] = mapped_column(String(128))
    detail: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(16), default="待处理")  # 待处理 / 处理中 / 已完成
    source: Mapped[str] = mapped_column(String(16), default="规则")  # 规则 / 模型
    created_by: Mapped[str] = mapped_column(String(32), default="值班员")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Outcome(Base):
    __tablename__ = "outcomes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    work_order_id: Mapped[int] = mapped_column(Integer, ForeignKey("work_orders.id"), index=True)
    temp_after: Mapped[float] = mapped_column(Float, default=0.0)
    effective: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[str] = mapped_column(Text, default="")
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Alarm(Base):
    __tablename__ = "alarms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tank_id: Mapped[str] = mapped_column(String(16), index=True)
    level: Mapped[str] = mapped_column(String(8), default="中")  # 高 / 中 / 低
    title: Mapped[str] = mapped_column(String(128))
    handled: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
