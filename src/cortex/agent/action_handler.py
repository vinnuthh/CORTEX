
import json
import inspect

from cortex.brain.llm import ask_cortex


def handle_action(user_request, selected_tool, registry):

    tool = registry.get_tool(selected_tool)

    if tool is None:
        return {
            "status": "failed",
            "message": "Selected tool is not registered."
        }

    function = tool["function"]
    signature = inspect.signature(function)

    parameters = {
        name: str(parameter.annotation)
        for name, parameter in signature.parameters.items()
    }

    prompt = f"""
You are CORTEX's argument extraction engine.

The user wants:
{user_request}

The selected tool is:
{selected_tool}

Required parameters:
{json.dumps(parameters)}

Extract the arguments needed by this tool.

Rules:
- Return only valid JSON.
- Use the exact parameter names.
- Do not invent missing information.
- If information is missing, return an empty JSON object.

Example:
{{"a": 25, "b": 35}}
"""

    try:
        response = ask_cortex(prompt)
        arguments = json.loads(response)

        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a JSON object.")

        # Validate parameter names and required arguments
        signature.bind(**arguments)

        # Execute the registered local tool
        result = registry.execute_tool(
            selected_tool,
            **arguments
        )

        return {
            "status": "completed",
            "tool": selected_tool,
            "arguments": arguments,
            "result": result
        }

    except Exception as error:
        return {
            "status": "failed",
            "tool": selected_tool,
            "message": str(error)
        }
