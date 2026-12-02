
import json

from cortex.brain.llm import ask_cortex


# =====================================================
# JSON RESPONSE PARSER
# =====================================================

def parse_json_response(response):

    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI returned an empty response.")

    response = response.strip()

    if response.startswith("```"):
        lines = response.splitlines()

        if lines and lines[-1].strip() == "```":
            lines = lines[1:-1]

        response = "\n".join(lines).strip()

        if response.lower().startswith("json"):
            response = response[4:].strip()

    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1 or end < start:
        raise ValueError(
            f"No JSON object found. Response: {response[:500]!r}"
        )

    return json.loads(response[start:end + 1])


# =====================================================
# AI JSON REQUEST WITH ONE RETRY
# =====================================================

def request_json(prompt):

    response = ask_cortex(prompt)

    try:
        return parse_json_response(response)

    except (ValueError, json.JSONDecodeError) as first_error:

        print("\nCORTEX: Invalid JSON response.")
        print("CORTEX: Requesting corrected JSON...")

        correction_prompt = f"""
Your previous response was invalid.

ERROR:
{str(first_error)}

ORIGINAL TASK:
{prompt}

Return ONLY one valid JSON object.
Do not include explanations.
Do not use Markdown code fences.
Do not invent information.
"""

        corrected_response = ask_cortex(correction_prompt)

        return parse_json_response(corrected_response)


# =====================================================
# GENERAL PLAN VALIDATION
# =====================================================

def validate_plan(plan, available_tools):

    if not isinstance(plan, dict):
        raise ValueError("Plan must be a JSON object.")

    if not isinstance(plan.get("steps"), list):
        raise ValueError("Plan must contain a steps list.")

    if not isinstance(plan.get("missing_information"), list):
        raise ValueError(
            "Plan must contain a missing_information list."
        )

    step_ids = []

    for index, step in enumerate(plan["steps"], start=1):

        if not isinstance(step, dict):
            raise ValueError("Every plan step must be an object.")

        required_fields = {
            "step_id",
            "description",
            "tool",
            "arguments",
            "expected_result",
            "requires_approval"
        }

        if not required_fields.issubset(step):
            raise ValueError(
                f"Step {index} is missing required fields."
            )

        step_id = step["step_id"]

        if (
            not isinstance(step_id, int)
            or isinstance(step_id, bool)
            or step_id <= 0
        ):
            raise ValueError(
                f"Step {index} must have a positive integer ID."
            )

        if step_id in step_ids:
            raise ValueError(f"Duplicate step ID: {step_id}")

        step_ids.append(step_id)

        if not isinstance(step["arguments"], dict):
            raise ValueError(
                f"Step {index} arguments must be an object."
            )

        if not isinstance(step["requires_approval"], bool):
            raise ValueError(
                f"Step {index} requires_approval must be boolean."
            )

        tool_name = step["tool"]

        if tool_name is not None and tool_name not in available_tools:
            raise ValueError(
                f"Step {index} selected an unregistered tool: "
                f"{tool_name}"
            )

        for value in step["arguments"].values():

            if isinstance(value, dict) and "$ref" in value:

                if set(value.keys()) != {"$ref"}:
                    raise ValueError("Invalid reference format.")

                reference_id = value["$ref"]

                if (
                    not isinstance(reference_id, int)
                    or isinstance(reference_id, bool)
                ):
                    raise ValueError("Invalid reference ID.")

                if reference_id not in step_ids[:-1]:
                    raise ValueError(
                        "Reference must point to an earlier step."
                    )

    return plan


# =====================================================
# REPLANNING VALIDATION
# =====================================================

def validate_replan(
    revised_plan,
    previous_plan,
    execution_result,
    available_tools
):

    revised_plan = validate_plan(
        revised_plan,
        available_tools
    )

    previous_steps = previous_plan.get("steps", [])
    execution_steps = execution_result.get("steps", [])

    if not isinstance(previous_steps, list):
        raise ValueError("Previous plan steps must be a list.")

    if not isinstance(execution_steps, list):
        raise ValueError("Execution steps must be a list.")

    # Collect the original plan steps that actually completed.
    completed_actions = []

    for execution_step in execution_steps:

        if not isinstance(execution_step, dict):
            continue

        if execution_step.get("status") != "completed":
            continue

        completed_id = execution_step.get("step_id")

        original_step = next(
            (
                step for step in previous_steps
                if isinstance(step, dict)
                and step.get("step_id") == completed_id
            ),
            None
        )

        if original_step is None:
            raise ValueError(
                f"Completed step {completed_id} was not found "
                "in the previous plan."
            )

        completed_tool = execution_step.get(
            "tool",
            original_step.get("tool")
        )

        completed_arguments = execution_step.get(
            "arguments",
            original_step.get("arguments")
        )

        completed_actions.append({
            "tool": completed_tool,
            "arguments": completed_arguments
        })

    # An empty revised plan is allowed only when the AI
    # explains what information or capability is missing.
    if not revised_plan["steps"]:

        if not revised_plan["missing_information"]:
            raise ValueError(
                "An empty revised plan must explain why "
                "no further action is possible."
            )

        return revised_plan

    for index, step in enumerate(revised_plan["steps"], start=1):

        tool_name = step["tool"]
        arguments = step["arguments"]

        # Replanning must select an actual registered tool.
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError(
                f"Revised step {index} has no valid tool."
            )

        if tool_name not in available_tools:
            raise ValueError(
                f"Revised step {index} uses an unregistered tool."
            )

        # Do not repeat an identical completed action.
        for completed in completed_actions:

            if (
                tool_name == completed["tool"]
                and arguments == completed["arguments"]
            ):
                raise ValueError(
                    f"Revised step {index} repeats an "
                    "already completed action."
                )

    return revised_plan


