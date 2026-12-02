
from cortex.agent.plan_executor import PlanExecutor
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)


message_log = []


def send_message(message: str):
    message_log.append(message)
    return f"Message sent: {message}"


def create_executor():
    registry = ToolRegistry()
    permissions = PermissionManager()

    registry.register_tool(
        "send_message",
        "Sends a test message.",
        send_message
    )

    permissions.register_permission(
        "send_message",
        PermissionLevel.REQUIRES_APPROVAL
    )

    return PlanExecutor(registry, permissions)


def create_plan():
    return {
        "steps": [
            {
                "step_id": 1,
                "description": "Send a test message",
                "tool": "send_message",
                "arguments": {
                    "message": "Hello from CORTEX"
                },
                "expected_result": None,
                "requires_approval": True
            }
        ],
        "missing_information": []
    }


print("\nTEST: Approval Rejection Protection")

executor = create_executor()

# TEST 1: Start execution and reach approval
print("\n1. Starting execution...")

paused = executor.execute_plan(create_plan())

assert paused["execution_status"] == "waiting_approval"
assert paused["steps"][0]["status"] == "waiting_approval"
assert len(message_log) == 0

print("PASSED: Execution paused for approval")


# TEST 2: Reject approval
print("\n2. Rejecting approval...")

rejected = executor.resume_plan(
    paused,
    step_id=1,
    approved=False
)

assert rejected["steps"][0]["status"] == "rejected"
assert len(message_log) == 0

print("PASSED: Rejected action was not executed")


# TEST 3: Try approving an invalid step
print("\n3. Testing invalid step approval...")

executor2 = create_executor()
paused2 = executor2.execute_plan(create_plan())

try:
    executor2.resume_plan(
        paused2,
        step_id=999,
        approved=True
    )
    raise AssertionError("Invalid step approval was accepted")

except ValueError:
    print("PASSED: Invalid step approval rejected")


# TEST 4: Try resuming an already completed task
print("\n4. Testing completed task protection...")

executor3 = create_executor()

completed_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Send a test message",
            "tool": "send_message",
            "arguments": {
                "message": "Approved message"
            },
            "expected_result": None,
            "requires_approval": True
        }
    ],
    "missing_information": []
}

paused3 = executor3.execute_plan(completed_plan)

completed = executor3.resume_plan(
    paused3,
    step_id=1,
    approved=True
)

assert completed["execution_status"] == "completed"

try:
    executor3.resume_plan(
        completed,
        step_id=1,
        approved=True
    )
    raise AssertionError("Completed task was resumed again")

except ValueError:
    print("PASSED: Completed task cannot be resumed again")


print("\nALL APPROVAL REJECTION TESTS PASSED!")
