"""ORM 模型：与 Alembic 表结构一致。"""
from sqlalchemy import Column, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(String(64), primary_key=True)
    name = Column(String(256), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class BrandTemplate(Base):
    __tablename__ = "brand_templates"
    id = Column(String(64), primary_key=True)
    tenant_id = Column(String(64), ForeignKey("tenants.id"), nullable=False)
    name = Column(String(256), nullable=True)
    file_path = Column(String(1024), nullable=True)
    layouts_json = Column(Text, nullable=True)  # JSON: [{"name": str, "placeholders": [{"name": str, "type": str}]}]
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tenant = relationship("Tenant", backref="templates")
