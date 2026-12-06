import sqlite3
import uuid
from datetime import datetime
from pathlib import Path


class ConversationHistory:
    """Store messages grouped by a Vyron process session."""

    def __init__(self, db_path="data/vyron_conversations.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.db_path)
        self.create_table()
        self.session_id = self.start_session()

    def create_table(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

        columns = {
            row[1] for row in self.connection.execute(
                "PRAGMA table_info(conversations)"
            )
        }
        if "session_id" not in columns:
            # Keep pre-session records archived under a legacy ID. They remain
            # available through get_all_messages(), but never enter a new chat.
            self.connection.execute(
                "ALTER TABLE conversations ADD COLUMN session_id TEXT NOT NULL DEFAULT 'legacy'"
            )

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS conversation_sessions (
                session_id TEXT PRIMARY KEY,
                started_at TEXT NOT NULL
            )
        """)
        self.connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversations_session_id_id
            ON conversations(session_id, id)
        """)
        self.connection.commit()

    def start_session(self):
        """Create and return a fresh ID for this Vyron startup."""
        session_id = str(uuid.uuid4())
        started_at = datetime.now().isoformat(timespec="seconds")
        self.connection.execute(
            "INSERT INTO conversation_sessions (session_id, started_at) VALUES (?, ?)",
            (session_id, started_at),
        )
        self.connection.commit()
        return session_id

    def save_message(self, role: str, content: str, session_id=None):
        timestamp = datetime.now().isoformat(timespec="seconds")
        self.connection.execute(
            """
            INSERT INTO conversations (role, content, timestamp, session_id)
            VALUES (?, ?, ?, ?)
            """,
            (role, content, timestamp, session_id or self.session_id),
        )
        self.connection.commit()

    def get_recent_messages(self, limit: int = 20, session_id=None):
        session_id = session_id or self.session_id
        cursor = self.connection.execute(
            """
            SELECT role, content, timestamp
            FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (session_id, limit),
        )
        return list(reversed(cursor.fetchall()))

    def get_previous_session_messages(self, limit: int = 20):
        # Find the most recent older session that contains messages.
        previous_session = self.connection.execute(
            """
            SELECT c.session_id
            FROM conversations AS c
            JOIN conversation_sessions AS s
              ON s.session_id = c.session_id
            WHERE c.session_id != ?
            GROUP BY c.session_id
            ORDER BY MAX(c.id) DESC
            LIMIT 1
            """,
            (self.session_id,),
        ).fetchone()

        # Older messages saved before sessions were added all have this ID.
        session_id = (
            previous_session[0] if previous_session else "legacy"
        )

        cursor = self.connection.execute(
            """
            SELECT role, content, timestamp
            FROM conversations
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (session_id, limit),
        )

        # The database fetches newest-first; return messages in chat order.
        return list(reversed(cursor.fetchall()))

    
    def get_recent_previous_sessions(self, limit: int = 100):
        """Retrieve recent messages from all sessions before this one."""

        cursor = self.connection.execute(
            """
            SELECT c.role, c.content, c.timestamp
            FROM conversations AS c
            JOIN conversation_sessions AS s
            ON s.session_id = c.session_id
            WHERE c.session_id != ?
            ORDER BY c.id DESC
            LIMIT ?
            """,
            (self.session_id, limit),
        )

        # Return messages in chronological order.
        return list(reversed(cursor.fetchall()))

    
    
    
    def search_previous_messages(self, keywords: list, limit: int = 20):
        """Find relevant user messages and retrieve their assistant replies."""

        if not keywords:
            return []

        # Remove empty and duplicate keywords.
        keywords = list(dict.fromkeys(
            word.strip().lower()
            for word in keywords
            if word and word.strip()
        ))

        if not keywords:
            return []

        # Build keyword matching conditions.
        conditions = " OR ".join(
            ["LOWER(c.content) LIKE ?" for _ in keywords]
        )

        # Calculate relevance based on matching keywords.
        relevance_score = " + ".join(
            [
                "CASE WHEN LOWER(c.content) LIKE ? "
                "THEN 1 ELSE 0 END"
                for _ in keywords
            ]
        )

        parameters = [f"%{word}%" for word in keywords]

        query = f"""
            SELECT
                c.id,
                c.session_id,
                c.role,
                c.content,
                c.timestamp
            FROM conversations AS c
            WHERE c.session_id != ?
            AND c.role = 'user'
            AND LOWER(c.content) NOT LIKE '%previous conversation%'
            AND LOWER(c.content) NOT LIKE '%previously%'
            AND LOWER(c.content) NOT LIKE '%last time%'
            AND LOWER(c.content) NOT LIKE '%last session%'
            AND LOWER(c.content) NOT LIKE '%what did we discuss%'
            AND LOWER(c.content) NOT LIKE '%what did I ask%'
            AND ({conditions})
            ORDER BY ({relevance_score}) DESC, c.id DESC
            LIMIT ?
        """

        cursor = self.connection.execute(
            query,
            [
                self.session_id,
                *parameters,
                *parameters,
                limit,
            ],
        )

        matched_messages = cursor.fetchall()

        conversation_pairs = []

        # Retrieve the assistant's immediate response.
        for message_id, session_id, role, content, timestamp in matched_messages:

            pair = [
                (role, content, timestamp)
            ]

            reply = self.connection.execute(
                """
                SELECT role, content, timestamp
                FROM conversations
                WHERE session_id = ?
                AND id > ?
                ORDER BY id ASC
                LIMIT 1
                """,
                (session_id, message_id),
            ).fetchone()

            if reply and reply[0] == "assistant":
                pair.append(reply)

            conversation_pairs.append((message_id, pair))

        # Restore chronological order.
        conversation_pairs.sort(key=lambda item: item[0])

        # Return the original three-value tuple format.
        return [
            message
            for _, pair in conversation_pairs
            for message in pair
        ]



    
    def get_latest_historical_discussion(self):
        """Retrieve the latest original user discussion of either figure."""

        cursor = self.connection.execute(
            """
            SELECT id, role, content, timestamp
            FROM conversations
            WHERE session_id != ?
            AND role = 'user'
            AND (
                LOWER(content) LIKE '%alexander the great%'
                OR LOWER(content) LIKE '%marcus aurelius%'
            )
            ORDER BY id DESC
            LIMIT 1
            """,
            (self.session_id,),
        )

        user_message = cursor.fetchone()

        if not user_message:
            return []

        message_id = user_message[0]

        cursor = self.connection.execute(
            """
            SELECT role, content, timestamp
            FROM conversations
            WHERE session_id != ?
            AND id >= ?
            ORDER BY id ASC
            LIMIT 2
            """,
            (self.session_id, message_id),
        )

        return cursor.fetchall()


    
    def get_all_messages(self):
        cursor = self.connection.execute(
            """
            SELECT role, content, timestamp
            FROM conversations
            ORDER BY id
            """
        )
        return cursor.fetchall()

    def clear_all(self):
        self.connection.execute("DELETE FROM conversations")
        self.connection.commit()

    def close(self):
        self.connection.close()
