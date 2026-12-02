
from cortex.memory.conversation import ConversationManager

conversation = ConversationManager(
    "cortex_manager_test"
)

# Save messages
conversation.save_user_message(
    "My name is Alex."
)

conversation.save_assistant_message(
    "Hello Alex! Nice to meet you."
)

conversation.save_user_message(
    "What is my name?"
)

# Retrieve conversation history
print("\nCORTEX CONVERSATION MEMORY:\n")

history = conversation.get_history()

for message in history:
    print(
        f"{message['role']}: {message['content']}"
    )
