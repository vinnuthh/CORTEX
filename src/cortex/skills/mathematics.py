
from cortex.skills.skill import Skill


def create_mathematics_skill():

    return Skill(
        name="mathematics",
        description=(
            "Handles mathematical calculations including "
            "addition and multiplication."
        ),
        tools=[
            "calculator",
            "multiply"
        ],
        instructions="""
MATHEMATICS SKILL

Use this skill for numerical calculations.

Available capabilities:

1. calculator:
   Adds two numbers.
   Parameters: a, b.

2. multiply:
   Multiplies two numbers.
   Parameters: a, b.

Rules:

- Select the appropriate registered tool.
- Preserve the exact numbers provided by the user.
- Use previous execution results when the task depends on them.
- Never invent missing operands.
- Do not claim a calculation was completed before execution.
"""
    )
