
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.security.permission_manager import PermissionManager


execution_log = []


def calculator(a: int, b: int):
    execution_log.append("calculator executed")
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


# Invalid arguments: required parameter b is missing
invalid_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Add two numbers",
            "tool": "calculator",
            "arguments": {
                "a": 25
            }
        }
    ]
}


print("\nCORTEX: Testing invalid argument handling...")

result = executor.execute_plan(invalid_plan)

print("\n========== EXECUTION RESULT ==========")
print(result)

print("\n========== EXECUTION LOG ==========")
print(execution_log)

print("\n========== TEST CHECK ==========")

if (
    result["status"] == "incomplete"
    and result["steps"][0]["status"] == "failed"
    and "Invalid tool arguments" in result["steps"][0]["message"]
    and len(execution_log) == 0
):
    print("INVALID ARGUMENT TEST PASSED!")
    print("Tool was NOT executed.")
else:
    print("INVALID ARGUMENT TEST FAILED!")
