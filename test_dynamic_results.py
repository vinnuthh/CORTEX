
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)


def calculator(a: int, b: int):
    return a + b


def multiply(a: int, b: int):
    return a * b


registry = ToolRegistry()

registry.register_tool(
    "calculator",
    "Adds two numbers.",
    calculator
)

registry.register_tool(
    "multiply",
    "Multiplies two numbers.",
    multiply
)

permissions = PermissionManager()

permissions.register_permission(
    "calculator",
    PermissionLevel.SAFE
)

permissions.register_permission(
    "multiply",
    PermissionLevel.SAFE
)

executor = PlanExecutor(registry, permissions)


plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Add 25 and 35",
            "tool": "calculator",
            "arguments": {
                "a": 25,
                "b": 35
            }
        },
        {
            "step_id": 2,
            "description": "Multiply the previous result by 2",
            "tool": "multiply",
            "arguments": {
                "a": {"$ref": 1},
                "b": 2
            }
        }
    ]
}


result = executor.execute_plan(plan)

print("\n========== DYNAMIC RESULT TEST ==========")
print(result)

assert result["status"] == "completed"

assert result["steps"][0]["result"] == 60
assert result["steps"][1]["arguments"]["a"] == 60
assert result["steps"][1]["result"] == 120

print("\nDYNAMIC RESULT PASSING TEST PASSED!")
