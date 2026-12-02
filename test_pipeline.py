
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.tool_registry import ToolRegistry


def calculator(a: int, b: int):
    return a + b


registry = ToolRegistry()

registry.register_tool(
    name="calculator",
    description="Adds two numbers",
    function=calculator
)

cortex = CortexPipeline(registry)

result = cortex.run("Add 25 and 35")

print("\n========== FINAL RESULT ==========")
print(result)

print("\n========== TASK HISTORY ==========")
print(cortex.get_task_history())
