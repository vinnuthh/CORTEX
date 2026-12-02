
from cortex.agent.tool_registry import ToolRegistry
from cortex.agent.plan_executor import PlanExecutor
from cortex.security.permission_manager import PermissionManager


execution_log = []


def send_message(message: str):
    execution_log.append("send_message executed")
    return f"Message sent: {message}"


registry = ToolRegistry()

registry.register_tool(
    "send_message",
    "Sends a message.",
    send_message
)

permission_manager = PermissionManager()

executor = PlanExecutor(
    registry,
    permission_manager
)


plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Send a test message",
            "tool": "send_message",
            "arguments": {
                "message": "Hello!"
            }
        }
    ]
}


print("\nCORTEX: Testing approval protection...")

result = executor.execute_plan(plan)

print("\n========== EXECUTION RESULT ==========")
print(result)

print("\n========== EXECUTION LOG ==========")
print(execution_log)

print("\n========== TEST CHECK ==========")

if (
    result["status"] == "incomplete"
    and result["steps"][0]["status"] == "waiting_approval"
    and execution_log == []
):
    print("APPROVAL PROTECTION TEST PASSED!")
    print("Message tool was NOT executed.")
else:
    print("APPROVAL PROTECTION TEST FAILED!")
