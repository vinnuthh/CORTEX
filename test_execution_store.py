
from cortex.agent.execution_store import ExecutionStore


print("\nTEST: Execution State Persistence")

store = ExecutionStore("data/test_executions")

execution_id = "test_execution_001"

original_state = {
    "execution_status": "waiting_approval",
    "next_step_index": 1,
    "approved_step_ids": [],
    "results": [
        {
            "step_id": 1,
            "status": "completed",
            "result": 60
        },
        {
            "step_id": 2,
            "status": "waiting_approval",
            "result": None
        }
    ]
}


# TEST 1: Save state
print("\n1. Saving execution state...")

assert store.save(execution_id, original_state)
assert store.exists(execution_id)

print("PASSED: Execution state saved")


# TEST 2: Load state
print("\n2. Loading execution state...")

loaded_state = store.load(execution_id)

assert loaded_state == original_state

print("PASSED: Execution state restored correctly")


# TEST 3: Verify completed work remains preserved
print("\n3. Checking completed steps...")

assert loaded_state["results"][0]["status"] == "completed"
assert loaded_state["results"][0]["result"] == 60

assert loaded_state["results"][1]["status"] == "waiting_approval"

print("PASSED: Completed and pending steps preserved")


# TEST 4: Delete test state
print("\n4. Cleaning up test state...")

assert store.delete(execution_id)
assert not store.exists(execution_id)

print("PASSED: Test state deleted")


print("\nALL EXECUTION STORE TESTS PASSED!")
