
from cortex.memory.conversation import ConversationManager
from cortex.brain.llm import ask_cortex


conversation = ConversationManager(
    "cortex_ai_memory_test"
)

# Save an earlier conversation
conversation.save_user_message(
    "My favourite programming language is Python."
)

conversation.save_assistant_message(
    "That's great! Python is widely used in AI."
)

# Retrieve previous messages
history = conversation.get_history()

# Ask a follow-up question
response = ask_cortex(
    "What is my favourite programming language?",
    history=history
)

print("\nCORTEX:", response)

# Save the new response
conversation.save_user_message(
    "What is my favourite programming language?"
)

conversation.save_assistant_message(response)
