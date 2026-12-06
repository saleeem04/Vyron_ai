
from app.brain.conversation_history import ConversationHistory
from pathlib import Path
import tempfile


def test_sessions():

    with tempfile.TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_conversations.db"

        # Simulate the first Vyron startup.
        first = ConversationHistory(db_path=str(db_path))

        first_session = first.session_id

        first.save_message("user", "We are building Vyron.")
        first.save_message("assistant", "Yes, we are working on Vyron.")

        # Simulate restarting Vyron.
        second = ConversationHistory(db_path=str(db_path))

        second_session = second.session_id

        # Each startup must have a different session.
        assert first_session != second_session

        # The new session must not contain the old messages.
        current_messages = second.get_recent_messages()
        assert current_messages == []

        # The previous session must still be retrievable.
        previous_messages = second.get_previous_session_messages()

        assert len(previous_messages) == 2
        assert previous_messages[0][1] == "We are building Vyron."
        assert previous_messages[1][1] == "Yes, we are working on Vyron."

        first.close()
        second.close()

        print("PASS: New sessions have unique IDs.")
        print("PASS: Old messages stay out of the new session.")
        print("PASS: Previous session messages remain accessible.")
        print("Mission 8.18.4 session test passed!")


if __name__ == "__main__":
    test_sessions()
