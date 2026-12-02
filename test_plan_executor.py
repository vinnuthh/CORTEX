
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)


# Tool 1: Addition
def calculator(a: int, b: int):
    return a + b


# Tool 2: Multiplication
def multiply(a: int, b: int):
    return a * b


# Create tool registry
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


# Create permission manager
permission_manager = PermissionManager()

# Allow multiplication without approval for this test
permission_manager.register_permission(
    "multiply",
    PermissionLevel.SAFE
)


# Create plan executor
executor = PlanExecutor(
    registry,
    permission_manager
)


# Define a two-step plan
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
            "description": "Multiply 6 by 10",
            "tool": "multiply",
            "arguments": {
                "a": 6,
                "b": 10
            }
        }
    ]
}


# Execute plan
print("\nCORTEX: Executing multiple steps...")

result = executor.execute_plan(plan)


# Display results
print("\n========== EXECUTION RESULT ==========")
print(result)


# Verify test
print("\n========== TEST CHECK ==========")

if (
    result["status"] == "completed"
    and len(result["steps"]) == 2
    and result["steps"][0]["result"] == 60
    and result["steps"][1]["result"] == 60
):
    print("MULTI-STEP EXECUTION TEST PASSED!")
else:
    print("MULTI-STEP EXECUTION TEST FAILED!")
