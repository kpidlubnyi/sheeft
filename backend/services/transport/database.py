from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from config import settings

async_engine = create_async_engine(settings.DATABASE_URL, echo=True)

AsyncSessionLocal = async_sessionmaker(bind=async_engine, expire_on_commit=False)
