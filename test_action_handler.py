
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.tool_selector import select_tool
from cortex.agent.action_handler import handle_action


registry = ToolRegistry()


def calculator(a: int, b: int):
    return a + b


def greeting(name: str):
    return f"Hello, {name}! Welcome to CORTEX."


registry.register_tool(
    "calculator",
    "Adds two numbers",
    calculator
)

registry.register_tool(
    "greeting",
    "Greets a person by name",
    greeting
)


request = "Add 25 and 35"

print("\nUSER REQUEST:", request)

selected_tool = select_tool(
    request,
    registry.list_tools()
)

print("SELECTED TOOL:", selected_tool)

if selected_tool:
    result = handle_action(
        request,
        selected_tool,
        registry
    )

    print("\nACTION RESULT:\n")
    print(result)
else:
    print("No suitable tool found.")
