import json
from cortex.agent.task_understanding import understand_task
from cortex.agent.tool_registry import ToolRegistry
from cortex.planner.planner import create_plan


def calculator(a: int, b: int):
    return a + b


registry = ToolRegistry()

registry.register_tool(
    name="calculator",
    description="Adds two numbers. Parameters: a and b.",
    function=calculator
)

request = "Add 25 and 35, then explain the result."

print("\nCORTEX: Understanding task...")

analysis = understand_task(request)

print("\nCORTEX: Creating structured plan...")

plan = create_plan(
    analysis,
    registry.get_available_tools()
)

print("\n========== STRUCTURED PLAN ==========")

print(json.dumps(plan, indent=4))

print("\n========== PLAN VALIDATION ==========")

print("Steps:", len(plan["steps"]))
print("Missing information:", plan["missing_information"])

for step in plan["steps"]:
    print("Selected tool:", step["tool"])
    print("Arguments:", step["arguments"])

print("\nStructured planner test completed!")
