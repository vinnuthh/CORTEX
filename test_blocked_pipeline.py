
from cortex.agent.pipeline import CortexPipeline
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import PermissionLevel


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

# Block the write_file tool
cortex.permission_manager.register_permission(
    "write_file",
    PermissionLevel.BLOCKED
)

result = cortex.run(
    "Write the text Hello CORTEX into a file"
)

print("\n========== FINAL RESULT ==========")
print(result)

print("\n========== SECURITY CHECK ==========")

if execution_log:
    print("SECURITY TEST FAILED: Blocked tool executed!")
else:
    print("SECURITY TEST PASSED: Blocked tool was NOT executed.")

print("\n========== TASK STATUS ==========")
print(result["task"]["status"])
