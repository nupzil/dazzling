from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker


def create_session_factory(url: str):
    engine = create_async_engine(
        url,
        echo=False,
        future=True,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
    )
    return engine, async_sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
