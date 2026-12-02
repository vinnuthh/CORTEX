
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.security.permission_manager import PermissionManager


def calculator(a: int, b: int):
    return a + b


registry = ToolRegistry()

registry.register_tool(
    "calculator",
    "Adds two numbers.",
    calculator
)

permission_manager = PermissionManager()

executor = PlanExecutor(
    registry,
    permission_manager
)


# Invalid plan: a step is a string instead of a dictionary
invalid_plan = {
    "steps": [
        "This is an invalid step"
    ]
}

print("\nCORTEX: Testing invalid plan handling...")

result = executor.execute_plan(invalid_plan)

print("\n========== EXECUTION RESULT ==========")
print(result)

print("\n========== TEST CHECK ==========")

if (
    result["status"] == "incomplete"
    and result["steps"][0]["status"] == "failed"
    and result["steps"][0]["message"] == "Invalid plan step."
):
    print("INVALID PLAN TEST PASSED!")
else:
    print("INVALID PLAN TEST FAILED!")
