import os
import aiosqlite

async def create_table():
    os.makedirs("data", exist_ok=True)
    async with aiosqlite.connect("data/ads.db") as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS ads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL,
                owner TEXT NOT NULL
            );
            """
        )
        await db.commit()
        print("Таблица 'ads' создана или уже существует.")