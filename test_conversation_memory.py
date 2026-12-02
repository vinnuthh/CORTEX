
from cortex.memory.database import DatabaseManager

database = DatabaseManager()

conversation_id = "cortex_test_conversation"

database.add_message(
    conversation_id,
    "user",
    "My project is called CORTEX."
)

database.add_message(
    conversation_id,
    "assistant",
    "Your project is called CORTEX. I understand."
)

database.add_message(
    conversation_id,
    "user",
    "What is my project called?"
)

print("CONVERSATION HISTORY:")

messages = database.get_all_messages(conversation_id)

for message in messages:
    print(f"{message['role']}: {message['content']}")

print("\nRECENT CONVERSATION:")

recent = database.get_recent_messages(
    conversation_id,
    limit=2
)

for message in recent:
    print(f"{message['role']}: {message['content']}")
