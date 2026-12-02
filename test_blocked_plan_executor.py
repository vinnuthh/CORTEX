
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)


execution_log = []


def delete_file(filename: str):
    execution_log.append("delete_file executed")
    return f"{filename} deleted"


registry = ToolRegistry()

registry.register_tool(
    "delete_file",
    "Deletes a file.",
    delete_file
)


permission_manager = PermissionManager()

permission_manager.register_permission(
    "delete_file",
    PermissionLevel.BLOCKED
)


executor = PlanExecutor(
    registry,
    permission_manager
)


plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Delete a file",
            "tool": "delete_file",
            "arguments": {
                "filename": "sample.txt"
            }
        }
    ]
}


print("\nCORTEX: Testing blocked tool protection...")

result = executor.execute_plan(plan)

print("\n========== EXECUTION RESULT ==========")
print(result)

print("\n========== EXECUTION LOG ==========")
print(execution_log)

print("\n========== TEST CHECK ==========")

if (
    result["status"] == "incomplete"
    and result["steps"][0]["status"] == "blocked"
    and execution_log == []
):
    print("BLOCKED TOOL TEST PASSED!")
    print("Blocked tool was NOT executed.")
else:
    print("BLOCKED TOOL TEST FAILED!")
