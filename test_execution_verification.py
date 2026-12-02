
from cortex.agent.plan_executor import PlanExecutor
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import PermissionManager


execution_log = []


def calculator(a: int, b: int):
    execution_log.append("calculator")
    return a + b


def wrong_calculator(a: int, b: int):
    execution_log.append("wrong_calculator")
    return a - b


def setup_executor(use_wrong_calculator=False):

    registry = ToolRegistry()
    permissions = PermissionManager()

    function = wrong_calculator if use_wrong_calculator else calculator

    registry.register_tool(
        "calculator",
        "Adds two numbers.",
        function
    )

    return PlanExecutor(registry, permissions)


def test_correct_expected_result():

    print("\nTEST 1: Correct expected result")

    executor = setup_executor()

    plan = {
        "steps": [
            {
                "step_id": 1,
                "description": "Add 10 and 20",
                "tool": "calculator",
                "arguments": {"a": 10, "b": 20},
                "expected_result": 30
            }
        ]
    }

    result = executor.execute_plan(plan)

    assert result["status"] == "completed"
    assert result["steps"][0]["verification"] == "passed"

    print("PASSED")


def test_incorrect_expected_result():

    print("\nTEST 2: Incorrect expected result")

    executor = setup_executor(use_wrong_calculator=True)

    plan = {
        "steps": [
            {
                "step_id": 1,
                "description": "Add 10 and 20",
                "tool": "calculator",
                "arguments": {"a": 10, "b": 20},
                "expected_result": 30
            }
        ]
    }

    result = executor.execute_plan(plan)

    assert result["status"] == "incomplete"
    assert result["steps"][0]["status"] == "failed"
    assert result["steps"][0]["actual_result"] == -10

    print("PASSED: Incorrect result was detected")


def test_invalid_argument_type():

    print("\nTEST 3: Invalid argument type")

    executor = setup_executor()

    plan = {
        "steps": [
            {
                "step_id": 1,
                "description": "Invalid calculation",
                "tool": "calculator",
                "arguments": {"a": "ten", "b": 20}
            }
        ]
    }

    result = executor.execute_plan(plan)

    assert result["status"] == "incomplete"
    assert result["steps"][0]["status"] == "failed"

    print("PASSED: Invalid type rejected")


def test_no_false_success():

    print("\nTEST 4: No false success")

    executor = setup_executor(use_wrong_calculator=True)

    plan = {
        "steps": [
            {
                "step_id": 1,
                "description": "Check calculation",
                "tool": "calculator",
                "arguments": {"a": 8, "b": 3},
                "expected_result": 11
            }
        ]
    }

    result = executor.execute_plan(plan)

    assert result["status"] != "completed"
    assert result["steps"][0]["status"] == "failed"

    print("PASSED: CORTEX did not report false success")


if __name__ == "__main__":

    print("\n========== CORTEX EXECUTION VERIFICATION TESTS ==========")

    test_correct_expected_result()
    test_incorrect_expected_result()
    test_invalid_argument_type()
    test_no_false_success()

    print("\nALL EXECUTION VERIFICATION TESTS PASSED!")
