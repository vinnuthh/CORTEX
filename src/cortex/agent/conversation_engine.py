
from cortex.memory.conversation import ConversationManager
from cortex.brain.llm import ask_cortex


class ConversationEngine:

    def __init__(self, conversation_id):
        self.memory = ConversationManager(conversation_id)

    def chat(self, user_message):

        history = self.memory.get_history(limit=10)

        response = ask_cortex(
            user_message,
            history=history
        )

        self.memory.save_user_message(user_message)
        self.memory.save_assistant_message(response)

        return response
