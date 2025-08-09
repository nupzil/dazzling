from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def create_sync_session_factory(url: str):
    engine = create_engine(url, echo=False, pool_size=5, future=True, max_overflow=10, pool_pre_ping=True)
    return engine, sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
