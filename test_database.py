
from datetime import datetime
from uuid import uuid4

from cortex.memory.database import DatabaseManager


database = DatabaseManager()

now = datetime.now().isoformat()
task_id = str(uuid4())

task = {
    "task_id": task_id,
    "request": "Add 25 and 35",
    "status": "pending",
    "created_at": now,
    "updated_at": now
}

# Save task
database.create_task(task)

print("TASK SAVED!")
print(database.get_task(task_id))

# Update task
database.update_task(
    task_id,
    "completed",
    datetime.now().isoformat()
)

# Save result
database.save_result(
    task_id,
    60,
    datetime.now().isoformat()
)

print("\nUPDATED TASK:")
print(database.get_task(task_id))

print("\nALL SAVED TASKS:")
print(database.get_all_tasks())
