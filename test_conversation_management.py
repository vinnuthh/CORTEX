
from cortex.memory.database import DatabaseManager


db = DatabaseManager()

# Create a temporary test conversation
conversation_id = db.create_conversation("Temporary Test")

print("\nORIGINAL CONVERSATION:")
print(db.get_conversation(conversation_id))

# Test rename
renamed = db.rename_conversation(
    conversation_id,
    "Renamed Test"
)

print("\nAFTER RENAMING:")
print(renamed)

# Test delete
deleted = db.delete_conversation(conversation_id)

print("\nDELETE RESULT:")
print(deleted)

# Verify deletion
print("\nAFTER DELETION:")
print(db.get_conversation(conversation_id))
