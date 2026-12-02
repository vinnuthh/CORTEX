
from cortex.agent.tool_registry import ToolRegistry


def calculator(a, b):
    return a + b


registry = ToolRegistry()

registry.register_tool(
    name="calculator",
    description="Adds two numbers.",
    function=calculator
)

print("TOOL EXISTS:", registry.tool_exists("calculator"))

print("TOOL DESCRIPTION:",
      registry.get_tool_description("calculator"))

print("AVAILABLE TOOLS:",
      registry.get_available_tools())

print("CALCULATION:",
      registry.execute_tool("calculator", 25, 35))

print("UNKNOWN TOOL:",
      registry.tool_exists("unknown_tool"))

print("\nToolRegistry upgrade test completed!")
