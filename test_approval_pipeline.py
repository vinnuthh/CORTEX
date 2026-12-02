
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.tool_registry import ToolRegistry


execution_log = []


def simulated_write_file(content: str):
    execution_log.append(content)
    return f"SIMULATION ONLY: Would write '{content}'"


registry = ToolRegistry()

registry.register_tool(
    name="write_file",
    description="Simulates writing content to a file. Does not modify files.",
    function=simulated_write_file
)

cortex = CortexPipeline(registry)

result = cortex.run(
    "Write the text Hello CORTEX into a file"
)

print("\n========== FINAL RESULT ==========")
print(result)

print("\n========== EXECUTION CHECK ==========")

if execution_log:
    print("Action executed:", execution_log)
else:
    print("Action was NOT executed.")
