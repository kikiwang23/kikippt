"""同步 DB 会话（模板上传等使用）。"""
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.config import get_settings
from src.db.models import Base


def get_engine():
    url = get_settings().database_url
    if "+asyncpg" in url:
        url = url.replace("+asyncpg", "")
    return create_engine(url, pool_pre_ping=True)


_engine = None
_SessionLocal = None


def get_session() -> Session:
    global _engine, _SessionLocal
    if _engine is None:
        _engine = get_engine()
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _SessionLocal()