# =====================================================
# ORIGINAL PLANNING ENGINE
# =====================================================

def create_plan(task_analysis: str, available_tools: dict) -> dict:

    prompt = f"""
You are the planning engine of CORTEX.

Create a structured execution plan using ONLY
the registered tools below.

AVAILABLE TOOLS:
{json.dumps(available_tools, indent=2)}

TASK ANALYSIS:
{task_analysis}

Return ONLY valid JSON:

{{
    "steps": [
        {{
            "step_id": 1,
            "description": "Action description",
            "tool": "registered_tool_name",
            "arguments": {{}},
            "expected_result": "Expected outcome",
            "requires_approval": false
        }}
    ],
    "missing_information": []
}}

DYNAMIC RESULT PASSING:

When a step depends on an earlier step,
use this exact reference format:

{{"$ref": 1}}

RULES:

1. Use only registered tools.
2. Never invent tool names.
3. Use actual parameter names.
4. Never invent missing information.
5. If no suitable tool exists, use null for the tool.
6. Identify missing required information.
7. Break complex tasks into ordered steps.
8. Never claim actions have been executed.
9. Give every step a unique positive integer ID.
10. Use $ref for actual previous step results.
11. References must point only to earlier steps.
12. Never guess intermediate results.
13. Do not create steps merely to explain results.
14. Return valid JSON only.
"""

    try:

        plan = request_json(prompt)

        return validate_plan(
            plan,
            available_tools
        )

    except (TypeError, ValueError) as error:

        raise ValueError(
            f"CORTEX received an invalid execution plan: {error}"
        ) from error


# =====================================================
# REPLANNING ENGINE
# =====================================================

def create_replan(
    user_goal: str,
    previous_plan: dict,
    execution_result: dict,
    available_tools: dict
) -> dict:

    if not isinstance(previous_plan, dict):
        raise ValueError("Previous plan must be a dictionary.")

    if not isinstance(execution_result, dict):
        raise ValueError("Execution result must be a dictionary.")

    execution_steps = execution_result.get("steps")

    if not isinstance(execution_steps, list):
        raise ValueError(
            "Execution result must contain a steps list."
        )

    completed_results = {}

    for step in execution_steps:

        if not isinstance(step, dict):
            continue

        if step.get("status") == "completed":

            step_id = step.get("step_id")

            if step_id is not None and "result" in step:
                completed_results[step_id] = step["result"]

    prompt = f"""
You are CORTEX's replanning engine.

The previous execution plan did not finish successfully.

ORIGINAL USER GOAL:
{user_goal}

PREVIOUS PLAN:
{json.dumps(previous_plan, indent=2)}

ACTUAL EXECUTION RESULTS:
{json.dumps(execution_result, indent=2)}

COMPLETED STEP RESULTS:
{json.dumps(completed_results, indent=2)}

AVAILABLE TOOLS:
{json.dumps(available_tools, indent=2)}

Create a revised plan for unfinished work.

IMPORTANT RULES:

1. Preserve the original user goal.
2. Never repeat successfully completed steps.
3. Preserve the original operation and intent.
4. Prefer the original registered tool when available.
5. Do not replace multiplication with repeated addition
   when a multiply tool is available.
6. Use alternatives only when necessary.
7. Never invent tools or arguments.
8. Never pretend a failed action succeeded.
9. Never blindly repeat a failed action.
10. Treat uncertain external actions as potentially
    already performed.
11. Use actual completed results as direct argument values.
12. Use $ref only for dependencies inside the revised plan.
13. Do not reference old step IDs using $ref.
14. Give revised steps unique positive integer IDs,
    starting from 1.
15. If no safe plan is possible, return empty steps and
    explain why in missing_information.
16. Do not create steps merely to explain results.
17. Return valid JSON only.

EXAMPLE:

Completed calculator result: 60.

Remaining operation: multiply by 2.

Correct revised step:

{{
    "step_id": 1,
    "description": "Multiply the completed result by 2",
    "tool": "multiply",
    "arguments": {{
        "a": 60,
        "b": 2
    }},
    "expected_result": "120",
    "requires_approval": false
}}

REQUIRED FORMAT:

{{
    "steps": [],
    "missing_information": []
}}
"""

    try:

        revised_plan = request_json(prompt)

        return validate_replan(
            revised_plan,
            previous_plan,
            execution_result,
            available_tools
        )

    except (TypeError, ValueError) as error:

        raise ValueError(
            f"CORTEX received an invalid revised plan: {error}"
        ) from error
