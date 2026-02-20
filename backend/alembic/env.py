"""Alembic 环境：从环境变量读取 DATABASE_URL。"""
import os
from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool

# 同步 URL 用于迁移（Alembic 默认同步）
config = context.config
url = os.environ.get("DATABASE_URL", "").replace("+asyncpg", "")
if url:
    config.set_main_option("sqlalchemy.url", url)

def run_migrations_offline():
    context.configure(url=config.get_main_option("sqlalchemy.url"), literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = create_engine(config.get_main_option("sqlalchemy.url"), poolclass=NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
