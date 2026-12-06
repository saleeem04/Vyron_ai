import sqlite3
from pathlib import Path


class Memory:

    def __init__(self):

        self.db_path = Path(
            "data/vyron_memory.db"
        )

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.connection = sqlite3.connect(
            self.db_path
        )

        self.create_table()

    def create_table(self):

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL
            )
        """)

        self.connection.commit()

    def remember(
        self,
        category: str,
        key: str,
        value: str
    ):

        self.connection.execute(
            """
            DELETE FROM memories
            WHERE category = ?
            AND key = ?
            """,
            (category, key)
        )

        self.connection.execute(
            """
            INSERT INTO memories
            (category, key, value)
            VALUES (?, ?, ?)
            """,
            (category, key, value)
        )

        self.connection.commit()

    def recall(self, key: str):

        cursor = self.connection.execute(
            """
            SELECT value
            FROM memories
            WHERE key = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (key,)
        )

        result = cursor.fetchone()

        if result:
            return result[0]

        return None

    def recall_category(
        self,
        category: str
    ):

        cursor = self.connection.execute(
            """
            SELECT key, value
            FROM memories
            WHERE category = ?
            ORDER BY id
            """,
            (category,)
        )

        return cursor.fetchall()

    def get_all(self):

        cursor = self.connection.execute(
            """
            SELECT category, key, value
            FROM memories
            ORDER BY id
            """
        )

        return cursor.fetchall()

    def forget(self, key: str):

        self.connection.execute(
            """
            DELETE FROM memories
            WHERE key = ?
            """,
            (key,)
        )

        self.connection.commit()

    def clear_all(self):

        self.connection.execute(
            "DELETE FROM memories"
        )

        self.connection.commit()