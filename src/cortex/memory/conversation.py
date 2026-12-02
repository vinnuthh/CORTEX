
from cortex.memory.database import DatabaseManager


class ConversationManager:

    def __init__(self, conversation_id):
        self.database = DatabaseManager()
        self.conversation_id = conversation_id

    def save_user_message(self, message):
        self.database.add_message(
            self.conversation_id,
            "user",
            message
        )

    def save_assistant_message(self, message):
        self.database.add_message(
            self.conversation_id,
            "assistant",
            message
        )

    def get_history(self, limit=10):
        return self.database.get_recent_messages(
            self.conversation_id,
            limit
        )

    def clear_context(self):
        return []
