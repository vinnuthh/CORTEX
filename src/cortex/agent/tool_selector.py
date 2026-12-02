
import json

from cortex.brain.llm import ask_cortex


def select_tool(user_request, available_tools):

    tool_descriptions = {
        name: details["description"]
        for name, details in available_tools.items()
    }

    prompt = f"""
You are CORTEX's tool selection engine.

Choose the most suitable tool for the user's request.

Available tools:
{json.dumps(tool_descriptions, indent=2)}

User request:
{user_request}

Rules:
- Select only from the available tools.
- Never invent a tool.
- If no tool is suitable, return null.
- Return only valid JSON.

Required format:
{{"tool": "tool_name"}}
"""

    response = ask_cortex(prompt)

    try:
        result = json.loads(response)
        selected_tool = result.get("tool")

        if selected_tool not in available_tools:
            return None

        return selected_tool

    except (json.JSONDecodeError, AttributeError):
        return None
