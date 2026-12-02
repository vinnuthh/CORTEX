
from cortex.agent.task_manager import TaskManager, TaskStatus


manager = TaskManager()

# Create a new task
task = manager.create_task("Add 100 and 200")

task_id = task["task_id"]

print("NEW TASK:")
print(task)

# Update its status
manager.update_status(task_id, TaskStatus.RUNNING)

manager.save_result(task_id, 300)

manager.update_status(task_id, TaskStatus.COMPLETED)

print("\nCOMPLETED TASK:")
print(manager.get_task(task_id))

print("\nALL PERSISTENT TASKS:")
print(manager.get_all_tasks())
