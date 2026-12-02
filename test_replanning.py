
import json

from cortex.planner.planner import (
    create_replan,
    validate_replan
)

from cortex.agent.tool_registry import ToolRegistry


def calculator(a: int, b: int):
    return a + b


def multiply(a: int, b: int):
    return a * b


registry = ToolRegistry()

registry.register_tool(
    "calculator",
    "Adds two numbers.",
    calculator
)

registry.register_tool(
    "multiply",
    "Multiplies two numbers.",
    multiply
)

available_tools = registry.get_available_tools()


previous_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Add 25 and 35",
            "tool": "calculator",
            "arguments": {"a": 25, "b": 35},
            "expected_result": "60",
            "requires_approval": False
        },
        {
            "step_id": 2,
            "description": "Multiply the result by 2",
            "tool": "multiply",
            "arguments": {"a": {"$ref": 1}, "b": 2},
            "expected_result": "120",
            "requires_approval": False
        }
    ],
    "missing_information": []
}


execution_result = {
    "status": "incomplete",
    "steps": [
        {
            "step_id": 1,
            "tool": "calculator",
            "status": "completed",
            "result": 60,
            "arguments": {"a": 25, "b": 35}
        },
        {
            "step_id": 2,
            "tool": "multiply",
            "status": "failed",
            "message": "Simulated tool failure."
        }
    ]
}


print("\n========== REPLANNING TEST ==========")

revised_plan = create_replan(
    user_goal="Add 25 and 35, then multiply the result by 2.",
    previous_plan=previous_plan,
    execution_result=execution_result,
    available_tools=available_tools
)

print("\n========== REVISED PLAN ==========")
print(json.dumps(revised_plan, indent=4))


# =====================================================
# VALIDATION TEST 1: VALID REVISED PLAN
# =====================================================

print("\nTEST 1: Valid revised plan")

valid_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Multiply the result by 2",
            "tool": "multiply",
            "arguments": {"a": 60, "b": 2},
            "expected_result": "120",
            "requires_approval": False
        }
    ],
    "missing_information": []
}

validate_replan(
    valid_plan,
    previous_plan,
    execution_result,
    available_tools
)

print("PASSED")


# =====================================================
# VALIDATION TEST 2: REPEATING COMPLETED ACTION
# =====================================================

print("\nTEST 2: Reject repeated completed action")

repeated_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Repeat the completed addition",
            "tool": "calculator",
            "arguments": {"a": 25, "b": 35},
            "expected_result": "60",
            "requires_approval": False
        }
    ],
    "missing_information": []
}

try:

    validate_replan(
        repeated_plan,
        previous_plan,
        execution_result,
        available_tools
    )

    raise AssertionError("Repeated action was not rejected.")

except ValueError as error:

    print("PASSED:", error)


# =====================================================
# VALIDATION TEST 3: UNREGISTERED TOOL
# =====================================================

print("\nTEST 3: Reject unregistered tool")

unknown_tool_plan = {
    "steps": [
        {
            "step_id": 1,
            "description": "Perform an unknown action",
            "tool": "unknown_tool",
            "arguments": {},
            "expected_result": "Unknown",
            "requires_approval": False
        }
    ],
    "missing_information": []
}

try:

    validate_replan(
        unknown_tool_plan,
        previous_plan,
        execution_result,
        available_tools
    )

    raise AssertionError("Unknown tool was not rejected.")

except ValueError as error:

    print("PASSED:", error)


# =====================================================
# VALIDATION TEST 4: EMPTY PLAN WITHOUT EXPLANATION
# =====================================================

print("\nTEST 4: Reject unexplained empty plan")

empty_plan = {
    "steps": [],
    "missing_information": []
}

try:

    validate_replan(
        empty_plan,
        previous_plan,
        execution_result,
        available_tools
    )

    raise AssertionError("Unexplained empty plan was not rejected.")

except ValueError as error:

    print("PASSED:", error)


# =====================================================
# FINAL RESULT
# =====================================================

print("\nALL REPLANNING VALIDATION TESTS COMPLETED!")
