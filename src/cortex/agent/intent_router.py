
import json

from cortex.brain.llm import ask_cortex


def classify_request(
    user_message: str,
    available_tools: dict,
    history=None
) -> dict:

    if not isinstance(user_message, str) or not user_message.strip():
        return {
            "intent": "chat",
            "analysis": None
        }

    recent_history = []

    if isinstance(history, list):

        for message in history[-10:]:

            if not isinstance(message, dict):
                continue

            role = message.get("role")
            content = message.get("content")

            if role in ("user", "assistant") and isinstance(content, str):
                recent_history.append({
                    "role": role,
                    "content": content
                })

    prompt = f"""
You are CORTEX's intent detection and task understanding engine.

AVAILABLE TOOLS:
{json.dumps(available_tools, indent=2)}

CURRENT USER MESSAGE:
{user_message}

YOUR JOB:

Understand the current message using the conversation history
provided to you.

IMPORTANT CONTEXT RULES:

1. Resolve references such as:
   - "that result"
   - "the previous answer"
   - "multiply it by 3"
   - "do the same again"

2. Use previous conversation results only when they are
   explicitly available in the history.

3. Never invent previous results or missing numbers.

4. If the current request depends on information that is
   unavailable, classify it as chat and ask for clarification.

5. Do not treat an old task as a new task unless the current
   message requests another operation.

6. When resolving a follow-up, include the complete resolved
   goal in your analysis.

CLASSIFICATION:

Use "chat" for:
- Greetings and ordinary conversation.
- General knowledge questions.
- Explanations and discussions.
- Requests that do not require registered tools.
- Requests requiring clarification.

Use "agent" for:
- Tasks that can be completed using registered tools.
- Calculations supported by registered tools.
- Follow-up calculations using available conversation results.

FOR AGENT REQUESTS:

Analyze:
1. The user's actual goal, including resolved references.
2. The steps that need to be completed.
3. Which registered tools are required.
4. The exact arguments that can be determined.
5. Whether approval may be required.

Do not execute tools.
Do not invent tools or arguments.

RETURN ONLY VALID JSON.

For normal conversation:
{{
    "intent": "chat",
    "analysis": null
}}

For agent tasks:
{{
    "intent": "agent",
    "analysis": "Structured task analysis here"
}}
"""

    try:

        response = ask_cortex(
            prompt,
            history=recent_history
        ).strip()

        if response.startswith("```"):

            response = response.replace("```json", "", 1)
            response = response.replace("```", "").strip()

        result = json.loads(response)

        if not isinstance(result, dict):
            raise ValueError("Invalid classification response.")

        intent = result.get("intent")

        if intent == "chat":

            return {
                "intent": "chat",
                "analysis": None
            }

        if intent == "agent":

            analysis = result.get("analysis")

            if not isinstance(analysis, str) or not analysis.strip():
                raise ValueError("Agent analysis is missing.")

            return {
                "intent": "agent",
                "analysis": analysis
            }

        raise ValueError("Unknown intent.")

    except Exception as error:

        print(f"CORTEX intent detection error: {error}")

        return {
            "intent": "chat",
            "analysis": None
        }


def classify_intent(user_message: str, available_tools: dict) -> str:

    result = classify_request(
        user_message,
        available_tools
    )

    return result["intent"]
