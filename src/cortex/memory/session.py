
import json
from pathlib import Path

from cortex.memory.database import DatabaseManager


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SESSION_FILE = PROJECT_ROOT / "data" / "session.json"


class SessionManager:

    def __init__(self):
        SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.database = DatabaseManager()

    def create_session(self, title="New conversation"):
        conversation_id = self.database.create_conversation(title)
        self.save_session_id(conversation_id)
        return conversation_id

    def save_session_id(self, conversation_id):
        if self.database.get_conversation(conversation_id) is None:
            raise ValueError("Conversation does not exist.")

        with open(SESSION_FILE, "w", encoding="utf-8") as file:
            json.dump(
                {"conversation_id": conversation_id},
                file,
                indent=4
            )

    def get_session_id(self):
        if SESSION_FILE.exists():
            try:
                with open(SESSION_FILE, "r", encoding="utf-8") as file:
                    data = json.load(file)

                session_id = data.get("conversation_id")

                if (
                    isinstance(session_id, str)
                    and self.database.get_conversation(session_id)
                ):
                    return session_id

            except (json.JSONDecodeError, OSError):
                pass

        return self.create_session()

    def get_active_session_id(self):
        if not SESSION_FILE.exists():
            return None

        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            session_id = data.get("conversation_id")

            if (
                isinstance(session_id, str)
                and self.database.get_conversation(session_id)
            ):
                return session_id

        except (json.JSONDecodeError, OSError):
            pass

        return None

    def get_all_sessions(self):
        return self.database.get_all_conversations()

    def select_session(self, conversation_id):
        conversation = self.database.get_conversation(conversation_id)

        if conversation is None:
            raise ValueError("Conversation not found.")

        self.save_session_id(conversation_id)
        return conversation

    def rename_session(self, conversation_id, new_title):
        return self.database.rename_conversation(
            conversation_id,
            new_title
        )

    def delete_session(self, conversation_id):
        active_session_id = self.get_active_session_id()

        if conversation_id == active_session_id:
            raise ValueError(
                "Cannot delete the active conversation. "
                "Switch to another conversation first."
            )

        return self.database.delete_conversation(conversation_id)

    def resume_last_session(self):
        conversation_id = self.get_session_id()
        return self.database.get_conversation(conversation_id)
