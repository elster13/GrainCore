"""数据库连接。

默认用 SQLite（零配置，一个文件）；如果要换 MySQL，只改 .env 里的 DATABASE_URL：
    DATABASE_URL=mysql+pymysql://user:pass@127.0.0.1:3306/graincore?charset=utf8mb4
需要额外装 pymysql。
"""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# 必须在这里加载，否则模块级读环境变量时 .env 还没生效
load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "graincore.db")

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
