
from cortex.agent.plan_executor import PlanExecutor
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)
from cortex.agent.execution_store import ExecutionStore


execution_log = []


def calculator(a: int, b: int):
    execution_log.append("calculator")
    return a + b


def send_message(message: str):
    execution_log.append("send_message")
    return f"Message sent: {message}"


def create_executor():

    registry = ToolRegistry()
    permissions = PermissionManager()

    registry.register_tool(
        "calculator",
        "Adds two numbers.",
        calculator
    )

    registry.register_tool(
        "send_message",
        "Sends a test message.",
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

    store = ExecutionStore("data/restart_recovery_tests")

    return PlanExecutor(
        registry,
        permissions,
        execution_store=store
    )


print("\nTEST: Execution Restart Recovery")

execution_id = "restart_recovery_test"

# TEST 1: Start execution
print("\n1. Starting execution...")

executor1 = create_executor()

plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Calculate 25 + 35",
            "tool": "calculator",
            "arguments": {"a": 25, "b": 35},
            "expected_result": 60,
            "requires_approval": False
        },
        {
            "step_id": 2,
            "description": "Send a test message",
            "tool": "send_message",
            "arguments": {"message": "Hello from CORTEX"},
            "expected_result": None,
            "requires_approval": True
        }
    ],
    "missing_information": []
}

paused = executor1.execute_plan(
    plan,
    execution_id=execution_id
)

assert paused["execution_status"] == "waiting_approval"
assert execution_log == ["calculator"]

print("PASSED: Execution paused after first step")


# TEST 2: Simulate application restart
print("\n2. Simulating application restart...")

del executor1

executor2 = create_executor()

restored = executor2.load_execution(execution_id)

assert restored is not None
assert restored["execution_status"] == "waiting_approval"
assert restored["results"][0]["result"] == 60
assert restored["results"][1]["status"] == "waiting_approval"

print("PASSED: Execution restored after restart")


# TEST 3: Approve and resume
print("\n3. Approving pending step...")

completed = executor2.resume_plan(
    restored,
    step_id=2,
    approved=True
)

assert completed["execution_status"] == "completed"
assert execution_log == ["calculator", "send_message"]

print("PASSED: Pending step resumed successfully")


# TEST 4: Ensure completed step was not repeated
print("\n4. Checking execution history...")

assert execution_log.count("calculator") == 1
assert execution_log.count("send_message") == 1

print("PASSED: Previously completed step was not repeated")


# TEST 5: Check final results
print("\n5. Checking final results...")

assert completed["results"][0]["result"] == 60
assert completed["results"][1]["status"] == "completed"

print("PASSED: Final execution results are correct")


# Cleanup
executor2.execution_store.delete(execution_id)

print("\nALL RESTART RECOVERY TESTS PASSED!")
