
from cortex.agent.tool_registry import ToolRegistry


registry = ToolRegistry()


def calculator(a, b):
    return a + b


def greeting(name):
    return f"Hello, {name}! Welcome to CORTEX."


# Register tools
registry.register_tool(
    "calculator",
    "Adds two numbers",
    calculator
)

registry.register_tool(
    "greeting",
    "Greets a person",
    greeting
)


print("\nAVAILABLE TOOLS:\n")

for name, details in registry.list_tools().items():
    print(name, ":", details["description"])


print("\nTOOL EXECUTION:\n")

print("Calculator:", registry.execute_tool("calculator", 10, 20))

print("Greeting:", registry.execute_tool("greeting", "Vinuth"))
