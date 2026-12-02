
from cortex.agent.observer import AgentObserver


observer = AgentObserver()


# Test 1: Successful action
success_result = {
    "status": "completed",
    "tool": "calculator",
    "arguments": {"a": 25, "b": 35},
    "result": 60
}

print("SUCCESS TEST:")
print(observer.observe(success_result, expected_result=60))


# Test 2: Failed action
failure_result = {
    "status": "failed",
    "tool": "calculator",
    "message": "Invalid arguments"
}

print("\nFAILURE TEST:")
print(observer.observe(failure_result))
