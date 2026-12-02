
from cortex.memory.database import DatabaseManager

database = DatabaseManager()

conversation_1 = database.create_conversation(
    "Python Learning"
)

conversation_2 = database.create_conversation(
    "CORTEX Development"
)

database.add_message(
    conversation_1,
    "user",
    "I am learning Python."
)

database.add_message(
    conversation_2,
    "user",
    "I am building CORTEX."
)

print("\nSAVED CONVERSATIONS:\n")

for conversation in database.get_all_conversations():

    print("Title:", conversation["title"])
    print("ID:", conversation["conversation_id"])
    print("Last message:", conversation["last_message"])
    print("-" * 40)
