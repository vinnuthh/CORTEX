
from cortex.agent.intent_router import classify_intent
from cortex.agent.default_tools import create_default_tools


registry, permission_manager = create_default_tools()

available_tools = registry.get_available_tools()

test_messages = [
    "Hello CORTEX, how are you?",
    "Add 25 and 35.",
    "Explain how machine learning works.",
    "Multiply 12 by 5.",
    "What is artificial intelligence?"
]

print("\n========== CORTEX INTENT ROUTER TEST ==========")

for message in test_messages:

    intent = classify_intent(
        message,
        available_tools
    )

    print(f"\nMessage: {message}")
    print(f"Detected intent: {intent}")

print("\n========== INTENT ROUTER TEST COMPLETED ==========")
