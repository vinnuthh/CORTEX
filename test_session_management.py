
from cortex.memory.session import SessionManager


manager = SessionManager()

# Create a temporary conversation without making it active
conversation_id = manager.database.create_conversation(
    "Session Test"
)

print("ORIGINAL:")
print(manager.database.get_conversation(conversation_id))

# Rename
print("\nRENAMING:")
print(manager.rename_session(conversation_id, "Updated Session Test"))

# Delete
print("\nDELETING:")
print(manager.delete_session(conversation_id))

# Verify
print("\nVERIFY DELETION:")
print(manager.database.get_conversation(conversation_id))
