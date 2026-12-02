
from cortex.agent.observer import AgentObserver

observer = AgentObserver()


# Test 1: Successful execution
success = observer.observe({
    "status": "completed",
    "result": 60
})

assert success["status"] == "verified"


# Test 2: Failed execution
failure = observer.observe({
    "status": "failed",
    "message": "Tool execution error."
})

assert failure["status"] == "failed"
assert failure["next_action"] == "analyze_failure"


# Test 3: Blocked execution
blocked = observer.observe({
    "status": "blocked"
})

assert blocked["status"] == "blocked"


# Test 4: Approval required
approval = observer.observe({
    "status": "waiting_approval"
})

assert approval["status"] == "waiting_approval"


# Test 5: Unexpected result
unexpected = observer.observe(
    {
        "status": "completed",
        "result": 50
    },
    expected_result=60
)

assert unexpected["status"] == "needs_review"
assert unexpected["actual_result"] == 50


# Test 6: Invalid result
invalid = observer.observe("invalid")

assert invalid["status"] == "needs_review"


print("\n========== OBSERVER UPGRADE TEST ==========")
print("Successful execution:", success["status"])
print("Failed execution:", failure["status"])
print("Blocked execution:", blocked["status"])
print("Approval:", approval["status"])
print("Unexpected result:", unexpected["status"])
print("Invalid result:", invalid["status"])

print("\nOBSERVER UPGRADE TEST PASSED!")
