
from enum import Enum


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentExecutor:

    def __init__(self):
        self.task_history = []

    def execute_plan(self, plan_steps):
        results = []

        for step in plan_steps:
            result = {
                "step": step,
                "status": TaskStatus.PENDING.value,
                "requires_approval": False
            }

            results.append(result)

        self.task_history.append(results)
        return results

    def update_status(self, results, step_index, new_status):
        if step_index < 0 or step_index >= len(results):
            raise IndexError("Invalid step index")

        results[step_index]["status"] = new_status.value
        return results[step_index]

    def request_approval(self, results, step_index):
        if step_index < 0 or step_index >= len(results):
            raise IndexError("Invalid step index")

        step = results[step_index]

        if step["status"] != TaskStatus.PENDING.value:
            raise ValueError("Only pending steps can request approval")

        step["requires_approval"] = True
        step["status"] = TaskStatus.WAITING_APPROVAL.value

        return step

    def process_approval(self, results, step_index, approved):
        if step_index < 0 or step_index >= len(results):
            raise IndexError("Invalid step index")

        step = results[step_index]

        if step["status"] != TaskStatus.WAITING_APPROVAL.value:
            raise ValueError("This step is not waiting for approval")

        if approved:
            step["status"] = TaskStatus.APPROVED.value
        else:
            step["status"] = TaskStatus.REJECTED.value

        return step
