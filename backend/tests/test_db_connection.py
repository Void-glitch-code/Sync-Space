import asyncio

from sqlalchemy import text
from app.database.session import engine


async def test_connection():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT version()"))
            print("PostgreSQL connection successful!")
            print(result.scalar())
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_connection())