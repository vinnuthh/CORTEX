
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import (
    PermissionLevel
)


def calculator(a: int, b: int):
    return a + b


def multiply(a: int, b: int):
    return a * b


# Register tools
registry = ToolRegistry()

registry.register_tool(
    "calculator",
    "Adds two numbers. Parameters: a and b.",
    calculator
)

registry.register_tool(
    "multiply",
    "Multiplies two numbers. Parameters: a and b.",
    multiply
)


# Create pipeline
pipeline = CortexPipeline(registry)

# Allow multiply automatically for this harmless test
pipeline.permission_manager.register_permission(
    "multiply",
    PermissionLevel.SAFE
)


# Run request
user_request = "Add 25 and 35."

print("\n========== CORTEX INTEGRATION TEST ==========")

result = pipeline.run(user_request)

print("\n========== FINAL RESULT ==========")
print(result)

print("\n========== TEST CHECK ==========")

if (
    result.get("status") == "completed"
    and result.get("execution_result", {}).get("status") == "completed"
):
    print("PIPELINE INTEGRATION TEST PASSED!")
else:
    print("PIPELINE INTEGRATION TEST FAILED!")
