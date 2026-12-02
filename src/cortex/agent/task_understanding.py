
from cortex.brain.llm import ask_cortex


def understand_task(
    user_request: str,
    history=None
) -> str:

    prompt = f"""
You are the task understanding engine of CORTEX.

Your job is to understand the user's latest request using
the available conversation history.

CONVERSATION CONTEXT RULES:

1. Read the previous conversation carefully.
2. Resolve references such as:
   - it
   - that
   - this
   - the previous result
   - the same number
   - do that again
3. If the latest request depends on an earlier result,
   identify the correct value from the conversation.
4. Convert follow-up requests into complete, standalone goals.
5. Preserve the user's original intention.
6. Never invent missing numbers, facts, or instructions.
7. If the reference is genuinely ambiguous, clearly state
   what information needs clarification.
8. Do not treat unrelated earlier messages as part of
   the current request.

TASK ANALYSIS:

Identify:

1. What is the user's actual goal?
2. What information from conversation history is relevant?
3. What tasks need to be completed?
4. Which registered tools or capabilities might be required?
5. Does the task require user approval before execution?
6. Is any essential information missing?

IMPORTANT:

- Do not execute anything.
- Do not claim that an action has been completed.
- Only analyze and explain the user's request.
- For calculations, preserve the exact numbers and operations.

LATEST USER REQUEST:
{user_request}
"""

    return ask_cortex(
        prompt,
        history=history
    )
