import aiosqlite
from bot.config import DB_PATH

async def init_db():
    """Database jadval va strukturasini boshlang'ich sozlash"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT,
                username TEXT,
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                daily_digest INTEGER DEFAULT 1,
                language TEXT DEFAULT 'uz'
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS price_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                currency_code TEXT,
                target_rate REAL,
                condition TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        """)
        await db.commit()

class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    async def add_user(self, user_id: int, full_name: str, username: str = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT OR IGNORE INTO users (user_id, full_name, username)
                VALUES (?, ?, ?)
                """,
                (user_id, full_name, username)
            )
            await db.execute(
                """
                UPDATE users SET full_name = ?, username = ? WHERE user_id = ?
                """,
                (full_name, username, user_id)
            )
            await db.commit()

    async def get_user(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
                return await cursor.fetchone()

    async def get_all_users(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users") as cursor:
                return await cursor.fetchall()

    async def count_users(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                row = await cursor.fetchone()
                return row[0] if row else 0

    async def toggle_daily_digest(self, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT daily_digest FROM users WHERE user_id = ?", (user_id,)) as cursor:
                user = await cursor.fetchone()
                if not user:
                    return False
                new_val = 0 if user["daily_digest"] else 1

            await db.execute("UPDATE users SET daily_digest = ? WHERE user_id = ?", (new_val, user_id))
            await db.commit()
            return bool(new_val)

    async def get_subscribed_users(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM users WHERE daily_digest = 1") as cursor:
                return await cursor.fetchall()
