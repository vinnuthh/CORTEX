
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


# This tool is NOT registered
unknown_tool_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Send a message",
            "tool": "send_message",
            "arguments": {
                "message": "Hello!"
            }
        }
    ]
}


print("\nCORTEX: Testing unknown tool handling...")

result = executor.execute_plan(unknown_tool_plan)

print("\n========== EXECUTION RESULT ==========")
print(result)

print("\n========== EXECUTION LOG ==========")
print(execution_log)

print("\n========== TEST CHECK ==========")

if (
    result["status"] == "incomplete"
    and result["steps"][0]["status"] == "failed"
    and result["steps"][0]["message"] == "Tool is not registered."
    and len(execution_log) == 0
):
    print("UNKNOWN TOOL TEST PASSED!")
    print("Unknown tool was NOT executed.")
else:
    print("UNKNOWN TOOL TEST FAILED!")
