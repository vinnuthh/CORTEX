
from enum import Enum
from datetime import datetime
from uuid import uuid4

from cortex.memory.database import DatabaseManager


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskManager:

    def __init__(self):
        self.database = DatabaseManager()

    def create_task(self, user_request):

        now = datetime.now().isoformat()

        task = {
            "task_id": str(uuid4()),
            "request": user_request,
            "status": TaskStatus.PENDING.value,
            "created_at": now,
            "updated_at": now,
            "result": None
        }

        self.database.create_task(task)

        return task

    def update_status(self, task_id, new_status):

        task = self.database.get_task(task_id)

        if task is None:
            raise ValueError("Task not found.")

        updated_at = datetime.now().isoformat()

        self.database.update_task(
            task_id,
            new_status.value,
            updated_at
        )

        return self.database.get_task(task_id)

    def save_result(self, task_id, result):

        task = self.database.get_task(task_id)

        if task is None:
            raise ValueError("Task not found.")

        updated_at = datetime.now().isoformat()

        self.database.save_result(
            task_id,
            result,
            updated_at
        )

        return self.database.get_task(task_id)

    def get_task(self, task_id):
        return self.database.get_task(task_id)

    def get_all_tasks(self):
        return self.database.get_all_tasks()
