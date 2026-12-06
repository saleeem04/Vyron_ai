import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.brain.conversation_history import ConversationHistory


class ConversationHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "history.db"
        self.histories = []

    def make_history(self):
        history = ConversationHistory(self.db_path)
        self.histories.append(history)
        return history

    def tearDown(self):
        for history in self.histories:
            history.close()
        self.temp_dir.cleanup()

    def test_messages_are_saved_and_loaded_in_current_session(self):
        history = self.make_history()
        history.save_message("user", "Hello")
        history.save_message("assistant", "Hi!")

        messages = history.get_recent_messages()
        self.assertEqual(
            [(role, content) for role, content, _ in messages],
            [("user", "Hello"), ("assistant", "Hi!")],
        )

    def test_new_startup_session_does_not_load_old_session(self):
        first_run = self.make_history()
        first_session_id = first_run.session_id
        first_run.save_message("user", "Old conversation")
        first_run.close()
        second_run = self.make_history()

        self.assertNotEqual(second_run.session_id, first_session_id)
        self.assertEqual(second_run.get_recent_messages(), [])
        self.assertEqual(
            [content for _, content, _ in second_run.get_all_messages()],
            ["Old conversation"],
        )

    def test_existing_database_is_migrated_without_losing_messages(self):
        connection = sqlite3.connect(self.db_path)
        connection.execute("""
            CREATE TABLE conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        connection.execute(
            "INSERT INTO conversations (role, content, timestamp) VALUES (?, ?, ?)",
            ("user", "Saved before the update", "2026-01-01T12:00:00"),
        )
        connection.commit()
        connection.close()

        history = self.make_history()

        self.assertEqual(history.get_recent_messages(), [])
        self.assertEqual(
            history.get_all_messages(),
            [("user", "Saved before the update", "2026-01-01T12:00:00")],
        )


if __name__ == "__main__":
    unittest.main()
