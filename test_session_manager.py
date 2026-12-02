
from cortex.memory.session import SessionManager

session_manager = SessionManager()

# Create a new conversation
new_session = session_manager.create_session(
    "Session Manager Test"
)

print("\nNEW CONVERSATION:")
print(new_session)

# List all conversations
print("\nALL SAVED CONVERSATIONS:")

for session in session_manager.get_all_sessions():
    print(
        session["title"],
        "|",
        session["conversation_id"]
    )

# Resume the latest active conversation
print("\nRESUMED CONVERSATION:")

resumed = session_manager.resume_last_session()

print(resumed)
