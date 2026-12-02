
from cortex.agent.plan_executor import PlanExecutor
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)


execution_log = []


def calculator(a: int, b: int):
    execution_log.append("calculator")
    return a + b


def send_message(message: str):
    execution_log.append("send_message")
    return f"Message sent: {message}"


def setup():

    registry = ToolRegistry()
    permissions = PermissionManager()

    registry.register_tool(
        "calculator",
        "Adds two numbers.",
        calculator
    )

    registry.register_tool(
        "send_message",
        "Sends a message.",
        send_message
    )

    permissions.register_permission(
        "calculator",
        PermissionLevel.SAFE
    )

    permissions.register_permission(
        "send_message",
        PermissionLevel.REQUIRES_APPROVAL
    )

    return PlanExecutor(registry, permissions)


def test_approval_and_resume():

    print("\nTEST: Approval and Resume")

    executor = setup()

    plan = {
        "steps": [
            {
                "step_id": 1,
                "description": "Calculate 25 + 35",
                "tool": "calculator",
                "arguments": {
                    "a": 25,
                    "b": 35
                },
                "expected_result": 60
            },
            {
                "step_id": 2,
                "description": "Send a test message",
                "tool": "send_message",
                "arguments": {
                    "message": "Hello from CORTEX"
                }
            }
        ]
    }

    print("\n1. Starting execution...")

    paused_state = executor.execute_plan(plan)

    assert paused_state["execution_status"] == "waiting_approval"

    assert paused_state["steps"][0]["status"] == "completed"

    assert paused_state["steps"][0]["result"] == 60

    assert paused_state["steps"][1]["status"] == "waiting_approval"

    assert execution_log == ["calculator"]

    print("PASSED: Execution paused correctly")

    print("\n2. Approving pending step...")

    resumed_state = executor.resume_plan(
        paused_state,
        step_id=2,
        approved=True
    )

    assert resumed_state["execution_status"] == "completed"

    assert resumed_state["steps"][0]["result"] == 60

    assert resumed_state["steps"][1]["status"] == "completed"

    assert execution_log == [
        "calculator",
        "send_message"
    ]

    print("PASSED: Execution resumed correctly")

    print("\n3. Checking completed steps were not repeated...")

    assert execution_log.count("calculator") == 1

    print("PASSED: Previous step was not repeated")

    print("\n4. Checking final results...")

    print(resumed_state["steps"])

    print("\nALL APPROVAL AND RESUME TESTS PASSED!")


if __name__ == "__main__":
    test_approval_and_resume()
