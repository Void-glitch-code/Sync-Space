
import asyncio

from sqlalchemy import text

from app.database.session import engine


async def main():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                    ORDER BY table_name;
                """)
            )

            print("Database tables:")
            for row in result:
                print(f"- {row[0]}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
