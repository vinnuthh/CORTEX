
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.tool_selector import select_tool


registry = ToolRegistry()


def calculator(a, b):
    return a + b


def greeting(name):
    return f"Hello, {name}!"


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

selected_tool = select_tool(
    request,
    registry.list_tools()
)

print("\nUSER REQUEST:", request)
print("CORTEX SELECTED:", selected_tool)

if selected_tool:
    print("TOOL FOUND:", registry.get_tool(selected_tool)["description"])
else:
    print("No suitable tool found.")
