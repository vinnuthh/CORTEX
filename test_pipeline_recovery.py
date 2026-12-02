
from unittest.mock import patch

from cortex.agent import pipeline as pipeline_module
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import PermissionLevel


# =====================================================
# TEST TOOLS
# =====================================================

def failing_multiply(a: int, b: int):
    raise RuntimeError("Simulated multiplication failure.")


def multiply(a: int, b: int):
    return a * b


# =====================================================
# REGISTER TOOLS
# =====================================================

registry = ToolRegistry()

registry.register_tool(
    "failing_multiply",
    "Simulates a multiplication tool failure.",
    failing_multiply
)

registry.register_tool(
    "multiply",
    "Multiplies two numbers. Parameters: a and b.",
    multiply
)


# =====================================================
# PERMISSIONS
# =====================================================

registry_permissions = PermissionLevel.SAFE

# =====================================================
# PIPELINE
# =====================================================

pipeline = CortexPipeline(
    registry,
    recovery_safe_tools={
        "failing_multiply",
        "multiply"
    },
    max_replans=1
)

pipeline.permission_manager.register_permission(
    "failing_multiply",
    registry_permissions
)

pipeline.permission_manager.register_permission(
    "multiply",
    PermissionLevel.SAFE
)


# =====================================================
# CONTROLLED INITIAL PLAN
# =====================================================

initial_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Multiply 30 by 2",
            "tool": "failing_multiply",
            "arguments": {
                "a": 30,
                "b": 2
            },
            "expected_result": "60",
            "requires_approval": False
        }
    ],
    "missing_information": []
}


# =====================================================
# CONTROLLED REVISED PLAN
# =====================================================

revised_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Retry multiplication using the alternative tool",
            "tool": "multiply",
            "arguments": {
                "a": 30,
                "b": 2
            },
            "expected_result": "60",
            "requires_approval": False
        }
    ],
    "missing_information": []
}


# =====================================================
# RUN RECOVERY TEST
# =====================================================

print("\n========== AUTOMATIC RECOVERY TEST ==========")

with patch.object(
    pipeline_module,
    "understand_task",
    return_value="Multiply 30 by 2."
), patch.object(
    pipeline_module,
    "create_plan",
    return_value=initial_plan
), patch.object(
    pipeline_module,
    "create_replan",
    return_value=revised_plan
):

    result = pipeline.run("Multiply 30 by 2.")


# =====================================================
# DISPLAY RESULTS
# =====================================================

print("\n========== FINAL RESULT ==========")
print(result)

print("\n========== EXECUTION HISTORY ==========")

for attempt in result.get("execution_history", []):

    print(f"\nAttempt: {attempt['attempt']}")
    print("Plan:", attempt["plan"])
    print("Execution:", attempt["execution_result"])


# =====================================================
# VALIDATE RECOVERY
# =====================================================

print("\n========== TEST CHECK ==========")

history = result.get("execution_history", [])

assert result.get("status") == "completed", (
    "Pipeline did not complete the task."
)

assert len(history) == 2, (
    "Expected exactly two execution attempts."
)

assert history[0]["execution_result"]["status"] == "incomplete", (
    "First execution should have failed."
)

assert history[1]["execution_result"]["status"] == "completed", (
    "Second execution should have succeeded."
)

assert result.get("recovery_attempts") == 1, (
    "Expected exactly one recovery attempt."
)

final_steps = result["execution_result"]["steps"]

assert final_steps[0]["result"] == 60, (
    "Final calculation result should be 60."
)

print("Initial execution failure detected: PASSED")
print("Replanning triggered: PASSED")
print("Revised plan executed: PASSED")
print("Final result verified by test: PASSED")
print("Recovery attempt limit respected: PASSED")

print("\nAUTOMATIC RECOVERY TEST PASSED!")
