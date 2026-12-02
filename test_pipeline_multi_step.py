
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import PermissionLevel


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

# Allow both tools for this harmless test
pipeline.permission_manager.register_permission(
    "calculator",
    PermissionLevel.SAFE
)

pipeline.permission_manager.register_permission(
    "multiply",
    PermissionLevel.SAFE
)


# User request
user_request = (
    "First add 25 and 35. "
    "Then multiply the result by 2."
)

print("\n========== MULTI-STEP PIPELINE TEST ==========")

result = pipeline.run(user_request)

print("\n========== FINAL RESULT ==========")
print(result)

print("\n========== TEST CHECK ==========")

execution = result.get("execution_result", {})
steps = execution.get("steps", [])

if (
    result.get("status") == "completed"
    and execution.get("status") == "completed"
    and len(steps) == 2
    and steps[0].get("result") == 60
    and steps[1].get("result") == 120
):
    print("MULTI-STEP PIPELINE TEST PASSED!")
else:
    print("MULTI-STEP PIPELINE TEST FAILED!")
    print("Check the generated plan and execution results.")
