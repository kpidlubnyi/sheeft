import asyncio

from sqlalchemy import text

from database import AsyncSessionLocal


async def main():
    async with AsyncSessionLocal() as session:
        stmt = text("SELECT 'hello world'")
        result = await session.execute(stmt)
        output = result.scalar()
        print(output)


if __name__ == "__main__":
    asyncio.run(main())
